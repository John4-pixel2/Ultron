"""Persistent human-approval queue for Self-Improving Swarm proposals."""

from __future__ import annotations

import fcntl
import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

DEFAULT_APPROVALS_PATH = Path("data") / "swarm_approvals.json"


def _now() -> str:
    return datetime.now().isoformat()


def proposal_key(title: str) -> str:
    """Create a stable approval id from a proposal title."""
    digest = hashlib.sha256(title.encode("utf-8")).hexdigest()[:16]
    return f"swarm_{digest}"


def summarize_proposal(proposal: Any) -> Dict[str, Any]:
    """Convert an ImprovementProposal into a JSON-serializable summary."""
    analysis = getattr(proposal, "analysis_reference", None)
    pattern = getattr(analysis, "pattern", None)
    changes = []
    for change in getattr(proposal, "changes", []) or []:
        changes.append(
            {
                "file_path": getattr(change, "file_path", ""),
                "action": getattr(change, "action", ""),
                "description": getattr(change, "description", ""),
                "code_preview": (getattr(change, "code_snippet", "") or "")[:2000],
            }
        )
    title = getattr(proposal, "title", "Unnamed proposal")
    return {
        "id": proposal_key(title),
        "title": title,
        "description": getattr(proposal, "description", ""),
        "pattern_description": getattr(pattern, "description", ""),
        "pattern_type": (
            pattern.pattern_type.value
            if pattern is not None and hasattr(pattern, "pattern_type")
            else ""
        ),
        "changes": changes,
        "tests": list(getattr(proposal, "tests", []) or []),
        "rollback_plan": getattr(proposal, "rollback_plan", ""),
        "estimated_effort_hours": getattr(proposal, "estimated_effort_hours", 0),
        "expected_roi": getattr(proposal, "expected_roi", 0),
    }


def _empty_store() -> Dict[str, Any]:
    return {"updated_at": _now(), "items": {}}


def load_approvals(path: Path) -> Dict[str, Any]:
    path = Path(path)
    if not path.exists():
        return _empty_store()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return _empty_store()
    if not isinstance(data, dict):
        return _empty_store()
    data.setdefault("updated_at", _now())
    data.setdefault("items", {})
    return data


def save_approvals(path: Path, data: Dict[str, Any]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data["updated_at"] = _now()
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )
    os.replace(tmp, path)


class _StoreLock:
    def __init__(self, path: Path):
        self.lock_path = Path(path).with_name(Path(path).name + ".lock")
        self.handle = None

    def __enter__(self):
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        self.handle = open(self.lock_path, "w", encoding="utf-8")
        fcntl.flock(self.handle.fileno(), fcntl.LOCK_EX)
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.handle is not None:
            fcntl.flock(self.handle.fileno(), fcntl.LOCK_UN)
            self.handle.close()
        return False


def upsert_pending_proposals(
    path: Path,
    proposals: Iterable[Dict[str, Any]],
    run_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Add or refresh proposals, preserving existing human decisions."""
    path = Path(path)
    now = _now()
    with _StoreLock(path):
        store = load_approvals(path)
        items = store["items"]
        for proposal in proposals:
            proposal_id = proposal.get("id") or proposal_key(proposal["title"])
            entry = items.get(proposal_id)
            if entry is None:
                entry = {
                    "id": proposal_id,
                    "status": "pending",
                    "created_at": now,
                    "first_seen_run": run_id,
                    "decided_by": None,
                    "decided_at": None,
                    "feedback": None,
                    "executed_at": None,
                    "execution_result": None,
                }
                items[proposal_id] = entry
            entry.update(proposal)
            entry["id"] = proposal_id
            entry["updated_at"] = now
            entry["last_seen_run"] = run_id
        save_approvals(path, store)
        return store


def decide_approval(
    path: Path,
    proposal_id: str,
    decision: str,
    actor: str = "dashboard-user",
    feedback: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    """Approve or reject a proposal. Returns the updated item."""
    if decision not in {"approved", "rejected", "pending"}:
        raise ValueError(f"Unsupported decision: {decision}")
    path = Path(path)
    now = _now()
    with _StoreLock(path):
        store = load_approvals(path)
        entry = store["items"].get(proposal_id)
        if entry is None:
            return None
        entry["status"] = decision
        entry["decided_by"] = actor
        entry["decided_at"] = now
        entry["updated_at"] = now
        entry["feedback"] = feedback
        save_approvals(path, store)
        return entry


def mark_executed(
    path: Path,
    proposal_id: str,
    success: bool,
    detail: Optional[Dict[str, Any]] = None,
) -> Optional[Dict[str, Any]]:
    path = Path(path)
    now = _now()
    with _StoreLock(path):
        store = load_approvals(path)
        entry = store["items"].get(proposal_id)
        if entry is None:
            return None
        entry["status"] = "executed" if success else "failed"
        entry["executed_at"] = now
        entry["updated_at"] = now
        entry["execution_result"] = detail or {}
        save_approvals(path, store)
        return entry


def get_approved_ids(
    path: Path, exclude_kinds: Optional[set] = None
) -> List[str]:
    store = load_approvals(path)
    excluded = set(exclude_kinds or ())
    return [
        proposal_id
        for proposal_id, entry in store.get("items", {}).items()
        if entry.get("status") == "approved"
        and entry.get("kind") not in excluded
    ]
