"""sommelier_ask.py — ask the Master Sommelier; falls back to the free LLM pool when the API is offline."""
from __future__ import annotations

import json
import sys
from pathlib import Path

_BASE_DIR = Path(__file__).resolve().parent.parent
if str(_BASE_DIR) not in sys.path:
    sys.path.insert(0, str(_BASE_DIR))

from core import backends

_SYSTEM_PROMPT = (
    "Du bist der Master Sommelier — ein strategischer KI-Partner für das Mastersommelier-Projekt. "
    "Antworte präzise, strukturiert und auf Deutsch (oder in der Sprache der Frage). "
    "Gib konkrete, umsetzbare Empfehlungen."
)


def _extract_text(data) -> str:
    if isinstance(data, str):
        return data
    if isinstance(data, dict):
        for key in ("response", "message", "result", "output"):
            val = data.get(key)
            if val:
                return val if isinstance(val, str) else json.dumps(val, ensure_ascii=False, default=str)
    return ""


def sommelier_ask(parameters: dict, player=None, **kwargs) -> str:
    question = str(parameters.get("question") or "").strip()
    if not question:
        return "Keine Frage angegeben."
    ok, data = backends.sommelier_request(
        "swarm_execute_path", {"command": f"/ask Sommelier {question}", "priority": "medium"}
    )
    if ok:
        text = _extract_text(data)
        if text:
            reply = f"{text} (Quelle: Master Sommelier API)"
            return _log(reply, player)

    messages = [
        {"role": "system", "content": _SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    ok_llm, content = backends.free_llm_chat(messages)
    if not ok_llm:
        return (
            f"Master Sommelier API ist offline ({data if not ok else 'keine Antwort'}) "
            f"und der FreeLLM-Fallback schlug fehl: {content}"
        )
    return _log(f"{content} (Quelle: FreeLLM-Pool — Sommelier-API offline, Fallback genutzt)", player)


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
        "Asks the Master Sommelier a question and returns its answer. "
        "Routes through the Master Sommelier API (/ask Sommelier) when it is online, "
        "otherwise falls back to the free model pool. Use for wine, strategy, SEO or project questions."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "question": {
                "type": "STRING",
                "description": "The question for the Master Sommelier.",
            },
        },
        "required": ["question"],
    },
    "handler": sommelier_ask,
}
