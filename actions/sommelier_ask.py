"""sommelier_ask.py — ask the Master Sommelier's project knowledge brain."""
from __future__ import annotations

import sys
from pathlib import Path

_BASE_DIR = Path(__file__).resolve().parent.parent
if str(_BASE_DIR) not in sys.path:
    sys.path.insert(0, str(_BASE_DIR))

from core import sommelier_bridge


def sommelier_ask(parameters: dict, player=None, **kwargs) -> str:
    question = str(parameters.get("question") or "").strip()
    if not question:
        return "Keine Frage angegeben."
    ok, text, source = sommelier_bridge.ask_sommelier(question)
    if ok:
        return _log(f"{text} (Quelle: {source})", player)
    return f"Master Sommelier nicht erreichbar: {text}"


def _log(text: str, player) -> str:
    if player:
        try:
            player.write_log(f"Ultron: {text}")
        except Exception:
            pass
    return text


TOOL = {
    "name": "sommelier_ask",
    "description": (
        "Mandatory first tool for ANY question about the Master Sommelier project, its files, "
        "architecture, code, tests, decisions or knowledge. Asks the Master Sommelier and answers "
        "from the curated project knowledge map (docs/PROJECT_KNOWLEDGE.md), the read-only live "
        "environment snapshot and FreeLLM; falls back to the Master Sommelier API and free model pool. "
        "Never claim you lack project context before calling this."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "question": {
                "type": "STRING",
                "description": "The question for the Master Sommelier (German or English).",
            },
        },
        "required": ["question"],
    },
    "handler": sommelier_ask,
}
