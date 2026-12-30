"""Normalize persisted Masterschool course content into an executable plan."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class MasterschoolCourseContentPlan:
    """A normalized, ordered Masterschool unit plan."""

    status: str
    source: Optional[str]
    unit_short_id: Optional[int]
    unit_title: Optional[str]
    sprints: List[Dict[str, Any]]
    active_sprint: Optional[Dict[str, Any]]
    total_elements: int
    total_tasks: int
    completed_tasks: int
    remaining_tasks: int
    issues: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status,
            "source": self.source,
            "unit_short_id": self.unit_short_id,
            "unit_title": self.unit_title,
            "sprints": self.sprints,
            "active_sprint": self.active_sprint,
            "total_elements": self.total_elements,
            "total_tasks": self.total_tasks,
            "completed_tasks": self.completed_tasks,
            "remaining_tasks": self.remaining_tasks,
            "issues": self.issues,
        }


class MasterschoolCourseContentObjective:
    """Load course content and completed-task evidence from progress data."""

    def __init__(
        self,
        project_root: Path,
        progress_path: Optional[Path] = None,
    ):
        self.project_root = Path(project_root).resolve()
        self.progress_path = (
            Path(progress_path).resolve()
            if progress_path
            else self._find_progress_path()
        )

    def _find_progress_path(self) -> Path:
        candidates = (
            self.project_root / "data" / "masterschool_progress.json",
            self.project_root / "masterschool_progress.json",
        )
        for candidate in candidates:
            if candidate.exists():
                return candidate
        return candidates[0]

    def load(
        self,
        *,
        unit_short_id: Optional[int] = None,
        unit_title: Optional[str] = None,
    ) -> MasterschoolCourseContentPlan:
        """Build an ordered plan for one unit."""
        if not self.progress_path.exists():
            return self._empty_plan(
                "missing",
                issues=[f"Progress file not found: {self.progress_path}"],
            )

        try:
            data = json.loads(self.progress_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            return self._empty_plan(
                "invalid",
                issues=[f"Could not read progress data: {error}"],
            )

        raw = data.get("raw", {}) if isinstance(data, dict) else {}
        program = raw.get("program", {}) if isinstance(raw, dict) else {}
        program_units = program.get("units", []) if isinstance(program, dict) else []
        progress = raw.get("progress", {}) if isinstance(raw, dict) else {}
        progress_units = (
            progress.get("units", []) if isinstance(progress, dict) else []
        )
        completed_task_ids = {
            item.get("id")
            for item in progress.get("completedTasks", [])
            if isinstance(item, dict) and item.get("id")
        }

        unit = self._find_unit(
            program_units,
            unit_short_id=unit_short_id,
            unit_title=unit_title,
        )
        if unit is None:
            return self._empty_plan(
                "empty",
                issues=["No matching Masterschool unit found"],
            )

        progress_unit = self._find_progress_unit(
            progress_units,
            unit_short_id=unit.get("shortId"),
        )
        progress_sprints = (
            progress_unit.get("sprints", [])
            if isinstance(progress_unit, dict)
            else []
        )
        normalized_sprints = []
        active_sprint = None
        total_elements = 0
        total_tasks = 0
        completed_tasks = 0

        for index, sprint in enumerate(unit.get("sprints", [])):
            if not isinstance(sprint, dict):
                continue
            progress_sprint = (
                progress_sprints[index]
                if index < len(progress_sprints)
                and isinstance(progress_sprints[index], dict)
                else {}
            )
            normalized_elements = []
            sprint_total_tasks = 0
            sprint_completed_tasks = 0
            for element in sprint.get("elements", []):
                if not isinstance(element, dict):
                    continue
                tasks = []
                for task in element.get("tasks", []):
                    if not isinstance(task, dict):
                        continue
                    task_id = task.get("id")
                    completed = bool(task_id and task_id in completed_task_ids)
                    tasks.append(
                        {
                            "id": task_id,
                            "title": task.get("title", ""),
                            "provider_url": task.get("providerUrl", ""),
                            "provider_type": task.get("providerType", ""),
                            "duration": task.get("duration", 0),
                            "completed": completed,
                        }
                    )
                    sprint_total_tasks += 1
                    sprint_completed_tasks += int(completed)
                normalized_elements.append(
                    {
                        "id": element.get("id"),
                        "title": element.get("title", ""),
                        "type": element.get("type", ""),
                        "provider_type": element.get("providerType", ""),
                        "provider_url": element.get("url", ""),
                        "estimated_hours": element.get("estimatedHours", 0),
                        "mandatory": element.get("isMandatory", False),
                        "tasks": tasks,
                    }
                )

            sprint_completed = progress_sprint.get("completed") is True
            normalized_sprint = {
                "short_id": sprint.get("shortId"),
                "title": sprint.get("title", ""),
                "completed": sprint_completed,
                "elements": normalized_elements,
                "element_count": len(normalized_elements),
                "task_count": sprint_total_tasks,
                "completed_task_count": sprint_completed_tasks,
                "remaining_task_count": sprint_total_tasks - sprint_completed_tasks,
            }
            normalized_sprints.append(normalized_sprint)
            total_elements += len(normalized_elements)
            total_tasks += sprint_total_tasks
            completed_tasks += sprint_completed_tasks
            if active_sprint is None and not sprint_completed:
                active_sprint = normalized_sprint

        return MasterschoolCourseContentPlan(
            status="ready",
            source=str(self.progress_path),
            unit_short_id=unit.get("shortId"),
            unit_title=unit.get("title"),
            sprints=normalized_sprints,
            active_sprint=active_sprint,
            total_elements=total_elements,
            total_tasks=total_tasks,
            completed_tasks=completed_tasks,
            remaining_tasks=total_tasks - completed_tasks,
            issues=[],
        )

    @staticmethod
    def _find_unit(
        units: List[Any],
        *,
        unit_short_id: Optional[int],
        unit_title: Optional[str],
    ) -> Optional[Dict[str, Any]]:
        for unit in units:
            if not isinstance(unit, dict):
                continue
            if unit_short_id is not None and unit.get("shortId") == unit_short_id:
                return unit
            if unit_title and unit_title.lower() in str(unit.get("title", "")).lower():
                return unit
        return None

    @staticmethod
    def _find_progress_unit(
        units: List[Any],
        *,
        unit_short_id: Optional[int],
    ) -> Optional[Dict[str, Any]]:
        for unit in units:
            if isinstance(unit, dict) and unit.get("shortId") == unit_short_id:
                return unit
        return None

    def _empty_plan(
        self,
        status: str,
        *,
        issues: List[str],
    ) -> MasterschoolCourseContentPlan:
        return MasterschoolCourseContentPlan(
            status=status,
            source=str(self.progress_path),
            unit_short_id=None,
            unit_title=None,
            sprints=[],
            active_sprint=None,
            total_elements=0,
            total_tasks=0,
            completed_tasks=0,
            remaining_tasks=0,
            issues=issues,
        )
