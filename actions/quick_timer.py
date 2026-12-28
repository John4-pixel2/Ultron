"""quick_timer.py — persistent timer action for Ultron (set/status/list/cancel).

State lives in core.timer_manager (stable timer ids, persistence, scheduler);
time parsing falls back to core.time_parse when the model passes due_at as
natural language. Auto-discovered by core/action_loader.py.
"""
from __future__ import annotations

import json
from datetime import datetime

from core import time_parse
from core.timer_manager import TimerError, get_timer_manager


def _manager(speak=None, player=None):
    mgr = get_timer_manager()
    log = None
    if player is not None and hasattr(player, "write_log"):
        log = player.write_log
    if speak is not None or log is not None:
        mgr.set_callbacks(speak=speak, log=log)
    return mgr


def _parse_due_at(raw) -> datetime | None:
    text = str(raw or "").strip()
    if not text:
        return None
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return time_parse.parse_when(text)


def quick_timer_handler(parameters: dict, speak=None, player=None, **kwargs) -> str:
    params = parameters or {}
    action = str(params.get("action") or "set").lower().strip()
    mgr = _manager(speak, player)

    if action in ("status", "list", "query", "active"):
        items = mgr.list("scheduled")
        return json.dumps(
            {"status": "ok", "count": len(items), "active": items},
            ensure_ascii=False,
        )

    if action in ("cancel", "stop", "delete", "remove", "abort"):
        cancelled = mgr.cancel(params.get("timer_id") or params.get("id"))
        return json.dumps(
            {"status": "ok", "count": len(cancelled), "cancelled": cancelled},
            ensure_ascii=False,
        )

    message = str(params.get("message") or "").strip() or "Wecker"

    duration = None
    raw_duration = params.get("duration_seconds")
    if raw_duration not in (None, ""):
        try:
            duration = int(float(raw_duration))
        except (TypeError, ValueError):
            duration = None
    if duration is None:
        try:
            seconds = int(params.get("seconds") or 0)
            minutes = int(params.get("minutes") or 0)
        except (TypeError, ValueError):
            seconds = minutes = 0
        if seconds > 0 or minutes > 0:
            duration = seconds + minutes * 60

    try:
        if duration is not None and duration > 0:
            rec = mgr.schedule(None, message, duration_seconds=duration)
        else:
            due_raw = params.get("due_at") or params.get("due_time") or params.get("when")
            if due_raw:
                due = _parse_due_at(due_raw)
                if due is None:
                    raise TimerError(f"Zeitangabe nicht verstanden: {due_raw}")
                rec = mgr.schedule(due, message)
            elif params.get("when_text"):
                due = time_parse.parse_when(str(params["when_text"]))
                if due is None:
                    raise TimerError(f"Zeitangabe nicht verstanden: {params['when_text']}")
                rec = mgr.schedule(due, message)
            else:
                raise TimerError("Keine Zeit angegeben (due_at oder duration_seconds nötig).")
    except (TimerError, time_parse.PastTimeError, ValueError) as e:
        return json.dumps({"status": "error", "error": str(e)}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "error": str(e)}, ensure_ascii=False)

    return json.dumps({"status": "scheduled", **rec}, ensure_ascii=False)


TOOL = {
    "name": "quick_timer",
    "description": (
        "Sets, lists, or cancels alarms/timers/reminders with a stable timer id and persisted state. "
        "Use for any 'Wecker', 'Timer', 'erinnere mich' request. "
        "Actions: set (default), status/list, cancel. Never claim a timer was set or none exists "
        "without calling this tool; report the returned id, status and due_at."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "set (default) | status | list | cancel"
            },
            "due_at": {
                "type": "STRING",
                "description": "Local ISO datetime for absolute alarms, e.g. 2026-12-28T22:15:00"
            },
            "duration_seconds": {
                "type": "INTEGER",
                "description": "Relative delay in seconds (e.g. 300 for 5 minutes)"
            },
            "message": {
                "type": "STRING",
                "description": "Timer label or reminder text (e.g. 'Schlafen gehen')"
            },
            "timer_id": {
                "type": "STRING",
                "description": "Timer id to cancel, e.g. t_1"
            },
            "when_text": {
                "type": "STRING",
                "description": "Optional natural-language time, e.g. '22:15 Uhr heute'"
            }
        },
        "required": []
    },
    "handler": quick_timer_handler
}
