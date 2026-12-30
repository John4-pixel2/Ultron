from datetime import datetime, timedelta

import pytest
from src.mission_control import Goal, GoalStatus, Priority


class TestGoalModel:

    def test_goal_creation(self):
        """Test basic goal creation."""
        goal = Goal(
            id="test_goal",
            title="Test Goal",
            description="A test goal",
            status=GoalStatus.NOT_STARTED,
            priority=Priority.MEDIUM,
        )
        assert goal.id == "test_goal"
        assert goal.title == "Test Goal"
        assert goal.status == GoalStatus.NOT_STARTED
        assert goal.priority == Priority.MEDIUM
        assert isinstance(goal.created_at, datetime)
        assert isinstance(goal.updated_at, datetime)
        assert goal.progress == 0.0

    def test_goal_progress_update(self):
        """Test updating goal progress."""
        goal = Goal(id="test_goal", title="Test Goal")
        goal.update_progress(0.5)
        assert goal.progress == 0.5
        assert goal.status == GoalStatus.IN_PROGRESS
        goal.update_progress(1.0)
        assert goal.status == GoalStatus.COMPLETED
        goal.update_progress(1.5)
        assert goal.progress == 1.0

    def test_goal_serialization(self):
        """Test goal serialization to dictionary."""
        goal = Goal(
            id="test_goal",
            title="Test Goal",
            status=GoalStatus.IN_PROGRESS,
            priority=Priority.HIGH,
        )
        data = goal.to_dict()
        assert data["id"] == "test_goal"
        assert data["status"] == "in_progress"
        assert data["priority"] == "HIGH"
        assert "created_at" in data
        assert "updated_at" in data

    def test_goal_deserialization(self):
        """Test creating goal from dictionary."""
        data = {
            "id": "test_goal",
            "title": "Test Goal",
            "status": "in_progress",
            "priority": "HIGH",
            "created_at": "2023-01-01T00:00:00",
            "updated_at": "2023-01-02T00:00:00",
            "progress": 0.5,
        }
        goal = Goal.from_dict(data)
        assert goal.id == "test_goal"
        assert goal.status == GoalStatus.IN_PROGRESS
        assert goal.priority == Priority.HIGH
        assert goal.progress == 0.5
        assert isinstance(goal.created_at, datetime)
        assert isinstance(goal.updated_at, datetime)
