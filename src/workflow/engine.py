"""
Workflow Engine for managing and executing tasks with dependencies.
"""

import asyncio
import logging
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Awaitable, Callable, Dict, List, Optional, Union

from ..utils.enhanced_logging import log_with_context
import os

_FAST_TESTS = os.getenv("FAST_TESTS", "").lower() in ("1", "true", "yes")


async def _sleep(seconds: float) -> None:
    """Sleep helper honouring FAST_TESTS to keep CI runs tight."""
    if _FAST_TESTS and seconds > 0.01:
        await asyncio.sleep(0)
        return
    await asyncio.sleep(seconds)



class TaskStatus(Enum):
    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"


@dataclass
class TaskResult:
    success: bool
    output: Any = None
    error: Optional[str] = None
    execution_time: Optional[float] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class WorkflowTask:
    name: str
    execute: Callable[..., Awaitable[Any]]
    id: str = field(default_factory=lambda: f"task_{uuid.uuid4().hex[:8]}")
    args: List[Any] = field(default_factory=list)
    kwargs: Dict[str, Any] = field(default_factory=dict)
    depends_on: List[str] = field(default_factory=list)
    max_retries: int = 3
    retry_delay: float = 1.0
    timeout: Optional[float] = None
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[TaskResult] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "status": self.status.value,
            "depends_on": self.depends_on,
            "max_retries": self.max_retries,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": (
                self.completed_at.isoformat() if self.completed_at else None
            ),
            "result": (
                {
                    "success": self.result.success if self.result else None,
                    "error": self.result.error if self.result else None,
                    "execution_time": (
                        self.result.execution_time if self.result else None
                    ),
                }
                if self.result
                else None
            ),
        }


