from pathlib import Path

from src.ai.repair_evolution_bridge import RepairEvolutionBridge
from src.ai.safe_repair_loop import RepairOutcome


def test_repair_evolution_bridge_records_success_and_failure(tmp_path):
    project_root = tmp_path / "project"
    project_root.mkdir()
    bridge = RepairEvolutionBridge(project_root)

    success = bridge.record_outcome(
        RepairOutcome(
            success=True,
            phase="completed",
            message="Repair promoted and validated",
            changed_files=["src/module.py"],
        )
    )
    failure = bridge.record_outcome(
        RepairOutcome(
            success=False,
            phase="project_validation",
            message="Project validation failed after promotion",
            changed_files=["src/module.py"],
            rollback_performed=True,
        )
    )

    assert success["success"]
    assert not failure["success"]
    assert len(bridge.lab.trials_history) == 2
    assert bridge.lab.population[bridge.agent_id].fitness_score > 0
    assert failure["promotion"]["level"] == "candidate"
    assert failure["mutation"] is None
    assert len(list((project_root / ".evolutionary_lab" / "trials").glob("*.json"))) == 2
    assert len(list((project_root / ".evolutionary_lab" / "learnings").glob("*.json"))) == 2


def test_repair_evolution_bridge_persists_trials_across_restart(tmp_path):
    project_root = tmp_path / "project"
    project_root.mkdir()
    bridge = RepairEvolutionBridge(project_root)

    bridge.record_outcome(
        RepairOutcome(True, "completed", "ok", ["src/module.py"])
    )
    bridge.record_outcome(
        RepairOutcome(True, "completed", "ok", ["src/module.py"])
    )

    restarted_bridge = RepairEvolutionBridge(project_root)
    result = restarted_bridge.record_outcome(
        RepairOutcome(True, "completed", "ok", ["src/module.py"])
    )

    trial_files = list((project_root / ".evolutionary_lab" / "trials").glob("*.json"))
    learning_files = list((project_root / ".evolutionary_lab" / "learnings").glob("*.json"))

    assert len(restarted_bridge.lab.trials_history) == 3
    assert result["promotion"]["level"] == "intermediate"
    assert result["mutation"] is not None
    assert result["trial_id"] in {path.stem for path in trial_files}
    assert len(learning_files) == 3
    assert any("promotion" in path.read_text(encoding="utf-8") for path in learning_files)
