"""
Autonomous Supervisor Module

This module extends the AI system with autonomous decision-making capabilities,
self-healing, and resource management for the AI swarm.
"""

import asyncio
import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Any, Callable, Coroutine, Dict, List, Optional

from .learning_module import LearningModule
from .metrics_manager import Metric, MetricsManager, MetricType
from .performance_tracker import PerformanceTracker

logger = logging.getLogger(__name__)


class TaskPriority(Enum):
    CRITICAL = 1
    HIGH = 2
    NORMAL = 3
    LOW = 4


class TaskStatus(Enum):
    PENDING = auto()
    RUNNING = auto()
    COMPLETED = auto()
    FAILED = auto()
    RETRYING = auto()


@dataclass
class Task:
    """Represents a task in the autonomous system."""

    id: str
    name: str
    coro: Callable[..., Coroutine]
    priority: TaskPriority = TaskPriority.NORMAL
    max_retries: int = 3
    retry_delay: float = 1.0
    dependencies: List[str] = field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    result: Any = None
    error: Optional[Exception] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        self.retry_count = 0


class AutonomousSupervisor:
    """
    Autonomous supervisor that manages tasks, resources, and self-healing
    for the AI swarm system.
    """

    def __init__(
        self,
        metrics: MetricsManager,
        learning: LearningModule,
        performance: PerformanceTracker,
        max_concurrent_tasks: int = 10,
    ):
        """
        Initialize the autonomous supervisor.

        Args:
            metrics: Metrics manager instance
            learning: Learning module instance
            performance: Performance tracker instance
            max_concurrent_tasks: Maximum number of concurrent tasks
        """
        self.metrics = metrics
        self.learning = learning
        self.performance = performance
        self.max_concurrent_tasks = max_concurrent_tasks
        self.tasks: Dict[str, Task] = {}
        self.task_queue = asyncio.PriorityQueue()
        self.running_tasks: Dict[str, asyncio.Task] = {}
        self.task_complete_event = asyncio.Event()
        self._shutdown = False
        self._register_metrics()
        self.scheduler_task = asyncio.create_task(self._task_scheduler())
        self.health_check_task = asyncio.create_task(self._health_monitor())

    def _register_metrics(self):
        """Register metrics for the supervisor."""
        self.metrics.register_metric(
            "supervisor.tasks.total",
            "Total number of tasks processed",
            MetricType.COUNTER,
        )
        self.metrics.register_metric(
            "supervisor.tasks.active",
            "Number of currently active tasks",
            MetricType.GAUGE,
        )
        self.metrics.register_metric(
            "supervisor.tasks.failed", "Number of failed tasks", MetricType.COUNTER
        )

    async def submit_task(self, task: Task):
        """
        Submit a new task to the supervisor.

        Args:
            task: Task to submit
        """
        if task.id in self.tasks:
            raise ValueError(f"Task with id {task.id} already exists")
        self.tasks[task.id] = task
        priority = task.priority.value
        await self.task_queue.put((priority, task.id))
        logger.info(f"Submitted task: {task.name} (id: {task.id})")

    async def _task_scheduler(self):
        """Background task that schedules and manages task execution."""
        while not self._shutdown:
            while len(self.running_tasks) >= self.max_concurrent_tasks:
                await asyncio.sleep(0.1)
            try:
                _, task_id = await asyncio.wait_for(self.task_queue.get(), timeout=1.0)
                task = self.tasks[task_id]
                if not self._check_dependencies(task):
                    await self.task_queue.put((task.priority.value, task.id))
                    continue
                self._execute_task(task)
            except asyncio.QueueEmpty:
                continue
            except Exception as e:
                logger.error(f"Error in task scheduler: {e}")

    def _check_dependencies(self, task: Task) -> bool:
        """Check if all dependencies for a task are met."""
        for dep_id in task.dependencies:
            if dep_id not in self.tasks:
                logger.warning(f"Dependency {dep_id} not found for task {task.id}")
                return False
            dep = self.tasks[dep_id]
            if dep.status != TaskStatus.COMPLETED:
                return False
        return True

    def _execute_task(self, task: Task):
        """Execute a task with proper error handling and retries."""

        async def task_wrapper():
            task.start_time = datetime.utcnow()
            task.status = TaskStatus.RUNNING
            try:
                result = await task.coro()
                task.status = TaskStatus.COMPLETED
                task.result = result
                self.metrics.increment(
                    "supervisor.tasks.total", tags={"status": "success"}
                )
                self.learning.record_success(
                    task={"id": task.id, "name": task.name},
                    context={"metadata": task.metadata},
                )
                logger.info(f"Task completed: {task.name} (id: {task.id})")
            except Exception as e:
                task.status = TaskStatus.FAILED
                task.error = e
                self.metrics.increment(
                    "supervisor.tasks.failed", tags={"error": str(e)}
                )
                self.learning.record_failure(
                    task={"id": task.id, "name": task.name},
                    error=str(e),
                    context={"metadata": task.metadata},
                )
                if task.retry_count < task.max_retries:
                    task.retry_count += 1
                    task.status = TaskStatus.RETRYING
                    logger.warning(
                        f"Task failed (attempt {task.retry_count}/{task.max_retries}): {task.name} - {e}"
                    )
                    asyncio.create_task(self._retry_task(task))
                else:
                    logger.error(
                        f"Task failed after {task.max_retries} attempts: {task.name} - {e}"
                    )
            finally:
                task.end_time = datetime.utcnow()
                self.running_tasks.pop(task.id, None)
                self.metrics.gauge("supervisor.tasks.active", len(self.running_tasks))
                self.task_complete_event.set()

        task_future = asyncio.create_task(task_wrapper())
        self.running_tasks[task.id] = task_future
        self.metrics.gauge("supervisor.tasks.active", len(self.running_tasks))
        task_future.add_done_callback(lambda _: self.running_tasks.pop(task.id, None))

    async def _retry_task(self, task: Task):
        """Schedule a task for retry after a delay."""
        await asyncio.sleep(task.retry_delay * 2 ** (task.retry_count - 1))
        task.status = TaskStatus.PENDING
        await self.task_queue.put((task.priority.value, task.id))

    async def _health_monitor(self):
        """Background task that monitors system health."""
        while not self._shutdown:
            for task_id, task in list(self.running_tasks.items()):
                task_info = self.tasks.get(task_id)
                if task_info and task_info.start_time:
                    runtime = (datetime.utcnow() - task_info.start_time).total_seconds()
                    if runtime > 300:
                        logger.warning(
                            f"Task {task_info.name} (id: {task_id}) has been running for {runtime:.1f} seconds"
                        )
            logger.info(
                f"System status - Active: {len(self.running_tasks)} | Pending: {self.task_queue.qsize()} | Total: {len(self.tasks)}"
            )
            await asyncio.sleep(60)

    async def shutdown(self):
        """Gracefully shut down the supervisor."""
        logger.info("Shutting down autonomous supervisor...")
        self._shutdown = True
        if hasattr(self, "scheduler_task"):
            self.scheduler_task.cancel()
            try:
                await self.scheduler_task
            except asyncio.CancelledError:
                pass
        if hasattr(self, "health_check_task"):
            self.health_check_task.cancel()
            try:
                await self.health_check_task
            except asyncio.CancelledError:
                pass
        if self.running_tasks:
            logger.info(f"Waiting for {len(self.running_tasks)} tasks to complete...")
            await asyncio.wait(
                list(self.running_tasks.values()),
                timeout=30.0,
                return_when=asyncio.ALL_COMPLETED,
            )
        logger.info("Autonomous supervisor shutdown complete")
