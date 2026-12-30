"""
This module defines the core Mission and MissionStatus classes, which are
central to tracking the state and objectives of any operation performed
by the agent swarm.
"""
import json
from datetime import UTC, datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
MISSION_LOG_DIR = PROJECT_ROOT / 'logs' / 'missions'

class MissionStatus(Enum):
    """Defines the possible states of a mission."""
    PENDING = 'PENDING'
    RUNNING = 'RUNNING'
    RUNNING_ANALYZER = 'RUNNING_ANALYZER'
    REVIEWING_STATUS = 'REVIEWING_STATUS'
    EXECUTING_PLAN = 'EXECUTING_PLAN'
    COMPLETED_ALL_CLEAR = 'COMPLETED_ALL_CLEAR'
    COMPLETED_WITH_WARNINGS = 'COMPLETED_WITH_WARNINGS'
    FAILED_CLIENT_UNAVAILABLE = 'FAILED_CLIENT_UNAVAILABLE'
    FAILED_WITH_EXCEPTION = 'FAILED_WITH_EXCEPTION'
    ANALYZING_CRASH = 'ANALYZING_CRASH'
    FAILED_ANALYSIS_FAILED = 'FAILED_ANALYSIS_FAILED'
    COMPLETED_WITH_FAILURES = 'COMPLETED_WITH_FAILURES'
    COMPLETED_SUCCESSFULLY = 'COMPLETED_SUCCESSFULLY'
    CRASHED = 'CRASHED'

class Mission:
    """Represents a single, trackable mission for the agent swarm."""

    def __init__(self, objective: str):
        """Initializes a new mission."""
        self.id = f'mission_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}'
        self.objective = objective
        self.status = MissionStatus.PENDING
        self.start_time = datetime.now(UTC)
        self.end_time = None
        self.log: list[Dict[str, Any]] = [{'timestamp': self.start_time.isoformat(), 'status': self.status.name, 'message': 'Mission started.'}]
        self.plan = []

    def set_status(self, status: MissionStatus, message: str=''):
        """Updates the mission's status and logs the change."""
        self.status = status
        self.log_entry(message or f'Status changed to {status.name}', status=status.name)
        print(f'[Mission Control] Status updated to: {status.name}')

    def log_entry(self, message: str, details: str='', level: str='INFO', status: str=''):
        """Adds a structured entry to the mission log."""
        log_entry = {'timestamp': datetime.now(UTC).isoformat(), 'level': level, 'status': status or self.status.name, 'message': message, 'details': details}
        self.log.append(log_entry)

    def add_plan_step(self, step_description: str):
        """Adds a step to the mission's execution plan."""
        self.plan.append(step_description)

    def _save_log(self):
        """Saves the mission log to a JSON file."""
        self.end_time = datetime.now(UTC)
        duration = (self.end_time - self.start_time).total_seconds()
        log_data = {'mission_id': self.id, 'objective': self.objective, 'start_time': self.start_time.isoformat(), 'end_time': self.end_time.isoformat(), 'duration_seconds': round(duration, 2), 'final_status': self.status.name, 'plan': self.plan, 'execution_log': self.log}
        MISSION_LOG_DIR.mkdir(parents=True, exist_ok=True)
        log_file = MISSION_LOG_DIR / f'{self.id}.json'
        try:
            with open(log_file, 'w', encoding='utf-8') as f:
                json.dump(log_data, f, indent=2)
            print(f'✅ Mission log saved to: {log_file}')
        except IOError as e:
            print(f'🔴 Failed to save mission log: {e}')

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.set_status(MissionStatus.CRASHED, f'Crashed with exception: {exc_val}')
        self._save_log()
