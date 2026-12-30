"""Home-Uebersicht fuer v2: was wartet, was lief, was kostet, was fehlt."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from swarm.v2.connections import check_all_connections, connection_counts
from swarm.v2.skills import discover_skills, skills_summary
from swarm.v2.usage import UsageLedger

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read_json(path: Path) -> Optional[Dict[str, Any]]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def approval_overview(project_root: Optional[Path] = None, limit: int = 20) -> Dict[str, Any]:
    root = Path(project_root or PROJECT_ROOT)
    store = _read_json(root / "data" / "swarm_approvals.json") or {}
    items = store.get("items") or {}
    if isinstance(items, dict):
        entries = list(items.values())
    elif isinstance(items, list):
        entries = items
    else:
        entries = []
    entries = [item for item in entries if isinstance(item, dict)]
    counts: Dict[str, int] = {}
    for item in entries:
        status = str(item.get("status") or "unknown")
        counts[status] = counts.get(status, 0) + 1
    pending = [item for item in entries if str(item.get("status")) == "pending"]
    pending.sort(key=lambda item: str(item.get("created_at") or ""), reverse=True)
    waiting = [
        {
            "id": item.get("id"),
            "title": item.get("title") or "(ohne Titel)",
            "pattern_type": item.get("pattern_type") or "",
            "created_at": item.get("created_at") or "",
            "effort_hours": item.get("estimated_effort_hours"),
        }
        for item in pending[: max(0, int(limit))]
    ]
    return {
        "total": len(entries),
        "pending_count": len(pending),
        "counts": counts,
        "waiting": waiting,
    }


def last_run_overview(project_root: Optional[Path] = None) -> Dict[str, Any]:
    root = Path(project_root or PROJECT_ROOT)
    latest = _read_json(root / "logs" / "swarm" / "latest.json") or {}
    cycle = latest.get("cycle") or {}
    return {
        "status": latest.get("status") or "",
        "started_at": latest.get("started_at") or "",
        "duration_seconds": latest.get("duration_seconds"),
        "opportunities_found": cycle.get("opportunities_found", 0),
        "improvements_made": cycle.get("improvements_made", 0),
        "errors": cycle.get("errors", []) or [],
        "advisory_ok": bool((latest.get("llm_advisory") or {}).get("success")),
    }


def agent_overview(project_root: Optional[Path] = None) -> Dict[str, Any]:
    root = Path(project_root or PROJECT_ROOT)
    registry = _read_json(root / "data" / "agent_registry.json") or {}
    agents: List[Dict[str, Any]] = []
    for key, value in registry.items():
        if not isinstance(value, dict):
            continue
        agents.append(
            {
                "id": value.get("agent_id") or key,
                "name": value.get("name") or key,
                "status": value.get("status") or "unknown",
                "capabilities": value.get("capabilities") or [],
                "file_path": value.get("file_path") or "",
                "usage_count": value.get("usage_count", 0),
            }
        )
    agents.sort(key=lambda item: str(item.get("name", "")).lower())
    return {
        "count": len(agents),
        "active": sum(1 for item in agents if item.get("status") == "active"),
        "agents": agents,
    }


def build_home_overview(
    project_root: Optional[Path] = None,
    *,
    include_probes: bool = True,
    env: Optional[Dict[str, str]] = None,
    probe: Optional[Callable[[str], bool]] = None,
    now: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Aggregiert lokale Zustaende (read-only) fuer die v2-Startseite."""
    root = Path(project_root or PROJECT_ROOT)
    approvals = approval_overview(root)
    last_run = last_run_overview(root)
    agents = agent_overview(root)
    skills = discover_skills(root)
    usage = UsageLedger(root).summary(days=30, now=now)

    if include_probes:
        connections = check_all_connections(env=env, probe=probe)
    else:
        connections = check_all_connections(env=env, probe=lambda _url: False)
        for item in connections:
            if item["probe_url"] and item["status"] == "offline":
                item["detail"] = "nicht geprueft"
    conn_counts = connection_counts(connections)
    needs_setup = [
        {"id": item["id"], "label": item["label"], "status": item["status"], "setup_hint": item["setup_hint"]}
        for item in connections
        if item["status"] in ("not_set_up", "offline", "error")
    ]

    checklist = [
        {"id": "approvals", "done": approvals["pending_count"] == 0,
         "label": "Keine offenen Freigaben" if approvals["pending_count"] == 0
         else f"{approvals['pending_count']} offene Freigabe(n) warten auf Entscheidung"},
        {"id": "last_run", "done": bool(last_run["status"]),
         "label": "Letzter Swarm-Lauf vorhanden" if last_run["status"] else "Noch kein Swarm-Lauf protokolliert"},
        {"id": "budget", "done": usage["budget"]["status"] != "not_set",
         "label": "Monatsbudget gesetzt" if usage["budget"]["status"] != "not_set" else "Kein Monatsbudget gesetzt"},
        {"id": "connections", "done": conn_counts.get("live", 0) > 0,
         "label": f"{conn_counts.get('live', 0)} Verbindung(en) live"},
        {"id": "skills", "done": bool(skills),
         "label": f"{len(skills)} Skill(s) registriert" if skills else "Keine Skills gefunden"},
    ]

    return {
        "generated_at": (now or datetime.now()).isoformat(),
        "approvals": approvals,
        "last_run": last_run,
        "usage": usage,
        "connections": {"counts": conn_counts, "items": connections, "needs_setup": needs_setup},
        "skills": {"summary": skills_summary(skills), "items": skills},
        "agents": agents,
        "checklist": checklist,
    }
