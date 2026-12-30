"""
Mission Control Integration for Workflow Engine

This module provides integration between the workflow engine and mission control system.
"""

import asyncio
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Optional

from ..mission_control import Goal, GoalStatus, Priority, get_mission_control
from .engine import TaskResult, TaskStatus, WorkflowEngine, WorkflowTask


class MissionAwareWorkflowEngine(WorkflowEngine):
    """Workflow engine with mission control integration."""

    def __init__(self, *args, mission_goal_id: Optional[str] = None, **kwargs):
        """Initialize with mission control integration."""
        super().__init__(*args, **kwargs)
        self.mission_control = get_mission_control()
        self.mission_goal_id = mission_goal_id
        self.add_completion_callback(self._update_mission_progress)

    async def _update_mission_progress(self, task: WorkflowTask):
        """Update mission progress when tasks complete."""
        if not self.mission_goal_id:
            return
        total_tasks = len(self.tasks)
        completed_tasks = sum(
            (1 for t in self.tasks.values() if t.status == TaskStatus.COMPLETED)
        )
        if total_tasks > 0:
            progress = completed_tasks / total_tasks
            self.mission_control.update_goal_progress(
                self.mission_goal_id,
                progress,
                metrics={
                    "completed_tasks": completed_tasks,
                    "total_tasks": total_tasks,
                    "last_updated": datetime.utcnow().isoformat(),
                },
            )

    @classmethod
    def from_mission_goal(
        cls, goal_id: str, *args, **kwargs
    ) -> "MissionAwareWorkflowEngine":
        """Create a workflow engine tied to a mission goal."""
        mc = get_mission_control()
        goal = mc.goals.get(goal_id)
        if not goal:
            raise ValueError(f"No mission goal found with ID: {goal_id}")
        return cls(*args, mission_goal_id=goal_id, **kwargs)


def track_workflow(goal_id: str):
    """Decorator to track a workflow function with mission control."""

    def decorator(func):

        async def wrapper(*args, **kwargs):
            mc = get_mission_control()
            if goal_id not in mc.goals:
                goal = Goal(
                    id=goal_id,
                    title=goal_id.replace("_", " ").title(),
                    description=f"Automated workflow: {goal_id}",
                    status=GoalStatus.IN_PROGRESS,
                    priority=Priority.MEDIUM,
                )
                mc.add_goal(goal)
            mc.update_goal_progress(
                goal_id, progress=0.1, metrics={"status": "workflow_started"}
            )
            try:
                engine = MissionAwareWorkflowEngine(mission_goal_id=goal_id)
                result = await func(engine, *args, **kwargs)
                mc.update_goal_progress(
                    goal_id,
                    progress=1.0,
                    metrics={"status": "workflow_completed", "result": "success"},
                )
                return result
            except Exception as e:
                mc.update_goal_progress(
                    goal_id,
                    progress=0.0,
                    metrics={"status": "workflow_failed", "error": str(e)},
                )
                raise

        return wrapper

    return decorator


'Example of using the track_workflow decorator with a workflow.\n\nExample:\n    @track_workflow("data_processing_workflow")\n    async def process_data(engine: MissionAwareWorkflowEngine, data: dict):\n        # Define tasks\n        task1 = WorkflowTask(\n            name="validate_data",\n            execute=validate_data,\n            max_retries=3\n        )\n\n        task2 = WorkflowTask(\n            name="process_records",\n            execute=process_records,\n            depends_on=["validate_data"]\n        )\n\n        # Add tasks to workflow\n        engine.add_task(task1)\n        engine.add_task(task2)\n\n        # Execute workflow\n        return await engine.execute()\n'
