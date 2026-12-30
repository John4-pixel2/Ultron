"""Read-only data helpers for the Masterschool tab in the Swarm dashboard.

All functions only read local JSON files and never write, upload or expose
session contents. They are Streamlit-free so they can be unit-tested.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
PROGRESS_PATH = PROJECT_ROOT / "data" / "masterschool_progress.json"
LESSONS_PATH = PROJECT_ROOT / "data" / "masterschool_lessons.json"
STATE_PATH = PROJECT_ROOT / "data" / "masterschool_storage_state.json"
INSIGHTS_DIR = PROJECT_ROOT / "insights" / "masterschool"
STATE_MAX_AGE_DAYS = 7


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _parse_iso(value: Any) -> Optional[datetime]:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value))
    except Exception:
        return None
    if dt.tzinfo is None:
        dt = dt.astimezone()
    return dt


def _age_hours(value: Any, now: Optional[datetime] = None) -> Optional[float]:
    dt = _parse_iso(value)
    if dt is None:
        return None
    ref = now or datetime.now().astimezone()
    if ref.tzinfo is None:
        ref = ref.astimezone()
    seconds = max(0, (ref - dt).total_seconds())
    return round(seconds / 3600, 1)


def load_progress(path: Path = PROGRESS_PATH) -> Optional[Dict[str, Any]]:
    data = _read_json(path)
    if not isinstance(data, dict):
        return None
    summary = data.get("summary")
    return summary if isinstance(summary, dict) else data


def session_status(
    state_path: Path = STATE_PATH,
    *,
    max_age_days: int = STATE_MAX_AGE_DAYS,
    now: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Return file-age metadata only; never reads or exposes session content."""
    if not state_path.exists():
        return {
            "exists": False,
            "fresh": False,
            "age_hours": None,
            "modified_at": None,
            "max_age_days": max_age_days,
        }
    mtime = datetime.fromtimestamp(state_path.stat().st_mtime).astimezone()
    ref = now or datetime.now().astimezone()
    if ref.tzinfo is None:
        ref = ref.astimezone()
    age = max(timedelta(0), ref - mtime)
    return {
        "exists": True,
        "fresh": age < timedelta(days=max_age_days),
        "age_hours": round(age.total_seconds() / 3600, 1),
        "modified_at": mtime.isoformat(timespec="seconds"),
        "max_age_days": max_age_days,
    }


def _sprint_status(done: int, total: int, completed: bool, locked: bool) -> str:
    if completed or (total > 0 and done >= total):
        return "done"
    if locked:
        return "locked"
    if done > 0:
        return "active"
    return "open"


def goal_overview(summary: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Build goal/roadmap data from the progress summary."""
    if not isinstance(summary, dict):
        return None
    overall = summary.get("overall") or {}
    units_out: List[Dict[str, Any]] = []
    next_step = None
    for unit in summary.get("units") or []:
        sprints_out: List[Dict[str, Any]] = []
        unit_done = unit_total = 0
        all_locked = True
        for sprint in unit.get("sprints") or []:
            total = int(sprint.get("lessons_total") or 0)
            done = int(sprint.get("lessons_done") or 0)
            completed = bool(sprint.get("completed"))
            locked = bool(sprint.get("locked"))
            status = _sprint_status(done, total, completed, locked)
            if not locked and status != "done":
                all_locked = False
            unit_done += done
            unit_total += total
            remaining = max(0, total - done)
            row = {
                "title": sprint.get("title") or str(sprint.get("id") or "?"),
                "status": status,
                "lessons_done": done,
                "lessons_total": total,
                "remaining": remaining,
                "percent": round(100 * done / total, 1) if total else 0.0,
                "locked": locked,
            }
            sprints_out.append(row)
            if next_step is None and status in {"active", "open"}:
                next_step = {
                    "unit_title": unit.get("title") or f"Unit {unit.get('shortId')}",
                    "unit_short": unit.get("shortId"),
                    "sprint_title": row["title"],
                    "lessons_done": done,
                    "lessons_total": total,
                    "remaining": remaining,
                    "percent": row["percent"],
                }
        if unit_total and unit_done >= unit_total:
            unit_status = "done"
        elif all_locked and sprints_out:
            unit_status = "locked"
        elif unit_done > 0:
            unit_status = "active"
        else:
            unit_status = "open"
        units_out.append({
            "title": unit.get("title") or f"Unit {unit.get('shortId')}",
            "shortId": unit.get("shortId"),
            "status": unit_status,
            "lessons_done": unit_done,
            "lessons_total": unit_total,
            "remaining": max(0, unit_total - unit_done),
            "percent": round(100 * unit_done / unit_total, 1) if unit_total else 0.0,
            "sprints": sprints_out,
        })
    return {
        "program": summary.get("program") or "?",
        "fetched_at": summary.get("fetched_at"),
        "lessons_done": int(overall.get("lessons_done") or 0),
        "lessons_total": int(overall.get("lessons_total") or 0),
        "percent": float(overall.get("percent") or 0),
        "units": units_out,
        "next_step": next_step,
    }


def _lesson_rows(path: Path = LESSONS_PATH) -> List[Dict[str, Any]]:
    data = _read_json(path)
    if not isinstance(data, list):
        return []
    rows: List[Dict[str, Any]] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        lesson = item.get("lesson") or {}
        verification = item.get("verification") or {}
        rows.append({
            "timestamp": item.get("timestamp") or "",
            "unit": lesson.get("unit"),
            "progress": lesson.get("progress"),
            "verified": bool(verification.get("verified")),
            "completed": bool(verification.get("isCompleted")),
        })
    rows.sort(key=lambda row: str(row.get("timestamp") or ""), reverse=True)
    return rows


def lesson_activity(path: Path = LESSONS_PATH, limit: int = 10) -> List[Dict[str, Any]]:
    return _lesson_rows(path)[: max(0, limit)]


def insights_summary(directory: Path = INSIGHTS_DIR) -> Dict[str, Any]:
    if not directory.exists():
        return {"count": 0, "latest": None}
    files = sorted(directory.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    latest = files[0] if files else None
    return {
        "count": len(files),
        "latest": latest.name if latest else None,
        "latest_modified_at": (
            datetime.fromtimestamp(latest.stat().st_mtime).astimezone().isoformat(timespec="seconds")
            if latest else None
        ),
    }


def build_overview(
    *,
    progress_path: Path = PROGRESS_PATH,
    state_path: Path = STATE_PATH,
    lessons_path: Path = LESSONS_PATH,
    insights_dir: Path = INSIGHTS_DIR,
    now: Optional[datetime] = None,
) -> Dict[str, Any]:
    summary = load_progress(progress_path)
    goals = goal_overview(summary)
    return {
        "summary": summary,
        "goals": goals,
        "progress_age_hours": _age_hours((summary or {}).get("fetched_at"), now),
        "session": session_status(state_path, now=now),
        "activity": lesson_activity(lessons_path),
        "activity_total": len(_lesson_rows(lessons_path)),
        "insights": insights_summary(insights_dir),
    }
