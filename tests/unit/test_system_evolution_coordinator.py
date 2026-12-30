import asyncio
import json
from pathlib import Path

from src.core.system_evolution_coordinator import (
    ParallelProposal,
    SystemEvolutionCoordinator,
)
from swarm.agents.evolutionary_lab import EvolutionTrial


def _trial(success: bool, *, warning: str = "") -> EvolutionTrial:
    return EvolutionTrial(
        trial_id="trial",
        agent_id="safe_repair_loop",
        task_type="safe_repair",
        task_description="safe_repair:completed",
        success=success,
        execution_time_ms=10,
        changes_made=1,
        errors=[],
        warnings=[warning] if warning else [],
        uncertainty_score=0.1 if success else 0.8,
        root_cause=None,
        fix_applied=None,
        timestamp="2026-12-17T00:00:00",
    )


def _proposal(lane: str, auto_buildable: bool = True) -> ParallelProposal:
    return ParallelProposal(
        lane=lane,
        title=f"{lane} proposal",
        description="test proposal",
        priority="high",
        confidence=0.9,
        auto_buildable=auto_buildable,
        evidence={},
    )


def test_coordinator_runs_parallel_lanes_and_allows_auto_build(tmp_path):
    coordinator = SystemEvolutionCoordinator(tmp_path)
    coordinator.lab.trials_history = [_trial(True) for _ in range(3)]

    async def architecture():
        await asyncio.sleep(0.01)
        return [_proposal("architecture")]

    async def build():
        await asyncio.sleep(0)
        return [_proposal("build")]

    async def validation():
        await asyncio.sleep(0.005)
        return [_proposal("validation", auto_buildable=False)]

    result = asyncio.run(
        coordinator.coordinate(
            proposal_generators=[architecture, build, validation]
        )
    )

    assert {proposal.lane for proposal in result.proposals} == {
        "architecture",
        "build",
        "validation",
    }
    assert result.promotion.level == "intermediate"
    assert result.auto_build_allowed
    assert result.selected_action is not None


def test_coordinator_blocks_auto_build_after_critical_failure(tmp_path):
    coordinator = SystemEvolutionCoordinator(tmp_path)
    coordinator.lab.trials_history = [
        _trial(True),
        _trial(True),
        _trial(False, warning="critical rollback"),
    ]

    async def validation():
        return [_proposal("validation", auto_buildable=False)]

    result = asyncio.run(coordinator.coordinate(proposal_generators=[validation]))

    assert result.promotion.level == "blocked"
    assert not result.auto_build_allowed
    assert result.selected_action.lane == "validation"


def test_coordinator_runs_konstrukteur_only_when_gate_allows(tmp_path):
    class Builder:
        def __init__(self):
            self.calls = []

        def execute_refactoring_plan(self, plan, autonomous_mode):
            self.calls.append((plan, autonomous_mode))

    builder = Builder()
    coordinator = SystemEvolutionCoordinator(tmp_path, builder=builder)
    coordinator.lab.trials_history = [_trial(True) for _ in range(3)]

    result = asyncio.run(coordinator.execute_auto_build())

    assert result["success"]
    assert builder.calls[0][1] is True
    assert builder.calls[0][0]["analysis_summary"]


def test_coordinator_prioritizes_masterschool_completion(tmp_path):
    progress_path = tmp_path / "data" / "masterschool_progress.json"
    progress_path.parent.mkdir()
    progress_path.write_text(
        json.dumps(
            {
                "raw": {
                    "progress": {
                        "units": [
                            {
                                "id": "unit-101",
                                "shortId": 101,
                                "sprints": [
                                    {"completed": True},
                                    {"completed": True},
                                    {"completed": False},
                                    {"completed": False},
                                ],
                            }
                        ]
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    coordinator = SystemEvolutionCoordinator(tmp_path)
    coordinator.lab.trials_history = [_trial(True) for _ in range(3)]

    result = asyncio.run(coordinator.coordinate())

    assert result.masterschool_completion.status == "ready"
    assert result.selected_action is not None
    assert result.selected_action.lane == "build"
    assert result.selected_action.priority == "critical"
    assert "Masterschool course completion" in result.selected_action.title
