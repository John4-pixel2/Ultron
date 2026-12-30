"""
Mission Control Decorators

Decorators for tracking progress and integrating with the mission control system.
"""

import asyncio
import time
from functools import wraps
from typing import Any, Callable, Dict, Optional

from . import GoalStatus, get_mission_control


class track_progress:
    """Decorator to track progress of a function or coroutine."""

    def __init__(self, goal_id: str, progress_step: float = 0.0):
        """
        Initialize the decorator.

        Args:
            goal_id: ID of the goal to track progress for
            progress_step: How much to increment the progress by when completed (0.0 to 1.0)
        """
        self.goal_id = goal_id
        self.progress_step = progress_step
        self.mc = get_mission_control()

    def __call__(self, func: Callable) -> Callable:
        """Decorate the function."""
        if asyncio.iscoroutinefunction(func):

            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                start_time = time.time()
                result = await func(*args, **kwargs)
                await self._update_progress(time.time() - start_time)
                return result

            return async_wrapper
        else:

            @wraps(func)
            def sync_wrapper(*args, **kwargs):
                start_time = time.time()
                result = func(*args, **kwargs)
                self._update_progress_sync(time.time() - start_time)
                return result

            return sync_wrapper

    async def _update_progress(self, duration: float):
        """Update progress for async functions."""
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self._update_progress_sync, duration)

    def _update_progress_sync(self, duration: float):
        """Update progress for sync functions."""
        try:
            goal = self.mc.goals.get(self.goal_id)
            if not goal:
                return
            current_progress = goal.progress
            new_progress = min(1.0, current_progress + self.progress_step)
            metrics = {
                "last_duration_seconds": duration,
                "execution_count": goal.metrics.get("execution_count", 0) + 1,
                "total_duration": goal.metrics.get("total_duration", 0) + duration,
            }
            self.mc.update_goal_progress(self.goal_id, new_progress, metrics=metrics)
        except Exception as e:
            import logging

            logging.getLogger("mission_control").warning(
                f"Failed to update progress for {self.goal_id}: {str(e)}"
            )


def with_goal(goal_id: str, **goal_kwargs):
    """
    Decorator factory that ensures a goal exists before executing the function.

    Args:
        goal_id: ID of the goal
        **goal_kwargs: Additional arguments to pass to Goal constructor if it doesn't exist
    """

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):
            mc = get_mission_control()
            if goal_id not in mc.goals and goal_kwargs:
                from . import Goal, Priority

                if "priority" in goal_kwargs and isinstance(
                    goal_kwargs["priority"], str
                ):
                    goal_kwargs["priority"] = Priority[goal_kwargs["priority"].upper()]
                goal_data = {
                    "id": goal_id,
                    "title": goal_id.replace("_", " ").title(),
                    "description": f"Auto-generated goal for {goal_id}",
                    "status": "not_started",
                    "priority": "medium",
                    **goal_kwargs,
                }
                goal = Goal(**goal_data)
                mc.add_goal(goal)
            return func(*args, **kwargs)

        return wrapper

    return decorator


def goal_status(goal_id: str, status: str):
    """
    Decorator to set a goal's status before and after function execution.

    Args:
        goal_id: ID of the goal to update
        status: Status to set ('in_progress', 'completed', 'failed')
    """

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):
            mc = get_mission_control()
            if goal_id in mc.goals:
                mc.update_goal_progress(
                    goal_id,
                    progress=0.5 if status == "in_progress" else 1.0,
                    metrics={"status": status},
                )
            try:
                result = func(*args, **kwargs)
                if goal_id in mc.goals and status == "in_progress":
                    mc.update_goal_progress(
                        goal_id, progress=1.0, metrics={"status": "completed"}
                    )
                return result
            except Exception as e:
                if goal_id in mc.goals:
                    mc.update_goal_progress(
                        goal_id,
                        progress=0.0,
                        metrics={"status": "failed", "error": str(e)},
                    )
                raise

        return wrapper

    return decorator
