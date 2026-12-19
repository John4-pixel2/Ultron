"""Bridge from Ultron to the Master Sommelier knowledge brain.

Prefers the curated Master Sommelier project chat (docs/PROJECT_KNOWLEDGE.md +
read-only live snapshot + FreeLLM/local fallback), then the Master Sommelier
API, then the free model pool.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from core import backends

BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parent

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


def ask_curated(question: str, *, timeout: int = 20, project_root: Path | None = None) -> tuple[bool, str]:
    """Ask the curated project chat (the Master Sommelier's project knowledge)."""
    root = Path(project_root or PROJECT_ROOT)
    try:
        if str(root) not in sys.path:
            sys.path.insert(0, str(root))
        from swarm.sommelier_chat import run_sommelier_chat

        result = run_sommelier_chat(root, question, timeout=timeout)
        if isinstance(result, dict) and result.get("success"):
            answer = str(result.get("answer") or "").strip()
            if answer:
                return True, answer
            return False, "leere Antwort vom Projekt-Chat"
        error = result.get("error") if isinstance(result, dict) else None
        return False, str(error or "Projekt-Chat nicht verfügbar")
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"


def ask_api(question: str, *, timeout: int = 25) -> tuple[bool, str]:
    """Ask the Master Sommelier API via the /ask Sommelier command."""
    try:
        ok, data = backends.sommelier_request(
            "swarm_execute_path",
            {"command": f"/ask Sommelier {question}", "priority": "medium"},
            timeout=timeout,
        )
        if ok:
            text = _extract_text(data).strip()
            if text:
                return True, text
            return False, "keine Antwort von der Sommelier-API"
        return False, str(data)
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"


def ask_free_llm(question: str, *, timeout: int = 45) -> tuple[bool, str]:
    messages = [
        {"role": "system", "content": _SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    try:
        ok, content = backends.free_llm_chat(messages, timeout=timeout)
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"
    if ok and str(content or "").strip():
        return True, str(content).strip()
    return False, str(content or "leere Antwort")


def ask_sommelier(
    question: str,
    *,
    timeout: int = 20,
    project_root: Path | None = None,
) -> tuple[bool, str, str]:
    """Returns (ok, answer, source) using the best available Sommelier path."""
    ok, text = ask_curated(question, timeout=timeout, project_root=project_root)
    if ok:
        return True, text, "Master Sommelier Projektwissen"

    curated_error = text
    ok, text = ask_api(question, timeout=timeout)
    if ok:
        return True, text, "Master Sommelier API"

    api_error = text
    ok, text = ask_free_llm(question, timeout=max(timeout, 45))
    if ok:
        return True, text, "FreeLLM-Pool (Sommelier-Fallback)"
    return False, f"Projekt-Chat: {curated_error}; API: {api_error}; FreeLLM: {text}", "keiner"
