import pytest
from fastapi.testclient import TestClient
from src.mission_control import Goal, get_mission_control
from src.mission_control.web import app

client = TestClient(app)


class TestAPIEndpoints:

    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test data before each test."""
        self.mc = get_mission_control()
        self.mc.goals = {}
        self.test_goal = Goal(
            id="test_goal",
            title="Test Goal",
            description="A test goal",
            status="in_progress",
            priority="HIGH",
        )
        self.mc.goals["test_goal"] = self.test_goal
        yield
        self.mc.goals = {}

    def test_get_goals(self):
        """Test getting all goals."""
        response = client.get("/api/goals")
        assert response.status_code == 200
        data = response.json()
        assert "goals" in data
        assert len(data["goals"]) == 1
        assert data["goals"][0]["id"] == "test_goal"

    def test_get_goal(self):
        """Test getting a specific goal."""
        response = client.get("/api/goals/test_goal")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == "test_goal"
        assert data["title"] == "Test Goal"

    def test_get_nonexistent_goal(self):
        """Test getting a non-existent goal returns 404."""
        response = client.get("/api/goals/nonexistent")
        assert response.status_code == 404

    def test_update_goal_progress(self):
        """Test updating goal progress."""
        response = client.put("/api/goals/test_goal/progress", json={"progress": 0.75})
        assert response.status_code == 200
        data = response.json()
        assert data["progress"] == 0.75
        assert data["status"] == "in_progress"

    def test_goal_dependencies(self):
        """Test goal dependencies are returned correctly."""
        self.mc.goals["dependent_goal"] = Goal(
            id="dependent_goal", title="Dependent Goal", depends_on=["test_goal"]
        )
        response = client.get("/api/goals/dependent_goal")
        assert response.status_code == 200
        data = response.json()
        assert data["is_blocked"] is False
        assert "test_goal" in data["blocked_by"]

    def test_goal_metrics(self):
        """Test goal metrics are included in the response."""
        self.test_goal.metrics = {"test_metric": 42}
        response = client.get("/api/goals/test_goal")
        assert response.status_code == 200
        data = response.json()
        assert "metrics" in data
        assert data["metrics"]["test_metric"] == 42
