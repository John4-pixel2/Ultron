"""Tests for the workflow engine."""

import asyncio
from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest
from src.workflow import TaskResult, TaskStatus, WorkflowEngine, WorkflowTask


@pytest.fixture
def mock_task():
    """Create a mock task for testing."""

    async def mock_work():
        return "success"

    return WorkflowTask(
        name="test_task", execute=mock_work, max_retries=2, retry_delay=0.1
    )


@pytest.fixture
async def engine():
    """Create a workflow engine for testing with background processing disabled."""
    engine = WorkflowEngine(max_concurrent=2, enable_background_processing=False)
    async with engine as e:
        yield e


@pytest.mark.asyncio
async def test_add_task(engine, mock_task):
    """Test adding a task to the workflow."""
    task_id = engine.add_task(mock_task)
    assert task_id == mock_task.id
    assert engine.get_task(task_id) == mock_task


@pytest.mark.asyncio
async def test_task_execution(engine, mock_task):
    """Test basic task execution."""
    engine.add_task(mock_task)
    results = await engine.execute()
    assert mock_task.status == TaskStatus.COMPLETED
    assert mock_task.result is not None
    assert mock_task.result.success is True
    assert mock_task.result.output == "success"
    assert mock_task.started_at is not None
    assert mock_task.completed_at is not None
    assert mock_task.completed_at >= mock_task.started_at
    assert mock_task.id in results
    assert results[mock_task.id].output == "success"


@pytest.mark.asyncio
async def test_task_dependencies(engine):
    """Test task dependencies."""
    results = []

    async def task1():
        results.append("task1")
        return "task1_done"

    async def task2():
        results.append("task2")
        return "task2_done"

    async def task3():
        results.append("task3")
        return "task3_done"

    t1 = WorkflowTask(name="task1", execute=task1)
    t2 = WorkflowTask(name="task2", execute=task2)
    t3 = WorkflowTask(name="task3", execute=task3, depends_on=[t1.id, t2.id])
    engine.add_task(t1)
    engine.add_task(t2)
    engine.add_task(t3)
    await engine.execute()
    assert "task1" in results
    assert "task2" in results
    assert "task3" in results
    assert results.index("task3") > results.index("task1")
    assert results.index("task3") > results.index("task2")


@pytest.mark.asyncio
async def test_task_retries(engine):
    """Test task retry logic."""
    attempt = 0
    max_attempts = 2

    async def failing_task():
        nonlocal attempt
        attempt += 1
        if attempt <= max_attempts:
            raise ValueError(f"Failed attempt {attempt}")
        return "success"

    task = WorkflowTask(
        name="retry_task",
        execute=failing_task,
        max_retries=max_attempts + 1,
        retry_delay=0.1,
    )
    engine.add_task(task)
    results = await engine.execute()
    assert task.status == TaskStatus.COMPLETED
    assert task.result is not None
    assert task.result.success is True
    assert task.result.output == "success"
    assert attempt == max_attempts + 1
    assert task.id in results
    assert results[task.id].output == "success"


@pytest.mark.asyncio
async def test_task_timeout(engine):
    """Test task timeout handling."""

    async def long_running_task():
        await asyncio.sleep(1.0)
        return "should not get here"

    task = WorkflowTask(
        name="timeout_task", execute=long_running_task, timeout=0.1, max_retries=0
    )
    engine.add_task(task)
    results = await engine.execute()
    assert task.status == TaskStatus.FAILED
    assert task.result is not None
    assert task.result.success is False
    assert "timed out" in task.result.error.lower()
    assert task.id in results
    assert results[task.id].success is False


@pytest.mark.asyncio
async def test_concurrent_execution(engine):
    """Test that tasks run concurrently up to the limit."""
    in_progress = 0
    max_in_progress = 0

    async def concurrent_task(task_id):
        nonlocal in_progress, max_in_progress
        in_progress += 1
        max_in_progress = max(max_in_progress, in_progress)
        await asyncio.sleep(0.1)
        in_progress -= 1
        return f"task_{task_id}_done"

    num_tasks = 5
    for i in range(num_tasks):
        task = WorkflowTask(
            name=f"concurrent_task_{i}", execute=lambda i=i: concurrent_task(i)
        )
        engine.add_task(task)
    await engine.execute()
    assert max_in_progress <= engine.max_concurrent
    for task in engine.tasks.values():
        assert task.status == TaskStatus.COMPLETED
        assert task.result is not None
        assert task.result.success is True


@pytest.mark.asyncio
async def test_completion_callback(engine, mock_task):
    """Test task completion callbacks."""
    callback_called = False

    def on_complete(task):
        nonlocal callback_called
        callback_called = True
        assert task.id == mock_task.id
        assert task.status == TaskStatus.COMPLETED

    engine.add_task(mock_task)
    engine.add_completion_callback(on_complete)
    await engine.execute()
    assert callback_called is True


@pytest.mark.asyncio
async def test_workflow_status(engine):
    """Test workflow status reporting."""

    async def task1():
        await asyncio.sleep(0.1)
        return "task1_done"

    async def task2():
        await asyncio.sleep(0.1)
        return "task2_done"

    t1 = WorkflowTask(name="task1", execute=task1)
    t2 = WorkflowTask(name="task2", execute=task2, depends_on=[t1.id])
    engine.add_task(t1)
    engine.add_task(t2)
    assert t1.status == TaskStatus.PENDING
    assert t2.status == TaskStatus.PENDING
    exec_task = asyncio.create_task(engine.execute())
    await asyncio.sleep(0.05)
    status = engine.get_workflow_status()
    assert status["running_tasks"] > 0
    results = await exec_task
    assert t1.status == TaskStatus.COMPLETED
    assert t2.status == TaskStatus.COMPLETED
    assert t1.id in results
    assert t2.id in results
    assert results[t1.id].output == "task1_done"
    assert results[t2.id].output == "task2_done"
    status = engine.get_workflow_status()
    assert status["total_tasks"] == 2
    assert status["tasks_by_status"]["completed"] == 2
    assert status["running_tasks"] == 0
