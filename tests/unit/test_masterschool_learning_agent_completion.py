import asyncio
import json
from types import SimpleNamespace

from research_lab.masterschool_agent import MasterschoolLearningAgent
from src.core.masterschool_completion_objective import (
    MasterschoolCompletionObjective,
)
from src.core.masterschool_course_content import (
    MasterschoolCourseContentObjective,
)


def test_learning_agent_reports_completion_north_star(tmp_path):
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
                        ],
                        "completedTasks": [{"id": "task-1"}],
                    },
                    "program": {
                        "units": [
                            {
                                "shortId": 101,
                                "title": "Tech Foundations",
                                "sprints": [
                                    {
                                        "shortId": 1,
                                        "title": "Welcome to Tech",
                                        "elements": [],
                                    },
                                    {
                                        "shortId": 2,
                                        "title": "Programming Fundamentals",
                                        "elements": [],
                                    },
                                    {
                                        "shortId": 3,
                                        "title": "Strengthening Your Foundation",
                                        "elements": [
                                            {
                                                "id": "element-1",
                                                "title": "Functions",
                                                "type": "lesson",
                                                "providerType": "runestone",
                                                "url": "https://example.test/functions",
                                                "estimatedHours": 1,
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
                                        "shortId": 4,
                                        "title": "Practice Week",
                                        "elements": [],
                                    },
                                ],
                            }
                        ]
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    objective = MasterschoolCompletionObjective(
        tmp_path, progress_path=progress_path
    )
    agent = MasterschoolLearningAgent.__new__(MasterschoolLearningAgent)
    agent.project_root = tmp_path
    agent.completion_objective = objective
    agent.course_content_objective = MasterschoolCourseContentObjective(
        tmp_path, progress_path=progress_path
    )
    agent.active_session = None
    agent.quiz_templates = []
    agent.project_templates = []
    agent.progress = type(
        "Progress",
        (),
        {
            "mastery_percentage": 0,
            "total_lessons": 0,
            "completed_lessons": 0,
            "insights_gained": 0,
        },
    )()
    agent.lab = type("Lab", (), {"learned_patterns": []})()

    report = agent.get_learning_report()

    assert report["completion_north_star"]["status"] == "ready"
    assert report["completion_north_star"]["active_unit_short_id"] == 101
    assert report["course_content"]["status"] == "ready"
    assert report["course_content"]["active_sprint"]["title"] == (
        "Strengthening Your Foundation"
    )


def test_learning_agent_uses_open_unit_as_session_goal(tmp_path):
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
                        ],
                        "completedTasks": [{"id": "task-1"}],
                    },
                    "program": {
                        "units": [
                            {
                                "shortId": 101,
                                "title": "Tech Foundations",
                                "sprints": [
                                    {
                                        "shortId": 1,
                                        "title": "Welcome to Tech",
                                        "elements": [],
                                    },
                                    {
                                        "shortId": 2,
                                        "title": "Programming Fundamentals",
                                        "elements": [],
                                    },
                                    {
                                        "shortId": 3,
                                        "title": "Strengthening Your Foundation",
                                        "elements": [
                                            {
                                                "id": "element-1",
                                                "title": "Functions",
                                                "type": "lesson",
                                                "providerType": "runestone",
                                                "url": "https://example.test/functions",
                                                "estimatedHours": 1,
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
                                        "shortId": 4,
                                        "title": "Practice Week",
                                        "elements": [],
                                    },
                                ],
                            }
                        ]
                    }
                }
            }
        ),
        encoding="utf-8",
    )

    class FakeLab:
        def __init__(self):
            self.goal = None

        def register_insight_callback(self, callback):
            self.callback = callback

        async def start_learning_session(self, target_url, learning_goal):
            self.goal = learning_goal
            return SimpleNamespace(session_id="session-1", status="active")

    agent = MasterschoolLearningAgent.__new__(MasterschoolLearningAgent)
    agent.lab = FakeLab()
    agent.completion_objective = MasterschoolCompletionObjective(
        tmp_path, progress_path=progress_path
    )
    agent.course_content_objective = MasterschoolCourseContentObjective(
        tmp_path, progress_path=progress_path
    )
    agent.progress = SimpleNamespace(insights_gained=0)
    agent.insight_buffer = []

    async def no_op_analysis_loop():
        return None

    agent._masterspecific_analysis_loop = no_op_analysis_loop

    session = asyncio.run(agent.start_continuous_learning())

    assert session.session_id == "session-1"
    assert agent.lab.goal == (
        "Complete Masterschool Unit 101; 2 sprint(s) remain; "
        "active sprint 'Strengthening Your Foundation' has 1 task(s) remaining"
    )
