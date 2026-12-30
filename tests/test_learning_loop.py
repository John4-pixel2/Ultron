from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from swarm.approvals import get_approved_ids, proposal_key  # noqa: E402
from swarm.decision_feedback import (  # noqa: E402
    apply_decision_feedback,
    recent_decisions,
    title_similarity,
)
from swarm.outcomes import (  # noqa: E402
    apply_outcome_priors,
    evaluate_due_outcomes,
    get_priority_priors,
    register_execution,
)


def _proposal(title: str, ptype: str = "error_prone", roi: float = 10.0):
    pattern = SimpleNamespace(pattern_type=SimpleNamespace(value=ptype))
    analysis = SimpleNamespace(pattern=pattern)
    return SimpleNamespace(
        title=title,
        description="desc",
        expected_roi=roi,
        human_approval_required=False,
        analysis_reference=analysis,
    )


class DecisionFeedbackTests(unittest.TestCase):
    def test_similarity_requires_same_action(self):
        self.assertEqual(
            title_similarity("Add validation.py template", "Enable RLS for table 'x'"), 0.0
        )
        self.assertGreater(
            title_similarity(
                "Enable RLS for table 'agents'", "Enable RLS for table 'audit_trails'"
            ),
            0.8,
        )

    def test_exact_rejected_is_suppressed(self):
        title = "Add validation.py template"
        items = {
            proposal_key(title): {
                "id": proposal_key(title),
                "title": title,
                "status": "rejected",
                "feedback": "generisch",
            }
        }
        kept, suppressed, dampened = apply_decision_feedback(
            [_proposal(title)], items
        )
        self.assertEqual(kept, [])
        self.assertEqual(len(suppressed), 1)
        self.assertEqual(suppressed[0]["reason"], "exact:rejected")
        self.assertEqual(dampened, [])

    def test_similar_rejected_is_dampened(self):
        rejected = "Enable RLS for table 'agents'"
        items = {
            proposal_key(rejected): {
                "id": proposal_key(rejected),
                "title": rejected,
                "status": "rejected",
                "feedback": "zu riskant",
            }
        }
        candidate = _proposal("Enable RLS for table 'audit_trails'", roi=10.0)
        kept, suppressed, dampened = apply_decision_feedback([candidate], items)
        self.assertEqual(len(kept), 1)
        self.assertEqual(suppressed, [])
        self.assertEqual(len(dampened), 1)
        self.assertEqual(candidate.expected_roi, 5.0)
        self.assertTrue(candidate.human_approval_required)
        self.assertIn("zu riskant", candidate.description)

    def test_different_action_is_not_dampened(self):
        rejected = "Add validation template"
        items = {
            proposal_key(rejected): {
                "id": proposal_key(rejected),
                "title": rejected,
                "status": "rejected",
            }
        }
        candidate = _proposal("Enable RLS for table 'agents'")
        kept, suppressed, dampened = apply_decision_feedback([candidate], items)
        self.assertEqual(len(kept), 1)
        self.assertEqual(candidate.expected_roi, 10.0)
        self.assertFalse(candidate.human_approval_required)
        self.assertEqual(dampened, [])

    def test_recent_decisions_sorted_and_limited(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "approvals.json"
            store = {
                "items": {
                    "a": {
                        "id": "a",
                        "title": "A",
                        "status": "rejected",
                        "feedback": "no",
                        "decided_at": "2026-12-18T10:00:00",
                    },
                    "b": {
                        "id": "b",
                        "title": "B",
                        "status": "executed",
                        "executed_at": "2026-12-19T10:00:00",
                    },
                    "c": {"id": "c", "title": "C", "status": "pending"},
                }
            }
            path.write_text(json.dumps(store), encoding="utf-8")
            decisions = recent_decisions(path, limit=5)
            self.assertEqual([item["id"] for item in decisions], ["b", "a"])


class OutcomeTests(unittest.TestCase):
    def _write_workspace(self, root: Path, score: float, latency: float, status: str, now: datetime):
        evals = root / "logs" / "evals"
        evals.mkdir(parents=True, exist_ok=True)
        (evals / "qna_prompt_latest.json").write_text(
            json.dumps({"score_pct": score, "timestamp": now.isoformat()}),
            encoding="utf-8",
        )
        gw = root / "logs" / "ultron"
        gw.mkdir(parents=True, exist_ok=True)
        rec = {
            "timestamp": (now - timedelta(hours=1)).isoformat(),
            "elapsed_ms": latency,
        }
        (gw / "gateway_chat.jsonl").write_text(json.dumps(rec) + "\n", encoding="utf-8")
        swarm_logs = root / "logs" / "swarm"
        swarm_logs.mkdir(parents=True, exist_ok=True)
        (swarm_logs / "cycle_1.json").write_text(
            json.dumps({"started_at": now.isoformat(), "status": status}),
            encoding="utf-8",
        )

    def test_register_then_due_24h_and_7d_and_priors(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
            self._write_workspace(root, 80.0, 1000.0, "completed", t0)
            executed = {
                "id": proposal_key("Enable RLS for table 'audit_trails'"),
                "title": "Enable RLS for table 'audit_trails'",
                "pattern_type": "error_prone",
                "success": True,
            }
            entry = register_execution(root, executed, now=t0)
            self.assertIsNotNone(entry)
            self.assertEqual(entry["baseline"]["eval_score_pct"], 80.0)
            again = register_execution(root, executed, now=t0 + timedelta(hours=1))
            self.assertEqual(again["executed_at"], entry["executed_at"])

            due_early = evaluate_due_outcomes(root, now=t0 + timedelta(hours=12))
            self.assertEqual(due_early["checked"], 0)

            t24 = t0 + timedelta(hours=25)
            self._write_workspace(root, 85.0, 800.0, "completed", t24)
            result = evaluate_due_outcomes(root, now=t24)
            self.assertEqual(result["checked"], 1)
            self.assertEqual(result["items"][0]["check"], "24h")
            self.assertEqual(result["items"][0]["outcome"], "improved")
            self.assertEqual(result["outcomes"].get("improved"), 1)

            priors = get_priority_priors(root)
            self.assertGreater(priors.get("error_prone", 0), 1.0)
            proposals = [_proposal("Enable RLS for table 'x'", roi=10.0)]
            applied = apply_outcome_priors(proposals, priors)
            self.assertEqual(len(applied), 1)
            self.assertGreater(proposals[0].expected_roi, 10.0)

            t7d = t0 + timedelta(days=8)
            self._write_workspace(root, 70.0, 1500.0, "error", t7d)
            result7 = evaluate_due_outcomes(root, now=t7d)
            self.assertEqual(result7["items"][0]["check"], "7d")
            self.assertEqual(result7["items"][0]["outcome"], "regressed")
            priors_after = get_priority_priors(root)
            self.assertLess(priors_after.get("error_prone", 1.0), 1.0)
            candidate = _proposal("Enable RLS for table 'y'", roi=10.0)
            apply_outcome_priors([candidate], priors_after)
            self.assertTrue(candidate.human_approval_required)
            self.assertLess(candidate.expected_roi, 10.0)

    def test_priors_clamped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir(parents=True, exist_ok=True)
            state = {
                "items": {
                    "a": {
                        "id": "a",
                        "pattern_type": "high_latency",
                        "checks": {"24h": {"outcome": "improved"}},
                        "latest_score": 5.0,
                    },
                    "b": {
                        "id": "b",
                        "pattern_type": "repeated",
                        "checks": {"24h": {"outcome": "regressed"}},
                        "latest_score": -5.0,
                    },
                }
            }
            (root / "data" / "swarm_outcomes.json").write_text(
                json.dumps(state), encoding="utf-8"
            )
            priors = get_priority_priors(root)
            self.assertEqual(priors["high_latency"], 1.25)
            self.assertEqual(priors["repeated"], 0.75)


class MentorFeedbackCollectionTests(unittest.TestCase):
    def test_collects_recent_mentor_messages_only(self):
        spec = importlib.util.spec_from_file_location(
            "run_swarm_cycle_test", PROJECT_ROOT / "scripts" / "run_swarm_cycle.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        now = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gw = root / "gateway_chat.jsonl"
            gw.write_text(
                "\n".join(
                    [
                        json.dumps(
                            {
                                "timestamp": (now - timedelta(hours=2)).isoformat(),
                                "client": "mentor:alice",
                                "question": "Wie funktioniert das Feedback?",
                            }
                        ),
                        json.dumps(
                            {
                                "timestamp": (now - timedelta(hours=1)).isoformat(),
                                "client": "gateway",
                                "question": "interne Frage",
                            }
                        ),
                        json.dumps(
                            {
                                "timestamp": (now - timedelta(hours=30)).isoformat(),
                                "client": "mentor:alice",
                                "question": "zu alt",
                            }
                        ),
                        "not-json",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            original = module.MENTOR_CHAT_LOGS
            module.MENTOR_CHAT_LOGS = (gw,)
            try:
                feedback = module.collect_mentor_feedback(now=now)
            finally:
                module.MENTOR_CHAT_LOGS = original
        self.assertEqual(feedback["total_messages"], 1)
        self.assertEqual(feedback["included"][0]["mentor"], "alice")
        self.assertIn("Feedback", feedback["included"][0]["question"])


class ApprovedIdsTests(unittest.TestCase):
    def test_mentor_code_can_be_excluded_from_auto_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "approvals.json"
            path.write_text(
                json.dumps(
                    {
                        "items": {
                            "normal": {"id": "normal", "status": "approved"},
                            "mentor": {
                                "id": "mentor",
                                "status": "approved",
                                "kind": "mentor_code",
                            },
                        }
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                sorted(get_approved_ids(path)), ["mentor", "normal"]
            )
            self.assertEqual(
                get_approved_ids(path, exclude_kinds={"mentor_code"}), ["normal"]
            )


if __name__ == "__main__":
    unittest.main()
