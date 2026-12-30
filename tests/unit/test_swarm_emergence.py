import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

from swarm.registry import (
    REGISTRY_SCHEMA,
    default_registry,
    load_registry_snapshot,
    snapshot_path,
    write_registry_snapshot,
)
from swarm.stigmergy import (
    SIGNAL_KIND,
    active_markers,
    apply_stigmergy_priors,
    clear_expired,
    deposit_marker,
    record_outcome_signals,
    summarize_state,
)
from swarm.unified_orchestrator import UnifiedOrchestrator


def _proposal(pattern_type: str = "error_prone", roi: float = 10.0):
    pattern = SimpleNamespace(
        pattern_type=SimpleNamespace(value=pattern_type),
        description="Test opportunity",
    )
    analysis = SimpleNamespace(pattern=pattern)
    return SimpleNamespace(
        title=f"[PROTOTYPE] Fix {pattern_type}",
        description="Long description",
        changes=[],
        tests=[],
        rollback_plan="delete file",
        human_approval_required=True,
        expected_roi=roi,
        analysis_reference=analysis,
    )


class RegistryTests(unittest.TestCase):
    def test_default_registry_has_unique_ids_and_layers(self):
        registry = default_registry()
        agents = registry.list_agents()
        self.assertGreaterEqual(len(agents), 10)
        self.assertEqual(len({a.id for a in agents}), len(agents))
        roles = {a.role for a in agents}
        self.assertTrue({"observer", "analyst", "proposer", "validator", "executor", "librarian"} <= roles)
        self.assertIn("channel", roles)
        self.assertIn("memory", roles)
        self.assertIn("orchestrator", roles)
        snapshot = registry.to_dict()
        self.assertEqual(snapshot["schema"], REGISTRY_SCHEMA)
        self.assertEqual(len(snapshot["agents"]), len(agents))

    def test_snapshot_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            snapshot = write_registry_snapshot(workspace)
            path = snapshot_path(workspace)
            self.assertTrue(path.exists())
            loaded = load_registry_snapshot(workspace)
            self.assertEqual(loaded["schema"], snapshot["schema"])
            self.assertEqual(len(loaded["agents"]), len(snapshot["agents"]))