class WorkflowEngine:
    """A workflow engine that manages task execution with dependencies and retries.

    The engine can operate in two modes:
    1. With background processing (default): Starts a background task to process tasks
    2. Without background processing: Processes tasks only when execute() is called
    """

    def __init__(
        self, max_concurrent: int = 5, enable_background_processing: bool = True
    ):
        """
        Initialize the workflow engine.

        Args:
            max_concurrent: Maximum number of concurrent tasks
            enable_background_processing: If True, starts a background task to process tasks.
                                        If False, tasks are only processed when execute() is called.
        """
        self.tasks: Dict[str, WorkflowTask] = {}
        self.max_concurrent = max(max_concurrent, 1)
        self._task_queue = None  # lazy: bound to loop of first await
        self._running_tasks: Dict[str, asyncio.Task] = {}
        self._task_completion_callbacks = []
        self._workflow_id = f"wf_{uuid.uuid4().hex[:8]}"
        self._logger = logging.getLogger("workflow")
        self._shutdown_event = asyncio.Event()
        self._processor_task = None
        self._enable_background_processing = enable_background_processing
        if enable_background_processing:
            try:
                self._processor_task = asyncio.create_task(self._process_tasks())
                self._logger.info(
                    f"Started background task processor for workflow {self._workflow_id}"
                )
            except RuntimeError as e:
                self._logger.warning(
                    f"Failed to start background processor (no event loop?): {e}. Background processing disabled. Use execute() to process tasks."
                )
                self._enable_background_processing = False

    def add_task(self, task: WorkflowTask) -> str:
        """Add a task to the workflow."""
        if task.id in self.tasks:
            raise ValueError(f"Task with ID {task.id} already exists")
        self.tasks[task.id] = task
        log_with_context(
            self._logger,
            "debug",
            f"Added task to workflow: {task.name} (ID: {task.id})",
            {"task_id": task.id, "task_name": task.name, "depends_on": task.depends_on},
        )
        return task.id

    def get_task(self, task_id: str) -> Optional[WorkflowTask]:
        """Get a task by ID."""
        return self.tasks.get(task_id)

    def get_task_status(self, task_id: str) -> Optional[TaskStatus]:
        """Get the status of a task."""
        task = self.get_task(task_id)
        return task.status if task else None

    def get_workflow_status(self) -> Dict[str, Any]:
        """Get the status of the entire workflow."""
        tasks_by_status = {status.value: 0 for status in TaskStatus}
        for task in self.tasks.values():
            tasks_by_status[task.status.value] += 1
        inline_running = sum(
            1
            for task in self.tasks.values()
            if task.status == TaskStatus.RUNNING and task.id not in self._running_tasks
        )
        return {
            "workflow_id": self._workflow_id,
            "total_tasks": len(self.tasks),
            "tasks_by_status": tasks_by_status,
            "running_tasks": len(self._running_tasks) + inline_running,
        }

    async def _run_task_inline(self, task: WorkflowTask) -> None:
        """Run one task through the full lifecycle when no background processor exists."""
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.utcnow()
        try:
            result = await self._execute_task(task)
            task.result = result
            task.status = TaskStatus.COMPLETED if result.success else TaskStatus.FAILED
        except Exception as e:  # defensive: mirror processor semantics
            task.result = TaskResult(
                success=False, error=str(e), execution_time=0, metadata={"inline_error": True}
            )
            task.status = TaskStatus.FAILED
            self._logger.error(f"Inline task failure: {task.name} - {e}")
        finally:
            task.completed_at = datetime.utcnow()
            self._running_tasks.pop(task.id, None)
            for dependent in self.tasks.values():
                if task.id in dependent.depends_on and dependent.status == TaskStatus.PENDING:
                    dependent.status = TaskStatus.QUEUED
                    await self._q().put(dependent.id)
            for callback in self._task_completion_callbacks:
                try:
                    callback(task)
                except Exception as cb_err:
                    self._logger.warning(f"Completion callback error: {cb_err}")

    def _dependencies_ready(self, task: WorkflowTask) -> bool:
        for dep_id in task.depends_on:
            dep = self.tasks.get(dep_id)
            if dep is None or dep.status != TaskStatus.COMPLETED:
                return False
        return True

    async def execute(self) -> Dict[str, TaskResult]:
        """
        Execute the workflow.

        Returns:
            Dictionary mapping task IDs to their results
        """
        log_with_context(
            self._logger,
            "info",
            f"Starting workflow execution: {self._workflow_id}",
            {"workflow_id": self._workflow_id, "total_tasks": len(self.tasks)},
        )
        initial_tasks = [
            task
            for task in self.tasks.values()
            if not task.depends_on and task.status == TaskStatus.PENDING
        ]
        for task in initial_tasks:
            task.status = TaskStatus.QUEUED
            await self._q().put(task.id)
        processed = set()
        guard = 0
        limit = len(self.tasks) * 2 + 4
        bg_active = lambda: self._processor_task is not None and not self._processor_task.done()
        while True:
            if self._q().empty() and not self._running_tasks:
                pending = [
                    t_obj for t_obj in self.tasks.values()
                    if t_obj.status in (TaskStatus.PENDING, TaskStatus.QUEUED)
                ]
                runnable = [t_obj for t_obj in pending if self._dependencies_ready(t_obj)]
                blocked = [t_obj for t_obj in pending if not self._dependencies_ready(t_obj)]
                if not runnable and blocked:
                    for t_obj in blocked:
                        t_obj.status = TaskStatus.FAILED
                        t_obj.result = TaskResult(
                            success=False,
                            error="dependency not completed",
                            execution_time=0,
                            metadata={"skipped": True},
                        )
                    break
                if not runnable:
                    break
                if bg_active():
                    await _sleep(0.05)
                    guard += 1
                    if guard > limit * 20:
                        break
                    continue
                for t_obj in runnable:
                    t_obj.status = TaskStatus.QUEUED
                    await self._q().put(t_obj.id)
            if bg_active():
                await _sleep(0.05)
                guard += 1
                if guard > limit * 20:
                    break
                continue
            while not self._q().empty():
                task_id = self._q().get_nowait()
                if task_id in processed:
                    continue
                processed.add(task_id)
                task_obj = self.tasks.get(task_id)
                if task_obj is None:
                    continue
                await self._run_task_inline(task_obj)
            guard += 1
            if guard > limit:
                break
        results = {}
        for task_id, task in self.tasks.items():
            if task.result:
                results[task_id] = task.result
        log_with_context(
            self._logger,
            "info",
            f"Workflow completed: {self._workflow_id}",
            {
                "workflow_id": self._workflow_id,
                "completed_tasks": sum(
                    (1 for t in self.tasks.values() if t.status == TaskStatus.COMPLETED)
                ),
                "failed_tasks": sum(
                    (1 for t in self.tasks.values() if t.status == TaskStatus.FAILED)
                ),
            },
        )
        return results


    def _q(self) -> "asyncio.Queue":
        """Return the task queue, creating it lazily on the running loop."""
        if self._task_queue is None:
            self._task_queue = asyncio.Queue()
        return self._task_queue

    async def _process_tasks(self) -> None:
        """Background task processor."""
        while True:
            try:
                task_id = await asyncio.wait_for(self._q().get(), timeout=1.0)
            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                raise
            task = self.tasks.get(task_id)
            if not task:
                continue
            if not self._check_dependencies(task):
                await self._q().put(task_id)
                continue
            if len(self._running_tasks) >= self.max_concurrent:
                await self._q().put(task_id)
                continue
            task.status = TaskStatus.RUNNING
            task.started_at = datetime.utcnow()
            log_with_context(
                self._logger,
                "info",
                f"Starting task: {task.name}",
                {"task_id": task.id, "task_name": task.name},
            )
            task_future = asyncio.create_task(self._execute_task(task))
            self._running_tasks[task_id] = task_future
            task_future.add_done_callback(
                lambda f, t=task: self._on_task_complete(f, t)
            )

    def _check_dependencies(self, task: WorkflowTask) -> bool:
        """Check if all dependencies for a task are satisfied."""
        for dep_id in task.depends_on:
            dep_task = self.tasks.get(dep_id)
            if not dep_task or dep_task.status != TaskStatus.COMPLETED:
                return False
        return True

    async def _execute_task(self, task: WorkflowTask) -> TaskResult:
        """Execute a single task with retry logic."""
        attempt = 0
        last_error = None
        while attempt <= task.max_retries:
            try:
                start_time = asyncio.get_event_loop().time()
                result = await asyncio.wait_for(
                    task.execute(*task.args, **task.kwargs), timeout=task.timeout
                )
                execution_time = asyncio.get_event_loop().time() - start_time
                task_result = TaskResult(
                    success=True,
                    output=result,
                    execution_time=execution_time,
                    metadata={"attempts": attempt + 1},
                )
                log_with_context(
                    self._logger,
                    "info",
                    f"Task completed: {task.name}",
                    {
                        "task_id": task.id,
                        "task_name": task.name,
                        "execution_time": execution_time,
                        "attempt": attempt + 1,
                    },
                )
                return task_result
            except asyncio.TimeoutError:
                error_msg = f"Task {task.name} timed out after {task.timeout}s"
                last_error = TimeoutError(error_msg)
                log_with_context(
                    self._logger,
                    "warning",
                    error_msg,
                    {
                        "task_id": task.id,
                        "task_name": task.name,
                        "attempt": attempt + 1,
                    },
                )
            except Exception as e:
                last_error = e
                log_with_context(
                    self._logger,
                    "error",
                    f"Task {task.name} failed: {str(e)}",
                    {
                        "task_id": task.id,
                        "task_name": task.name,
                        "attempt": attempt + 1,
                        "error": str(e),
                        "error_type": e.__class__.__name__,
                    },
                    exc_info=True,
                )
            attempt += 1
            if attempt <= task.max_retries:
                await _sleep(task.retry_delay * 2 ** (attempt - 1))
        return TaskResult(
            success=False,
            error=str(last_error) if last_error else "Unknown error",
            execution_time=0,
            metadata={"attempts": attempt},
        )

    def _on_task_complete(self, future: asyncio.Future, task: WorkflowTask) -> None:
        """Handle task completion."""
        try:
            task.result = future.result()
            task.status = TaskStatus.COMPLETED
            log_with_context(
                self._logger,
                "debug",
                f"Task completed: {task.name}",
                {"task_id": task.id, "task_name": task.name},
            )
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.result = TaskResult(
                success=False,
                error=str(e),
                execution_time=0,
                metadata={"error_type": e.__class__.__name__},
            )
            log_with_context(
                self._logger,
                "error",
                f"Task failed: {task.name} - {str(e)}",
                {"task_id": task.id, "task_name": task.name},
                exc_info=True,
            )
        finally:
            task.completed_at = datetime.utcnow()
            self._running_tasks.pop(task.id, None)
            for dependent in self.tasks.values():
                if (
                    task.id in dependent.depends_on
                    and dependent.status == TaskStatus.PENDING
                ):
                    dependent.status = TaskStatus.QUEUED
                    asyncio.create_task(self._q().put(dependent.id))
            for callback in self._task_completion_callbacks:
                try:
                    callback(task)
                except Exception as e:
                    log_with_context(
                        self._logger,
                        "error",
                        f"Error in task completion callback: {str(e)}",
                        {"task_id": task.id, "task_name": task.name},
                        exc_info=True,
                    )

    def add_completion_callback(self, callback: Callable[[WorkflowTask], None]) -> None:
        """Add a callback to be called when a task completes."""
        self._task_completion_callbacks.append(callback)

    async def __aenter__(self):
        """Async context manager entry point."""
        if self._enable_background_processing and (not self._processor_task):
            _old = self._processor_task
            if _old is not None and not _old.done():
                try:
                    _old.cancel()
                except Exception:
                    pass
            self._processor_task = asyncio.create_task(self._process_tasks())
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit point - ensures proper cleanup."""
        await self.close()

    async def close(self):
        """Clean up resources."""
        if self._processor_task and (not self._processor_task.done()):
            self._processor_task.cancel()
            try:
                await self._processor_task
            except asyncio.CancelledError:
                pass
            except Exception as e:
                self._logger.error(
                    f"Error during processor task cleanup: {e}", exc_info=True
                )
            try:
                await self._processor_task
            except asyncio.CancelledError:
                pass
        for task in self._running_tasks.values():
            if not task.done():
                task.cancel()
        if self._running_tasks:
            await asyncio.wait(
                list(self._running_tasks.values()),
                timeout=5.0,
                return_when=asyncio.ALL_COMPLETED,
            )


async def example_task(name: str, duration: float = 1.0) -> str:
    """Example task that simulates work."""
    await asyncio.sleep(duration)
    return f"Task {name} completed in {duration:.1f}s"


async def main():
    engine = WorkflowEngine(max_concurrent=2)
    task1 = WorkflowTask(
        name="task1", execute=lambda: example_task("task1", 1.0), max_retries=2
    )
    task2 = WorkflowTask(
        name="task2", execute=lambda: example_task("task2", 2.0), max_retries=1
    )
    task3 = WorkflowTask(
        name="task3",
        execute=lambda: example_task("task3", 1.5),
        depends_on=[task1.id, task2.id],
        max_retries=3,
    )
    engine.add_task(task1)
    engine.add_task(task2)
    engine.add_task(task3)

    def on_task_complete(task: WorkflowTask):
        print(f"Task completed: {task.name} (status: {task.status})")
        if task.result:
            if task.result.success:
                print(f"  Result: {task.result.output}")
            else:
                print(f"  Error: {task.result.error}")

    engine.add_completion_callback(on_task_complete)
    results = await engine.execute()
    print("\nWorkflow execution complete!")
    print(f"Results: {results}")
    await engine.close()


if __name__ == "__main__":
    import logging

    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
