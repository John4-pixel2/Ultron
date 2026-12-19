"""sommelier_swarm.py — dispatch natural-language swarm/agent commands to the Master Sommelier API."""
from __future__ import annotations

import json
import sys
from pathlib import Path

_BASE_DIR = Path(__file__).resolve().parent.parent
if str(_BASE_DIR) not in sys.path:
    sys.path.insert(0, str(_BASE_DIR))

from core import backends


def _format_result(data) -> str:
    if isinstance(data, str):
        return data[:1500]
    if isinstance(data, dict):
        parts = []
        if data.get("success") is False:
            parts.append("Status: Fehler")
        for key in ("message", "response", "result", "output"):
            if data.get(key):
                val = data[key]
                parts.append(val if isinstance(val, str) else json.dumps(val, ensure_ascii=False, default=str))
                break
        if not parts:
            parts.append(json.dumps(data, ensure_ascii=False, default=str))
        if data.get("agent"):
            parts.append(f"(Agent: {data['agent']})")
        return " ".join(str(p) for p in parts)[:1500]
    return str(data)[:1500]


def sommelier_swarm(parameters: dict, player=None, **kwargs) -> str:
    command = str(parameters.get("command") or "").strip()
    if not command:
        return "Kein Befehl angegeben — z.B. '/ask Sommelier ...' oder 'Erstelle einen Swarm für ...'."
    priority = str(parameters.get("priority") or "medium").strip().lower()
    if priority not in ("low", "medium", "high"):
        priority = "medium"
    ok, data = backends.sommelier_request(
        "swarm_execute_path", {"command": command, "priority": priority}
    )
    if not ok:
        return (
            f"Master Sommelier API nicht erreichbar: {data}. "
            "Prüfe mit sommelier_backend_status, ob der Backend-Server läuft."
        )
    text = _format_result(data)
    if player:
        try:
            player.write_log(f"Ultron: {text}")
        except Exception:
            pass
    return text


TOOL = {
    "name": "sommelier_swarm",
    "description": (
        "Sends a natural-language command to the Master Sommelier backend and its agent swarm. "
        "Use for commands like 'Erstelle einen Swarm für Banking App Security', "
        "'/ask Sommelier How can I optimize this?', 'Show swarm status' or '/swarm ...'. "
        "The backend executes /swarm and /ask directives and returns the result."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "command": {
                "type": "STRING",
                "description": "Natural-language command for the Master Sommelier backend (German or English).",
            },
            "priority": {
                "type": "STRING",
                "description": "Optional priority: low, medium (default) or high.",
            },
        },
        "required": ["command"],
    },
    "handler": sommelier_swarm,
}
