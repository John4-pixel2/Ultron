"""sommelier_approval.py — list, approve or reject pending swarm proposals.

approve/reject are irreversible (the next swarm run executes approved proposals),
so both go through the HUD confirmation gate (core/confirm.py) — the model can
request a decision but never confirm it on its own.
"""
from __future__ import annotations

import sys
from pathlib import Path

_BASE_DIR = Path(__file__).resolve().parent.parent
_PROJECT_ROOT = _BASE_DIR.parent
# Project root first, then Ultron dir on top: operator_ultron/core must win over
# the project-root `core` package while `swarm.*` stays importable.
for _p in (_PROJECT_ROOT, _BASE_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from core import confirm as confirm_gate  # noqa: E402
from swarm.approvals import decide_approval, load_approvals  # noqa: E402

APPROVALS_PATH = _PROJECT_ROOT / "data" / "swarm_approvals.json"


def _pending_items() -> list[dict]:
    store = load_approvals(APPROVALS_PATH)
    items = store.get("items", {})
    pending = [
        v for v in items.values()
        if isinstance(v, dict) and v.get("status") == "pending"
    ]
    pending.sort(key=lambda v: str(v.get("created_at") or ""))
    return pending


def _title(item: dict) -> str:
    return str(item.get("title") or item.get("description") or "?").strip()


def _format_list(pending: list[dict]) -> str:
    if not pending:
        return "Keine offenen Freigaben."
    lines = [f"Offene Freigaben ({len(pending)}):"]
    for i, item in enumerate(pending, 1):
        extras = []
        effort = item.get("estimated_effort_hours")
        if effort not in (None, ""):
            extras.append(f"Aufwand ~{effort}h")
        roi = item.get("expected_roi")
        if roi not in (None, ""):
            try:
                extras.append(f"ROI {float(roi):.1f}")
            except (TypeError, ValueError):
                extras.append(f"ROI {roi}")
        suffix = f" ({', '.join(extras)})" if extras else ""
        lines.append(f"{i}. {item.get('id')} — {_title(item)}{suffix}")
    lines.append("Zum Entscheiden ID nennen, z.B. 'gib swarm_… frei' oder 'lehne swarm_… ab'.")
    return "\n".join(lines)


def _match(query: str, pending: list[dict]) -> list[dict]:
    q = (query or "").strip().lower()
    if not q:
        return []
    exact = [i for i in pending if str(i.get("id", "")).lower() == q]
    if exact:
        return exact
    return [i for i in pending if q in _title(i).lower() or q in str(i.get("id", "")).lower()]


def sommelier_approval(parameters: dict, player=None, **kwargs) -> str:
    action = str(parameters.get("action") or "list").strip().lower()
    pending = _pending_items()

    if action == "list":
        return _format_list(pending)

    if action not in ("approve", "reject"):
        return "Unbekannte Aktion. Erlaubt: list, approve, reject."

    query = str(parameters.get("proposal") or parameters.get("id") or "").strip()
    matches = _match(query, pending)
    if not matches:
        return (
            f"Keine offene Freigabe passt zu '{query}'. "
            + _format_list(pending)
        )
    if len(matches) > 1:
        titles = "; ".join(f"{m.get('id')} — {_title(m)}" for m in matches)
        return f"Mehrdeutig ({len(matches)} Treffer): {titles}. Bitte die ID nennen."

    item = matches[0]
    decision = "approved" if action == "approve" else "rejected"
    note = str(parameters.get("note") or "").strip()[:200]
    actor = f"ultron (Boss-Auftrag{': ' + note if note else ''})"
    title = _title(item)
    item_id = str(item.get("id"))

    def _run() -> str:
        entry = decide_approval(
            APPROVALS_PATH, item_id, decision, actor=actor, feedback=note or None
        )
        if entry is None:
            return f"Freigabe {item_id} wurde nicht gefunden — nichts geändert."
        if decision == "approved":
            return (
                f"Freigegeben: {title} ({item_id}). "
                "Der nächste Swarm-Lauf (stündlich) führt es aus."
            )
        return f"Abgelehnt: {title} ({item_id})."

    verb = "freigeben" if decision == "approved" else "ablehnen"
    detail = f"{item_id} — {title}" + (f"\nBegründung: {note}" if note else "")
    return confirm_gate.request(
        key=f"sommelier_approval:{decision}:{item_id}",
        title=f"Freigabe {verb}?",
        detail=detail,
        run=_run,
    )


TOOL = {
    "name": "sommelier_approval",
    "description": (
        "Lists pending swarm approvals or approves/rejects one of them. "
        "action='list' is read-only. action='approve'/'reject' requires the proposal ID "
        "(or a unique title keyword) and puts an on-screen confirmation on the HUD; "
        "the decision is only written after the Boss presses CONFIRM. "
        "Approved proposals are executed by the next swarm run."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "One of: list, approve, reject.",
            },
            "proposal": {
                "type": "STRING",
                "description": "Proposal ID (swarm_…) or a unique keyword from its title. Required for approve/reject.",
            },
            "note": {
                "type": "STRING",
                "description": "Optional short reason (e.g. the Boss's sentence) stored as feedback.",
            },
        },
        "required": ["action"],
    },
    "handler": sommelier_approval,
}
