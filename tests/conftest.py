"""Pytest configuration and fixtures for the test suite."""

import asyncio
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import MagicMock, Mock, patch

import pytest

# Tests must never rely on a real production JWT secret.
os.environ.setdefault("JWT_SECRET", "test-jwt-secret-not-for-production")

from src.mission_control import Goal, GoalStatus, MissionControl, Priority


# Ignore neo_swarm and integration dirs — version-independent replacement
# for the old pytest_ignore_collect(path, config) hook (removed in pytest 8).
collect_ignore = ["neo_swarm", "integration"]


PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
pytest_plugins = ("pytest_asyncio",)


@pytest.fixture(autouse=True, scope="session")
def setup_environment():
    """Set up test environment variables."""
    os.environ["PYTHON_ENV"] = "test"
    os.environ["TESTING"] = "1"
    os.environ["GROQ_API_KEY"] = "test_grok_key"
    os.environ["QWEN_API_KEY"] = "test_qwen_key"
    os.environ["ANTHROPIC_API_KEY"] = "test_anthropic_key"


@pytest.fixture
def mock_grok_client():
    """Mock Grok API client."""
    with patch("src.ai.grok_interface.GrokAPIClient") as mock:
        mock.return_value.get_text_response.return_value = "Mocked Grok response"
        mock.return_value.get_json_response.return_value = {"result": "success"}
        yield mock


@pytest.fixture
def mock_qwen_client():
    """Mock Qwen API client."""
    with patch("src.ai_swarm_supervisor.providers.qwen_client.QwenClient") as mock:
        mock.return_value.generate_text.return_value = "Mocked Qwen response"
        mock.return_value.get_available_models.return_value = ["qwen-1.5-72b"]
        yield mock


@pytest.fixture
def mock_database():
    """Mock database connection."""
    with patch("src.core.supabase_client.create_client") as mock:
        mock.return_value = MagicMock()
        yield mock


class MockMissionControl(MissionControl):
    """Mock MissionControl for testing."""

    def __init__(self):
        super().__init__()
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


@pytest.fixture
def mock_mission_control():
    """Fixture providing a mock MissionControl instance."""
    return MockMissionControl()


@pytest.fixture
def test_goal():
    """Fixture providing a test goal."""
    return Goal(
        id="test_goal",
        title="Test Goal",
        description="A test goal",
        status=GoalStatus.IN_PROGRESS,
        priority=Priority.HIGH,
        progress=0.5,
    )


@pytest.fixture
def test_goals(test_goal):
    """Fixture providing a list of test goals."""
    return {
        test_goal.id: test_goal,
        "goal2": Goal(
            id="goal2",
            title="Another Goal",
            status=GoalStatus.NOT_STARTED,
            priority=Priority.MEDIUM,
        ),
    }


@pytest.fixture
def sample_product_data():
    """Sample product data for testing."""
    return [
        {"id": 1, "name": "Test Product 1", "price": 9.99},
        {"id": 2, "name": "Test Product 2", "price": 19.99},
    ]


@pytest.fixture
def event_loop():
    """Create an instance of the default event loop for each test case."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


def pytest_configure(config):
    """Pytest configuration hook."""
    config.addinivalue_line(
        "markers",
        "integration: mark test as integration test (deselect with '-m \"not integration\"')",
    )
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )


@pytest.fixture(autouse=True)
def reset_mocks():
    """Reset all mocks after each test."""
    from unittest.mock import patch

    # Ensure the module is imported under the `src.` namespace so that
    # mock.patch's getattr chain (src -> ai_swarm_supervisor -> ai_client)
    # resolves. Without this, every test errors with AttributeError.
    import src.ai_swarm_supervisor.ai_client  # noqa: F401

    with patch("src.ai_swarm_supervisor.ai_client.AIClient") as mock_ai_client:
        yield


@pytest.fixture
def temp_test_file(tmp_path):
    """Create a temporary test file."""

    def _create_file(content="", suffix=".py"):
        test_file = tmp_path / f"test_file{suffix}"
        test_file.write_text(content)
        return str(test_file)

    return _create_file
