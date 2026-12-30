import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from src.core.ai_system import AISystem
from src.core.learning_module import LearningModule
from src.core.metrics_manager import MetricsManager


@pytest.fixture
def tmp_data_dir(tmp_path):
    """Create a temporary data directory for tests."""
    return tmp_path / "ai_system_data"


@pytest.fixture
async def ai_system(tmp_data_dir):
    """Create an AISystem instance for testing."""
    system = AISystem(data_dir=tmp_data_dir)
    yield system
    await system.shutdown()


@pytest.mark.asyncio
async def test_task_execution_success(ai_system):
    """Test that a task can be executed successfully."""

    async def mock_task(x, y):
        await asyncio.sleep(0.1)
        return x + y

    task = {"type": "test", "id": "1"}
    result = await ai_system.execute_task(task, mock_task, 2, 3)
    assert result == 5


@pytest.mark.asyncio
async def test_task_execution_failure(ai_system):
    """Test that task failures are properly handled."""

    async def failing_task():
        await asyncio.sleep(0.1)
        raise ValueError("Test error")

    task = {"type": "failing", "id": "2"}
    with pytest.raises(ValueError):
        await ai_system.execute_task(task, failing_task)


def test_system_health(ai_system):
    """Test that system health can be checked."""
    health = ai_system.get_system_health()
    assert "status" in health
    assert "metrics" in health
    assert "learning" in health
    assert "performance" in health


@pytest.mark.asyncio
async def test_knowledge_persistence(tmp_data_dir):
    """Test that knowledge is properly saved and loaded."""
    system = AISystem(data_dir=tmp_data_dir)
    async def test_task():
        return "test"
    await system.execute_task({"type": "persistence_test", "id": "3"}, test_task)
    await system.shutdown()
    new_system = AISystem(data_dir=tmp_data_dir)
    assert "persistence_test" in new_system.learning.knowledge
    await new_system.shutdown()
