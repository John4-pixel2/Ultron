import json

from src.core.masterschool_completion_objective import (
    MasterschoolCompletionObjective,
)


def _write_progress(tmp_path, units):
    progress_path = tmp_path / "data" / "masterschool_progress.json"
    progress_path.parent.mkdir()
    progress_path.write_text(
        json.dumps({"raw": {"progress": {"units": units}}}),
        encoding="utf-8",
    )
    return progress_path


def test_completion_objective_prioritizes_most_progressed_open_unit(tmp_path):
    progress_path = _write_progress(
        tmp_path,
        [
            {
                "id": "unit-101",
                "shortId": 101,
                "sprints": [
                    {"completed": True},
                    {"completed": True},
                    {"completed": False},
                    {"completed": False},
                ],
            },
            {
                "id": "unit-102",
                "shortId": 102,
                "sprints": [
                    {"completed": True},
                    {"completed": False},
                    {"completed": False},
                    {"completed": False},
                ],
            },
            {
                "id": "unit-103",
                "shortId": 103,
                "sprints": [
                    {"completed": True},
                    {"completed": True},
                    {"completed": True},
                    {"completed": True},
                ],
            },
        ],
    )

    evidence = MasterschoolCompletionObjective(
        tmp_path, progress_path=progress_path
    ).load()

    assert evidence.status == "ready"
    assert evidence.total_units == 3
    assert evidence.completed_units == 1
    assert evidence.completion_rate == 1 / 3
    assert evidence.active_unit_id == "unit-101"
    assert evidence.active_unit_short_id == 101
    assert evidence.active_unit_progress == 0.5
    assert evidence.remaining_sprints == 2


def test_completion_objective_reports_missing_progress(tmp_path):
    evidence = MasterschoolCompletionObjective(tmp_path).load()

    assert evidence.status == "missing"
    assert evidence.issues
