from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
from src.mission_control import Goal, GoalStatus, MissionControl, Priority


class MockMissionControl:
    """Mock MissionControl for testing."""

    def __init__(self):
        self.goals = {}
        self._setup_mocks()

    def _setup_mocks(self):
        self.get_goal_status = MagicMock(
            return_value={"is_blocked": False, "blocked_by": []}
        )
        self.update_progress = MagicMock()
        self.add_goal = MagicMock()
        self.get_next_goals = MagicMock(return_value=[])
        self.generate_report = MagicMock(return_value="Test Report")


def get_mock_mission_control():
    """Get a mock MissionControl instance."""
    return MockMissionControl()


def create_test_goal(goal_id="test_goal", **kwargs):
    """Create a test goal with default values."""
    defaults = {
        "id": goal_id,
        "title": f"Test Goal {goal_id}",
        "description": f"Description for {goal_id}",
        "status": GoalStatus.IN_PROGRESS,
        "priority": Priority.MEDIUM,
        "progress": 0.5,
        "created_at": datetime.utcnow() - timedelta(days=7),
        "updated_at": datetime.utcnow(),
        "metrics": {},
        "depends_on": [],
    }
    defaults.update(kwargs)
    return Goal(**defaults)


@pytest.fixture
def mock_mc():
    """Fixture providing a mock MissionControl instance."""
    return MockMissionControl()


@pytest.fixture
def test_client():
    """Fixture providing a test client with mocked dependencies."""
    with patch("src.mission_control.get_mission_control", new=MockMissionControl):
        from src.mission_control.web import app

        with TestClient(app) as client:
            yield client
