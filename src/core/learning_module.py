"""
Learning and adaptation module for the AI system.
"""

import json
import logging
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class TaskKnowledge:
    """Stores knowledge about a specific task type."""

    task_type: str
    success_count: int = 0
    failure_count: int = 0
    total_duration: float = 0.0
    last_attempt: Optional[datetime] = None
    last_success: Optional[datetime] = None
    last_failure: Optional[datetime] = None
    errors: Dict[str, int] = field(default_factory=dict)
    success_patterns: List[Dict] = field(default_factory=list)
    failure_patterns: List[Dict] = field(default_factory=list)

    @property
    def success_rate(self) -> float:
        """Calculate the success rate for this task type."""
        total = self.success_count + self.failure_count
        return self.success_count / total if total > 0 else 0.0

    @property
    def avg_duration(self) -> float:
        """Calculate the average duration of successful tasks."""
        return (
            self.total_duration / self.success_count if self.success_count > 0 else 0.0
        )


class LearningModule:
    """Manages learning from task executions and system interactions."""

    def __init__(self, persistence_path: Optional[Path] = None):
        """Initialize the learning module.

        Args:
            persistence_path: Optional path to save/load learned knowledge
        """
        self.knowledge: Dict[str, TaskKnowledge] = {}
        self.persistence_path = persistence_path
        if self.persistence_path and self.persistence_path.exists():
            self._load_knowledge()

    def record_success(
        self, task: Dict[str, Any], duration: float, context: Optional[Dict] = None
    ):
        """Record a successful task execution."""
        task_type = task.get("type", "unknown")
        if task_type not in self.knowledge:
            self.knowledge[task_type] = TaskKnowledge(task_type=task_type)
        knowledge = self.knowledge[task_type]
        knowledge.success_count += 1
        knowledge.total_duration += duration
        knowledge.last_attempt = datetime.now(timezone.utc)
        knowledge.last_success = knowledge.last_attempt
        if context:
            pattern = self._extract_pattern(task, context, success=True)
            knowledge.success_patterns.append(pattern)

    def record_failure(
        self, task: Dict[str, Any], error: str, context: Optional[Dict] = None
    ):
        """Record a failed task execution."""
        task_type = task.get("type", "unknown")
        if task_type not in self.knowledge:
            self.knowledge[task_type] = TaskKnowledge(task_type=task_type)
        knowledge = self.knowledge[task_type]
        knowledge.failure_count += 1
        knowledge.last_attempt = datetime.now(timezone.utc)
        knowledge.last_failure = knowledge.last_attempt
        knowledge.errors[error] = knowledge.errors.get(error, 0) + 1
        if context:
            pattern = self._extract_pattern(task, context, success=False)
            knowledge.failure_patterns.append(pattern)

    def _extract_pattern(self, task: Dict, context: Dict, success: bool) -> Dict:
        """Extract relevant patterns from task execution."""
        return {
            "task_type": task.get("type"),
            "task_id": task.get("id"),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "success": success,
            "context": {k: v for k, v in context.items() if not k.startswith("_")},
            "task_metadata": {k: v for k, v in task.items() if k not in ["id", "type"]},
        }

    def get_success_rate(self, task_type: str) -> float:
        """Get the success rate for a task type."""
        knowledge = self.knowledge.get(task_type)
        return knowledge.success_rate if knowledge else 0.0

    def get_common_errors(self, task_type: str, limit: int = 3) -> List[Dict]:
        """Get the most common errors for a task type."""
        knowledge = self.knowledge.get(task_type)
        if not knowledge or not knowledge.errors:
            return []
        sorted_errors = sorted(
            knowledge.errors.items(), key=lambda x: x[1], reverse=True
        )[:limit]
        return [{"error": error, "count": count} for error, count in sorted_errors]

    def save_knowledge(self):
        """Save learned knowledge to disk."""
        if not self.persistence_path:
            return
        try:
            self.persistence_path.parent.mkdir(parents=True, exist_ok=True)
            serializable = {
                task_type: {
                    k: v.isoformat() if isinstance(v, datetime) else v
                    for k, v in asdict(knowledge).items()
                    if not k.startswith("_")
                }
                for task_type, knowledge in self.knowledge.items()
            }
            with self.persistence_path.open("w") as f:
                json.dump(serializable, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save knowledge: {e}", exc_info=True)

    def _load_knowledge(self):
        """Load learned knowledge from disk."""
        if not self.persistence_path or not self.persistence_path.exists():
            return
        try:
            with self.persistence_path.open("r") as f:
                data = json.load(f)
            for task_type, knowledge_data in data.items():
                for date_field in ["last_attempt", "last_success", "last_failure"]:
                    if date_field in knowledge_data and knowledge_data[date_field]:
                        knowledge_data[date_field] = datetime.fromisoformat(
                            knowledge_data[date_field]
                        )
                self.knowledge[task_type] = TaskKnowledge(**knowledge_data)
        except Exception as e:
            logger.error(f"Failed to load knowledge: {e}", exc_info=True)

    def __del__(self):
        """Save knowledge when the object is destroyed."""
        try:
            self.save_knowledge()
        except Exception as e:
            logger.error(f"Error during cleanup: {e}", exc_info=True)


learning_module = LearningModule(persistence_path=Path("data/learning/knowledge.json"))
