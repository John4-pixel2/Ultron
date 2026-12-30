import json
from datetime import datetime

from research_lab.browser_use_lab import LearningPhase, LearningSession
from src.core.masterschool_course_content import (
    MasterschoolCourseContentObjective,
)


def _write_progress(tmp_path):
    progress_path = tmp_path / "data" / "masterschool_progress.json"
    progress_path.parent.mkdir()
    progress_path.write_text(
        json.dumps(
            {
                "raw": {
                    "progress": {
                        "units": [
                            {
                                "shortId": 102,
                                "sprints": [
                                    {"completed": False},
                                    {"completed": False},
                                ],
                            }
                        ],
                        "completedTasks": [{"id": "task-1"}],
                    },
                    "program": {
                        "units": [
                            {
                                "shortId": 102,
                                "title": "Intermediate Python",
                                "sprints": [
                                    {
                                        "shortId": 1,
                                        "title": "Intermediate Python 1",
                                        "elements": [
                                            {
                                                "id": "element-1",
                                                "title": "Booleans",
                                                "type": "lesson",
                                                "providerType": "runestone",
                                                "url": "https://example.test/booleans",
                                                "estimatedHours": 3,
                                                "isMandatory": True,
                                                "tasks": [
                                                    {
                                                        "id": "task-1",
                                                        "title": "Intro",
                                                        "providerUrl": "https://example.test/intro",
                                                        "providerType": "runestone",
                                                        "duration": 5,
                                                    },
                                                    {
                                                        "id": "task-2",
                                                        "title": "Assessment",
                                                        "providerUrl": "https://example.test/assessment",
                                                        "providerType": "runestone",
                                                        "duration": 10,
                                                    },
                                                ],
                                            }
                                        ],
                                    },
                                    {
                                        "shortId": 2,
                                        "title": "Intermediate Python 2",
                                        "elements": [],
                                    },
                                ],
                            }
                        ]
                    },
                }
            }
        ),
        encoding="utf-8",
    )
    return progress_path


def test_course_content_objective_builds_intermediate_plan(tmp_path):
    progress_path = _write_progress(tmp_path)

    plan = MasterschoolCourseContentObjective(
        tmp_path, progress_path=progress_path
    ).load(unit_title="Intermediate Python")

    assert plan.status == "ready"
    assert plan.unit_short_id == 102
    assert plan.unit_title == "Intermediate Python"
    assert plan.total_elements == 1
    assert plan.total_tasks == 2
    assert plan.completed_tasks == 1
    assert plan.remaining_tasks == 1
    assert plan.active_sprint["title"] == "Intermediate Python 1"
    assert plan.active_sprint["elements"][0]["tasks"][0]["completed"]
    assert not plan.active_sprint["elements"][0]["tasks"][1]["completed"]


def test_course_content_objective_reports_missing_data(tmp_path):
    plan = MasterschoolCourseContentObjective(tmp_path).load(unit_short_id=102)

    assert plan.status == "missing"
    assert plan.issues


def test_learning_session_persists_masterschool_goal():
    session = LearningSession(
        session_id="session-1",
        target_url="https://app.masterschool.com/campus/learn",
        phase=LearningPhase.EXPLORATION,
        start_time=datetime.now().isoformat(),
        learning_goal="Complete Masterschool Unit 102",
    )

    assert session.to_dict()["learning_goal"] == "Complete Masterschool Unit 102"
