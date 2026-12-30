"""
Integration tests for the Autonomous Supervisor.

This test demonstrates how the supervisor handles different types of tasks,
including success, failure, retries, and dependencies.
"""
import asyncio
import logging
import random
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

import pytest
from src.core.autonomous_supervisor import (
    AutonomousSupervisor,
    Task,
    TaskPriority,
    TaskStatus,
)
from src.core.learning_module import LearningModule
from src.core.metrics_manager import MetricsManager
from src.core.performance_tracker import PerformanceTracker

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', handlers=[logging.StreamHandler(), logging.FileHandler('supervisor_test.log')])
logger = logging.getLogger(__name__)

@pytest.fixture
async def supervisor():
    """Create a test supervisor instance."""
    metrics = MetricsManager()
    import tempfile
    from pathlib import Path
    temp_dir = Path(tempfile.mkdtemp())
    temp_file = temp_dir / 'learning_data.json'
    learning = LearningModule(persistence_path=temp_file)
    performance = PerformanceTracker()
    supervisor = AutonomousSupervisor(metrics=metrics, learning=learning, performance=performance, max_concurrent_tasks=3)
    yield supervisor
    await supervisor.shutdown()

async def simulate_work(duration: float, success: bool=True, task_id: str=None):
    """Simulate work that takes some time and may fail."""
    logger.info(f'Task {task_id or 'unknown'}: Starting work for {duration:.1f}s')
    await asyncio.sleep(duration)
    if not success:
        error_msg = f'Task {task_id or 'unknown'} failed after {duration:.1f}s'
        logger.error(error_msg)
        raise RuntimeError(error_msg)
    result = f'Completed in {duration:.1f}s'
    logger.info(f'Task {task_id or 'unknown'}: {result}')
    return result

@pytest.mark.asyncio
async def test_supervisor_workflow(capsys, supervisor):
    """Test the supervisor with a realistic workflow."""
    logger.info('\n' + '=' * 80)
    logger.info('STARTING SUPERVISOR DEMONSTRATION')
    logger.info('=' * 80)
    tasks = [Task(id='data_fetch', name='Fetch Data from API', coro=lambda: simulate_work(1.0, True, 'data_fetch'), priority=TaskPriority.HIGH, max_retries=2, metadata={'source': 'api.example.com'}), Task(id='data_process', name='Process Data', coro=lambda: simulate_work(2.0, True, 'data_process'), priority=TaskPriority.NORMAL, dependencies=['data_fetch'], metadata={'algorithm': 'ml-model-v1'}), Task(id='report_generate', name='Generate Report', coro=lambda: simulate_work(1.5, True, 'report_generate'), priority=TaskPriority.LOW, dependencies=['data_process'], metadata={'format': 'pdf'}), Task(id='periodic_cleanup', name='Cleanup Temporary Files', coro=lambda: simulate_work(0.5, False, 'periodic_cleanup'), priority=TaskPriority.LOW, max_retries=1, metadata={'target': '/tmp'}), Task(id='health_check', name='System Health Check', coro=lambda: simulate_work(0.2, True, 'health_check'), priority=TaskPriority.CRITICAL, metadata={'component': 'all'})]
    for task in tasks:
        await supervisor.submit_task(task)
    start_time = datetime.now()
    timeout = 20
    while (datetime.now() - start_time).total_seconds() < timeout:
        status = {task.id: {'status': task.status.name, 'retries': getattr(task, 'retry_count', 0), 'result': getattr(task, 'result', 'N/A'), 'error': str(getattr(task, 'error', 'None'))} for task in tasks}
        logger.info('\n' + '-' * 40)
        logger.info('TASK STATUS AT %ds', (datetime.now() - start_time).seconds)
        logger.info('-' * 40)
        for task_id, info in status.items():
            logger.info(f'{task_id:15} | {info['status']:10} | Retries: {info['retries']} | Result: {info['result']}')
        if all((task.status in {TaskStatus.COMPLETED, TaskStatus.FAILED} for task in tasks)):
            logger.info('All tasks completed!')
            break
        await asyncio.sleep(1)
    else:
        logger.warning('Test timed out before all tasks completed')
    logger.info('\n' + '=' * 80)
    logger.info('TEST COMPLETED - FINAL METRICS')
    logger.info('=' * 80)
    metrics = supervisor.metrics.get_metrics()
    for name, metric in metrics.items():
        logger.info(f'{name}: {metric.value} (tags: {metric.tags})')
    health_task = next((t for t in tasks if t.id == 'health_check'))
    assert health_task.status == TaskStatus.COMPLETED, 'Critical health check failed'
    cleanup_task = next((t for t in tasks if t.id == 'periodic_cleanup'))
    assert cleanup_task.retry_count > 0, 'Failed task should have been retried'
    logger.info('\nTest completed successfully!')
if __name__ == '__main__':
    asyncio.run(test_supervisor_workflow(None, None))
