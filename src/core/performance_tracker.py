"""
Performance tracking and monitoring utilities.
"""

import logging
import time
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class PerformanceTracker:
    """Tracks performance metrics for operations."""

    def __init__(self):
        self.metrics: Dict[str, Dict[str, Any]] = {}

    @contextmanager
    def track(self, operation: str):
        """Context manager to track operation performance.

        Args:
            operation: Name of the operation being tracked

        Example:
            with tracker.track('database_query'):
                # Your code here
                pass
        """
        start_time = time.time()
        try:
            yield
            duration = time.time() - start_time
            self.record_success(operation, duration)
        except Exception as e:
            self.record_failure(operation, str(e))
            raise

    def record_success(self, operation: str, duration: float):
        """Record a successful operation."""
        if operation not in self.metrics:
            self._init_operation_metrics(operation)
        metrics = self.metrics[operation]
        metrics["count"] += 1
        metrics["total_duration"] += duration
        metrics["successes"] += 1
        metrics["last_success"] = datetime.utcnow().isoformat()
        metrics["avg_duration"] = (
            metrics["avg_duration"] * (metrics["successes"] - 1) + duration
        ) / metrics["successes"]

    def record_failure(self, operation: str, error: str):
        """Record a failed operation."""
        if operation not in self.metrics:
            self._init_operation_metrics(operation)
        metrics = self.metrics[operation]
        metrics["count"] += 1
        metrics["failures"] += 1
        metrics["last_failure"] = datetime.utcnow().isoformat()
        metrics["errors"][error] = metrics["errors"].get(error, 0) + 1

    def _init_operation_metrics(self, operation: str):
        """Initialize metrics for a new operation."""
        self.metrics[operation] = {
            "count": 0,
            "total_duration": 0.0,
            "avg_duration": 0.0,
            "successes": 0,
            "failures": 0,
            "errors": {},
            "last_success": None,
            "last_failure": None,
        }

    def get_stats(self, operation: str) -> Dict[str, Any]:
        """Get statistics for an operation."""
        return self.metrics.get(operation, {})

    def get_success_rate(self, operation: str) -> float:
        """Get the success rate for an operation."""
        stats = self.metrics.get(operation, {})
        total = stats.get("count", 0)
        if total == 0:
            return 0.0
        return stats.get("successes", 0) / total

    def get_avg_duration(self, operation: str) -> float:
        """Get the average duration for an operation."""
        return self.metrics.get(operation, {}).get("avg_duration", 0.0)


performance_tracker = PerformanceTracker()
