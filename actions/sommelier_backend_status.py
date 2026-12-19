"""sommelier_backend_status.py — health check for all configured backend services."""
from __future__ import annotations

import sys
from pathlib import Path

_BASE_DIR = Path(__file__).resolve().parent.parent
if str(_BASE_DIR) not in sys.path:
    sys.path.insert(0, str(_BASE_DIR))

from core import backends


def backend_status(parameters: dict, player=None, **kwargs) -> str:
    results = backends.probe_all()
    if not results:
        return "Keine Backend-Endpunkte in config/backends.json definiert."
    lines = []
    for r in results:
        mark = "ONLINE" if r["ok"] else "OFFLINE"
        lines.append(f"[{mark}] {r['label']} ({r['url']}): {r['detail']}")
    text = "\n".join(lines)
    if player:
        try:
            player.write_log(f"Ultron: {text}")
        except Exception:
            pass
    return text


TOOL = {
    "name": "sommelier_backend_status",
    "description": (
        "Checks which Mastersommelier backend services are reachable right now: "
        "the Master Sommelier API, the FreeLLMAPI free model pool, and local Ollama. "
        "Use when the Boss asks whether the backend, the agent swarm, or the local models are online."
    ),
    "parameters": {"type": "OBJECT", "properties": {}, "required": []},
    "handler": backend_status,
}
