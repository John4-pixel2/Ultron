"""
AI System Integration Module

This module integrates all AI system components (metrics, learning, performance tracking)
into a cohesive system with a unified interface.
"""

import asyncio
import logging
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Union

from .learning_module import LearningModule, TaskKnowledge
from .metrics_manager import Metric, MetricsManager, MetricType
from .performance_tracker import PerformanceTracker, performance_tracker

logger = logging.getLogger(__name__)


class AISystem:
    """
    Main AI system class that integrates metrics, learning, and performance tracking.

    This class provides a unified interface for:
    - Collecting and analyzing metrics
    - Learning from system behavior and outcomes
    - Tracking and optimizing performance
    - Managing system health and alerts
    """

    def __init__(self, data_dir: Union[str, Path] = "data"):
        """
        Initialize the AI system.

        Args:
            data_dir: Base directory for storing metrics, knowledge, and other data
        """
        self.data_dir = Path(data_dir)
        self._setup_directories()
        self.metrics = MetricsManager()
        self.learning = LearningModule(
            persistence_path=self.data_dir / "learning" / "knowledge.json"
        )
        self.performance = PerformanceTracker()
        self._register_default_health_checks()
        logger.info("AI System initialized")

    def _setup_directories(self):
        """Ensure all required directories exist."""
        dirs = [
            self.data_dir,
            self.data_dir / "metrics",
            self.data_dir / "learning",
            self.data_dir / "logs",
        ]
        for dir_path in dirs:
            dir_path.mkdir(parents=True, exist_ok=True)

    def _register_default_health_checks(self):
        """Register default system health checks."""
        self.metrics.register_alert(
            name="high_error_rate",
            condition=lambda metric: metric.name.startswith("counter.errors")
            and metric.value > 10,
            handler=self._handle_high_error_rate,
            severity="error",
        )
        self.metrics.register_alert(
            name="performance_degradation",
            condition=self._check_performance_degradation,
            handler=self._handle_performance_issue,
            severity="warning",
        )

    def _handle_high_error_rate(self, metric: Metric):
        """Handle high error rate alerts."""
        error_type = metric.tags.get("error", "unknown")
        logger.warning(
            f"High error rate detected for {error_type}: {metric.value} errors"
        )
        self.learning.record_failure(
            task={"type": "system_alert", "name": "high_error_rate"},
            error=f"High error rate: {error_type}",
            context={"metric": metric.name, "value": metric.value, "tags": metric.tags},
        )

    def _check_performance_degradation(self, metric: Metric) -> bool:
        """Check for performance degradation patterns."""
        if not metric.name.endswith("_duration_seconds"):
            return False
        history = self.metrics.query(
            name=metric.name,
            start_time=datetime.utcnow() - timedelta(hours=1),
            agg="avg",
        )
        if not history:
            return False
        avg_duration = history[0]["value"]
        baseline = self.learning.get_success_rate(metric.name) or 1.0
        return avg_duration > baseline * 2

    def _handle_performance_issue(self, metric: Metric):
        """Handle performance degradation alerts."""
        operation = metric.name.replace("_duration_seconds", "")
        logger.warning(
            f"Performance degradation detected in {operation}: {metric.value:.2f}s"
        )
        self.learning.record_failure(
            task={"type": "performance_alert", "operation": operation},
            error=f"Performance degradation in {operation}",
            context={
                "metric": metric.name,
                "value": metric.value,
                "threshold": self.learning.get_success_rate(metric.name) * 2,
            },
        )

    async def execute_task(
        self, task: Dict[str, Any], task_func: Callable, *args, **kwargs
    ):
        """
        Execute a task with full instrumentation.

        Args:
            task: Task metadata (type, id, etc.)
            task_func: The function to execute
            *args: Positional arguments to pass to task_func
            **kwargs: Keyword arguments to pass to task_func

        Returns:
            The result of task_func(*args, **kwargs)
        """
        task_type = task.get("type", "unknown")
        task_id = task.get("id", "unknown")
        start_time = time.time()
        self.metrics.increment_counter(
            f"task.{task_type}.started", tags={"task_id": task_id}
        )
        try:
            with self.performance.track(f"task_{task_type}"):
                result = await task_func(*args, **kwargs)
            duration = time.time() - start_time
            self.metrics.observe_histogram(
                f"task.{task_type}.duration",
                duration,
                tags={"status": "success", "task_id": task_id},
            )
            self.learning.record_success(
                task=task,
                duration=duration,
                context={
                    "result": str(result)[:1000],
                    "args": str(args),
                    "kwargs": {k: str(v) for k, v in kwargs.items()},
                },
            )
            return result
        except Exception as e:
            duration = time.time() - start_time
            error_type = type(e).__name__
            self.metrics.increment_counter(
                f"task.{task_type}.errors",
                tags={"error": error_type, "task_id": task_id},
            )
            self.metrics.observe_histogram(
                f"task.{task_type}.duration",
                duration,
                tags={"status": "error", "error": error_type, "task_id": task_id},
            )
            self.learning.record_failure(
                task=task,
                error=error_type,
                context={
                    "error": str(e),
                    "args": str(args),
                    "kwargs": {k: str(v) for k, v in kwargs.items()},
                    "duration": duration,
                },
            )
            raise

    def get_system_health(self) -> Dict[str, Any]:
        """Get current system health status."""
        return {
            "status": "healthy",
            "metrics": {
                "total_metrics": len(self.metrics.metrics),
                "tasks_completed": sum(
                    (
                        1
                        for m in self.metrics.metrics.values()
                        if m
                        and m[0].name.startswith("task.")
                        and m[0].name.endswith(".completed")
                    )
                ),
                "error_rate": self._calculate_error_rate(),
            },
            "learning": {
                "knowledge_base_size": len(self.learning.knowledge),
                "success_rate": self.learning.get_success_rate("all"),
            },
            "performance": {
                "avg_response_time": self.performance.get_avg_duration(
                    "task_execution"
                ),
                "throughput": self._calculate_throughput(),
            },
            "timestamp": datetime.utcnow().isoformat(),
        }

    def _calculate_error_rate(self) -> float:
        """Calculate the current error rate."""
        errors = sum(
            (
                sum((m.value for m in metrics if m.metric_type == MetricType.COUNTER))
                for name, metrics in self.metrics.metrics.items()
                if "error" in name.lower()
            )
        )
        total = sum(
            (
                sum((m.value for m in metrics if m.metric_type == MetricType.COUNTER))
                for name, metrics in self.metrics.metrics.items()
                if name.startswith("task.")
            )
        )
        return errors / total if total > 0 else 0.0

    def _calculate_throughput(self) -> float:
        """Calculate the current throughput in tasks per second."""
        now = datetime.utcnow()
        one_min_ago = now - timedelta(minutes=1)
        completed_tasks = 0
        for name, metrics in self.metrics.metrics.items():
            if name.startswith("task.") and name.endswith(".completed"):
                completed_tasks += sum(
                    (1 for m in metrics if m.timestamp >= one_min_ago)
                )
        return completed_tasks / 60

    async def shutdown(self):
        """Gracefully shut down the AI system."""
        logger.info("Shutting down AI system...")
        self.learning.save_knowledge()
        self.metrics.save_to_file(self.data_dir / "metrics" / "latest_metrics.json")
        logger.info("AI system shutdown complete")


ai_system = AISystem()
if __name__ == "__main__":
    import asyncio

    async def example_task():
        """Example task that might fail."""
        await asyncio.sleep(0.1)
        if random.random() < 0.3:
            raise ValueError("Random error occurred")
        return "Task completed successfully"

    async def main():
        logging.basicConfig(level=logging.INFO)
        try:
            tasks = []
            for i in range(10):
                task = {
                    "type": "example",
                    "id": f"task_{i}",
                    "priority": "high" if i % 2 == 0 else "normal",
                }
                tasks.append(ai_system.execute_task(task, example_task))
            await asyncio.gather(*tasks, return_exceptions=True)
            print("\nSystem Health:")
            import pprint

            pprint.pprint(ai_system.get_system_health())
        finally:
            await ai_system.shutdown()

    asyncio.run(main())