class StigmergyTests(unittest.TestCase):
    def test_deposit_reinforce_and_expiry(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            now = datetime(2026, 12, 30, 12, 0, tzinfo=timezone.utc)
            first = deposit_marker(
                workspace, SIGNAL_KIND, "error_prone", {"score": 1.0},
                strength=1.0, source="outcomes", ttl_hours=2.0, now=now,
            )
            self.assertEqual(first["hits"], 1)
            self.assertEqual(first["strength"], 1.0)
            again = deposit_marker(
                workspace, SIGNAL_KIND, "error_prone", {"score": 1.0},
                strength=1.0, source="outcomes", ttl_hours=2.0,
                now=now + timedelta(minutes=30),
            )
            self.assertEqual(again["hits"], 2)
            self.assertGreater(again["strength"], first["strength"])
            self.assertEqual(len(active_markers(workspace, now=now + timedelta(hours=1))), 1)
            self.assertEqual(len(active_markers(workspace, now=now + timedelta(hours=3))), 0)
            removed = clear_expired(workspace, now=now + timedelta(hours=3))
            self.assertEqual(removed, 1)
            self.assertEqual(load_state_markers(workspace), {})

    def test_priors_boost_and_dampen(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            now = datetime(2026, 12, 30, 12, 0, tzinfo=timezone.utc)
            deposit_marker(
                workspace, SIGNAL_KIND, "error_prone", {"score": 1.0, "outcome": "improved"},
                strength=1.0, source="outcomes", now=now,
            )
            markers = active_markers(workspace, now=now)
            good = _proposal("error_prone", roi=10.0)
            applied = apply_stigmergy_priors([good], markers)
            self.assertEqual(len(applied), 1)
            self.assertGreater(good.expected_roi, 10.0)
            self.assertTrue(good.human_approval_required)  # originally True, unchanged

            deposit_marker(
                workspace, SIGNAL_KIND, "performance", {"score": -1.0, "outcome": "regressed"},
                strength=1.0, source="outcomes", now=now,
            )
            markers = active_markers(workspace, now=now)
            bad = _proposal("performance", roi=10.0)
            bad.human_approval_required = False
            applied = apply_stigmergy_priors([bad], markers)
            self.assertEqual(len(applied), 1)
            self.assertLess(bad.expected_roi, 10.0)
            self.assertTrue(bad.human_approval_required)

            untouched = _proposal("unknown_type", roi=7.0)
            self.assertEqual(apply_stigmergy_priors([untouched], markers), [])
            self.assertEqual(untouched.expected_roi, 7.0)

    def test_record_outcome_signals(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            outcomes = {
                "items": {
                    "prop-1": {"id": "prop-1", "pattern_type": "error_prone", "title": "A"},
                    "prop-2": {"id": "prop-2", "pattern_type": "performance", "title": "B"},
                    "prop-3": {"id": "prop-3", "pattern_type": "security", "title": "C"},
                }
            }
            (workspace / "data").mkdir(parents=True, exist_ok=True)
            (workspace / "data" / "swarm_outcomes.json").write_text(
                json.dumps(outcomes), encoding="utf-8"
            )
            result = {
                "items": [
                    {"id": "prop-1", "title": "A", "check": "24h", "outcome": "improved"},
                    {"id": "prop-2", "title": "B", "check": "7d", "outcome": "regressed"},
                    {"id": "prop-3", "title": "C", "check": "24h", "outcome": "neutral"},
                ]
            }
            deposited = record_outcome_signals(workspace, result)
            self.assertEqual(len(deposited), 2)
            markers = {m["key"]: m for m in active_markers(workspace)}
            self.assertEqual(markers["error_prone"]["value"]["score"], 1.0)
            self.assertEqual(markers["performance"]["value"]["score"], -1.0)
            self.assertNotIn("security", markers)
            summary = summarize_state(workspace)
            self.assertEqual(summary["active"], 2)
            self.assertEqual(summary["top"][0]["strength"], 1.0)


def load_state_markers(workspace: Path):
    from swarm.stigmergy import load_state
    return load_state(workspace)["markers"]


class UnifiedOrchestratorTests(unittest.TestCase):
    def test_registry_and_outcome_signal_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            orchestrator = UnifiedOrchestrator(workspace_path=workspace)
            orchestrator.write_registry_snapshot()
            summary = orchestrator.registry_summary()
            self.assertGreaterEqual(summary["count"], 10)
            self.assertIn("swarm", summary["layers"])
            result = orchestrator.record_outcome_signals({"items": []})
            self.assertEqual(result["deposited"], [])
            self.assertEqual(result["summary"]["active"], 0)

    def test_cycle_uses_stigmergy_priors(self):
        import asyncio

        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            orchestrator = UnifiedOrchestrator(workspace_path=workspace)
            proposal = _proposal("error_prone", roi=10.0)

            pattern = SimpleNamespace(
                pattern_type=SimpleNamespace(value="error_prone"),
                description="Test opportunity",
                estimated_time_saved_minutes=10.0,
                confidence=0.9,
            )

            class _Observer:
                patterns_detected = [pattern]

                async def scan_for_opportunities(self, hours):
                    return self.patterns_detected

            class _Analyst:
                async def analyze_all(self, patterns):
                    return [
                        SimpleNamespace(
                            pattern=pattern,
                            recommendation=SimpleNamespace(
                                action=SimpleNamespace(value="prototype"),
                                expected_roi=10.0,
                            ),
                        )
                    ]

            class _Proposer:
                async def generate_all(self, analyses):
                    return [proposal]

            class _Validator:
                async def validate_proposal(self, proposal):
                    return SimpleNamespace(passed=True, recommendation="deploy")

            class _Executor:
                calls = 0

                async def execute_proposal(self, proposal, validation):
                    self.calls += 1
                    return SimpleNamespace(
                        success=True, backup_id="b1234567890", changes_applied=1,
                        error=None, rollback_performed=False,
                    )

            class _Librarian:
                async def document_improvement(self, execution, proposal):
                    return None

            class _Framework:
                def record_decision(self, decision):
                    return None

            swarm = orchestrator.swarm
            swarm.observer = _Observer()
            swarm.analyst = _Analyst()
            swarm.proposer = _Proposer()
            swarm.validator = _Validator()
            swarm.executor = _Executor()
            swarm.librarian = _Librarian()
            swarm.framework = _Framework()

            deposit_marker(
                workspace, SIGNAL_KIND, "error_prone",
                {"score": -1.0, "outcome": "regressed"},
                strength=1.0, source="outcomes",
            )
            result = asyncio.run(orchestrator.run_improvement_cycle(max_improvements=0))
            self.assertTrue(proposal.human_approval_required)
            self.assertLess(proposal.expected_roi, 10.0)
            self.assertEqual(len(result.decision_feedback["stigmergy"]), 1)
            self.assertTrue(snapshot_path(workspace).exists())


if __name__ == "__main__":
    unittest.main()
