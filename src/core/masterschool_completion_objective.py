"""Masterschool course-completion evidence for project evolution."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class MasterschoolCompletionEvidence:
    """Normalized evidence for the Masterschool completion north star."""

    status: str
    source: Optional[str]
    total_units: int
    completed_units: int
    total_sprints: int
    completed_sprints: int
    completion_rate: float
    active_unit_id: Optional[str]
    active_unit_short_id: Optional[int]
    active_unit_progress: float
    remaining_sprints: int
    issues: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status,
            "source": self.source,
            "total_units": self.total_units,
            "completed_units": self.completed_units,
            "total_sprints": self.total_sprints,
            "completed_sprints": self.completed_sprints,
            "completion_rate": self.completion_rate,
            "active_unit_id": self.active_unit_id,
            "active_unit_short_id": self.active_unit_short_id,
            "active_unit_progress": self.active_unit_progress,
            "remaining_sprints": self.remaining_sprints,
            "issues": self.issues,
        }


class MasterschoolCompletionObjective:
    """Load and normalize Masterschool completion evidence."""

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
            self.project_root / "data" / "enhanced_masterschool_progress.json",
            self.project_root / "enhanced_masterschool_progress.json",
        )
        for candidate in candidates:
            if candidate.exists():
                return candidate
        return candidates[0]

    def load(self) -> MasterschoolCompletionEvidence:
        """Return normalized completion evidence from the persisted progress file."""
        if not self.progress_path.exists():
            return MasterschoolCompletionEvidence(
                status="missing",
                source=None,
                total_units=0,
                completed_units=0,
                total_sprints=0,
                completed_sprints=0,
                completion_rate=0.0,
                active_unit_id=None,
                active_unit_short_id=None,
                active_unit_progress=0.0,
                remaining_sprints=0,
                issues=[f"Progress file not found: {self.progress_path}"],
            )

        try:
            data = json.loads(self.progress_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            return MasterschoolCompletionEvidence(
                status="invalid",
                source=str(self.progress_path),
                total_units=0,
                completed_units=0,
                total_sprints=0,
                completed_sprints=0,
                completion_rate=0.0,
                active_unit_id=None,
                active_unit_short_id=None,
                active_unit_progress=0.0,
                remaining_sprints=0,
                issues=[f"Could not read progress data: {error}"],
            )

        if not isinstance(data, dict):
            return MasterschoolCompletionEvidence(
                status="invalid",
                source=str(self.progress_path),
                total_units=0,
                completed_units=0,
                total_sprints=0,
                completed_sprints=0,
                completion_rate=0.0,
                active_unit_id=None,
                active_unit_short_id=None,
                active_unit_progress=0.0,
                remaining_sprints=0,
                issues=["Progress data must be a JSON object"],
            )

        units = self._extract_units(data)
        if not units:
            return MasterschoolCompletionEvidence(
                status="empty",
                source=str(self.progress_path),
                total_units=0,
                completed_units=0,
                total_sprints=0,
                completed_sprints=0,
                completion_rate=0.0,
                active_unit_id=None,
                active_unit_short_id=None,
                active_unit_progress=0.0,
                remaining_sprints=0,
                issues=["No Masterschool units found in progress data"],
            )

        unit_evidence = []
        total_sprints = 0
        completed_sprints = 0
        for unit in units:
            sprints = unit.get("sprints", [])
            if not isinstance(sprints, list):
                continue
            unit_total = len(sprints)
            unit_completed = sum(
                1 for sprint in sprints if sprint.get("completed") is True
            )
            unit_progress = (
                unit_completed / unit_total if unit_total else 0.0
            )
            unit_is_completed = bool(unit.get("completed")) or (
                unit_total > 0 and unit_completed == unit_total
            )
            unit_evidence.append(
                {
                    "id": str(unit.get("id") or ""),
                    "short_id": unit.get("shortId"),
                    "completed": unit_is_completed,
                    "progress": unit_progress,
                    "remaining": unit_total - unit_completed,
                }
            )
            total_sprints += unit_total
            completed_sprints += unit_completed

        completed_units = sum(1 for unit in unit_evidence if unit["completed"])
        incomplete = [unit for unit in unit_evidence if not unit["completed"]]
        active = (
            max(
                incomplete,
                key=lambda unit: (
                    unit["progress"],
                    unit["short_id"] if isinstance(unit["short_id"], int) else -1,
                ),
            )
            if incomplete
            else None
        )
        total_units = len(unit_evidence)
        return MasterschoolCompletionEvidence(
            status="ready",
            source=str(self.progress_path),
            total_units=total_units,
            completed_units=completed_units,
            total_sprints=total_sprints,
            completed_sprints=completed_sprints,
            completion_rate=completed_units / total_units if total_units else 0.0,
            active_unit_id=active["id"] if active else None,
            active_unit_short_id=active["short_id"] if active else None,
            active_unit_progress=active["progress"] if active else 1.0,
            remaining_sprints=active["remaining"] if active else 0,
            issues=[],
        )

    @staticmethod
    def _extract_units(data: Dict[str, Any]) -> List[Dict[str, Any]]:
        raw = data.get("raw", {})
        if isinstance(raw, dict):
            progress = raw.get("progress", {})
            if isinstance(progress, dict):
                units = progress.get("units", [])
                if isinstance(units, list):
                    return [unit for unit in units if isinstance(unit, dict)]

        progress = data.get("progress", {})
        if isinstance(progress, dict):
            units = progress.get("units", [])
            if isinstance(units, list):
                return [unit for unit in units if isinstance(unit, dict)]
        return []
