"""
Mission Control System

Centralized system for tracking and managing the project's mission, goals, and progress.
"""
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime
from enum import Enum, auto
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml


class GoalStatus(Enum):
    NOT_STARTED = 'not_started'
    IN_PROGRESS = 'in_progress'
    BLOCKED = 'blocked'
    COMPLETED = 'completed'
    FAILED = 'failed'

class Priority(Enum):
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4

@dataclass
class Goal:

    def __init__(self, id: str, title: str, description: str, status=None, priority=None, created_at: datetime=None, updated_at: datetime=None, depends_on: List[str]=None, progress: float=0.0, metrics: Dict[str, Any]=None):
        self.id = id
        self.title = title
        self.description = description
        self.status = GoalStatus(status) if isinstance(status, str) else status or GoalStatus.NOT_STARTED
        self.priority = Priority(priority) if isinstance(priority, (str, int)) else priority or Priority.MEDIUM
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
        self.depends_on = depends_on or []
        self.progress = progress
        self.metrics = metrics or {}
        if self.progress >= 1.0:
            self.status = GoalStatus.COMPLETED
        elif self.progress > 0:
            self.status = GoalStatus.IN_PROGRESS

    def update_progress(self, progress: float, metrics: Optional[Dict]=None):
        """Update goal progress and metrics."""
        self.progress = max(0.0, min(1.0, progress))
        if metrics:
            self.metrics.update(metrics)
        self.updated_at = datetime.utcnow()
        if self.progress >= 1.0:
            self.status = GoalStatus.COMPLETED
        elif self.progress > 0:
            self.status = GoalStatus.IN_PROGRESS

    def to_dict(self):
        """Convert to dictionary for serialization."""
        data = asdict(self)
        data['status'] = self.status.value
        data['priority'] = self.priority.value
        data['created_at'] = self.created_at.isoformat()
        data['updated_at'] = self.updated_at.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: Dict) -> 'Goal':
        """Create from dictionary."""
        data = data.copy()
        data['status'] = GoalStatus(data['status'])
        data['priority'] = Priority(data['priority'])
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        return cls(**data)

class MissionControl:
    """Centralized mission control system."""

    def __init__(self, data_dir: str='.mission_data'):
        """Initialize mission control."""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True, parents=True)
        self.goals: Dict[str, Goal] = {}
        self._load_goals()
        if not self.goals:
            self._initialize_default_goals()

    def _load_goals(self):
        """Load goals from disk."""
        goals_file = self.data_dir / 'goals.json'
        if goals_file.exists():
            try:
                with open(goals_file, 'r') as f:
                    goals_data = json.load(f)
                    self.goals = {goal_id: Goal.from_dict(goal_data) for goal_id, goal_data in goals_data.items()}
            except Exception as e:
                print(f'Error loading goals: {e}')
                self.goals = {}

    def _save_goals(self):
        """Save goals to disk."""
        goals_file = self.data_dir / 'goals.json'
        with open(goals_file, 'w') as f:
            json.dump({goal_id: goal.to_dict() for goal_id, goal in self.goals.items()}, f, indent=2)

    def _initialize_default_goals(self):
        """Initialize with default goals if none exist."""
        default_goals = [Goal(id='core_infrastructure', title='Core Infrastructure', description='Establish robust core infrastructure', status=GoalStatus.IN_PROGRESS, priority=Priority.CRITICAL, progress=0.3), Goal(id='testing_framework', title='Testing Framework', description='Implement comprehensive testing', status=GoalStatus.NOT_STARTED, priority=Priority.HIGH, depends_on=['core_infrastructure']), Goal(id='monitoring', title='Monitoring & Observability', description='Implement monitoring and logging', status=GoalStatus.IN_PROGRESS, priority=Priority.HIGH, progress=0.5)]
        for goal in default_goals:
            self.add_goal(goal)

    def add_goal(self, goal: Goal) -> str:
        """Add a new goal."""
        if goal.id in self.goals:
            raise ValueError(f'Goal with ID {goal.id} already exists')
        for dep_id in goal.depends_on:
            if dep_id not in self.goals:
                raise ValueError(f'Dependency {dep_id} not found')
        self.goals[goal.id] = goal
        self._save_goals()
        return goal.id

    def update_goal_progress(self, goal_id: str, progress: float, metrics: Optional[Dict]=None):
        """Update goal progress."""
        if goal_id not in self.goals:
            raise ValueError(f'Goal {goal_id} not found')
        self.goals[goal_id].update_progress(progress, metrics)
        self._save_goals()

    def get_next_goals(self, limit: int=3) -> List[Goal]:
        """Get the next goals to work on."""
        active_goals = [goal for goal in self.goals.values() if goal.status != GoalStatus.COMPLETED]
        return sorted(active_goals, key=lambda g: (g.priority.value, -g.progress))[:limit]

    def get_goal_status(self, goal_id: str) -> Optional[Dict]:
        """Get status of a specific goal."""
        goal = self.goals.get(goal_id)
        if not goal:
            return None
        blocked_by = [dep_id for dep_id in goal.depends_on if self.goals[dep_id].status != GoalStatus.COMPLETED]
        return {**goal.to_dict(), 'blocked_by': blocked_by, 'is_blocked': len(blocked_by) > 0}

    def generate_report(self) -> str:
        """Generate a status report."""
        report = ['# Mission Control Status Report', '']
        status_counts = {}
        for goal in self.goals.values():
            status_counts[goal.status.value] = status_counts.get(goal.status.value, 0) + 1
        report.append('## Summary')
        report.append(f'- Total Goals: {len(self.goals)}')
        for status, count in status_counts.items():
            report.append(f"- {status.title().replace('_', ' ')}: {count}")
        report.extend(['', '## Next Steps'])
        next_goals = self.get_next_goals(3)
        for i, goal in enumerate(next_goals, 1):
            status = self.get_goal_status(goal.id)
            blocked = ' (Blocked)' if status['is_blocked'] else ''
            report.append(f'{i}. [{goal.status.value.upper()}][{goal.priority.name}] {goal.title} - {goal.progress * 100:.0f}% complete{blocked}')
        report.extend(['', '## Recent Activity'])
        recent_goals = sorted(self.goals.values(), key=lambda g: g.updated_at, reverse=True)[:3]
        for goal in recent_goals:
            report.append(f"- {goal.title} updated at {goal.updated_at.strftime('%Y-%m-%d %H:%M')} ({goal.status.value}, {goal.progress * 100:.0f}%)")
        return '\n'.join(report)
mission_control = MissionControl()

def get_mission_control() -> MissionControl:
    """Get the global mission control instance."""
    return mission_control
