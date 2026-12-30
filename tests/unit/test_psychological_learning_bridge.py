from pathlib import Path

from src.ai.psychological_learning_bridge import PsychologicalLearningBridge
from src.ai.safe_repair_loop import RepairOutcome


def test_success_creates_university_learning_session(tmp_path):
    project_root = tmp_path / "project"
    project_root.mkdir()
    bridge = PsychologicalLearningBridge(project_root)

    result = bridge.record_outcome(
        RepairOutcome(True, "completed", "validated", ["src/module.py"])
    )

    learning_db = bridge._load_learning_database()
    assert result["stage"] == "guided_practice"
    assert "Yay" in result["feedback"]["celebrate"]
    assert learning_db["learning_sessions"][-1]["session_id"] == result["session_id"]
    assert learning_db["improvement_cycles"][-1]["success"] is True


def test_failure_creates_safe_non_shaming_feedback(tmp_path):
    project_root = tmp_path / "project"
    project_root.mkdir()
    bridge = PsychologicalLearningBridge(project_root)

    result = bridge.record_outcome(
        RepairOutcome(
            False,
            "project_validation",
            "Project validation failed after promotion",
            ["src/module.py"],
            rollback_performed=True,
        )
    )

    learning_db = bridge._load_learning_database()
    assert result["stage"] == "guided_practice"
    assert "Sicher gelernt" in result["feedback"]["celebrate"]
    assert "project_validation" in result["feedback"]["why_it_worked"]
    assert learning_db["learning_sessions"][-1]["outcome"]["rollback_performed"]


def test_learning_stage_progresses_with_successes(tmp_path):
    project_root = tmp_path / "project"
    project_root.mkdir()
    bridge = PsychologicalLearningBridge(project_root)

    stages = []
    for _ in range(4):
        result = bridge.record_outcome(
            RepairOutcome(True, "completed", "validated", ["src/module.py"])
        )
        stages.append(result["stage"])

    assert stages == [
        "guided_practice",
        "independent_practice",
        "independent_practice",
        "consolidation",
    ]
