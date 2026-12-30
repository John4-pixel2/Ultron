"""FreeLLM-backed advisor for reviewing Swarm approval proposals.

The advisor is read-only: it returns suggestions, risk assessments or previews
but never writes to the project. Only the human can approve/reject.
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests
from dotenv import load_dotenv

from swarm.i18n import DEFAULT_LANGUAGE, normalize_language, t

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def system_prompt(language: str = DEFAULT_LANGUAGE) -> str:
    """Liefert den Advisor-System-Prompt in der gewählten Sprache."""
    return t("advisor.system_prompt", language)


# Rückwärtskompatibler Modul-Alias (deutsch, Default-Sprache).
SYSTEM_PROMPT = system_prompt(DEFAULT_LANGUAGE)


def _load_env() -> None:
    env_path = PROJECT_ROOT / ".env"
    if env_path.exists():
        load_dotenv(env_path, override=False)


def ask_free_llm(
    system_prompt: str,
    user_prompt: str,
    timeout: int = 45,
    model: str = "auto",
    max_tokens: int = 1800,
    agent: str = "advisor",
) -> Dict[str, Any]:
    """Call the local FreeLLM OpenAI-compatible proxy synchronously."""
    _load_env()
    url = os.getenv("FREE_LLM_API_URL", "http://127.0.0.1:3001/v1").rstrip("/")
    key = os.getenv("FREE_LLM_API_KEY")
    if not key:
        return {"success": False, "error": "FREE_LLM_API_KEY ist nicht gesetzt"}
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "max_tokens": max_tokens,
        "temperature": 0.2,
    }
    try:
        response = requests.post(
            f"{url}/chat/completions",
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=timeout,
        )
        if response.status_code != 200:
            return {
                "success": False,
                "error": f"FreeLLM HTTP {response.status_code}: {response.text[:300]}",
            }
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {}) or {}
        try:
            from swarm.v2.usage import UsageLedger

            UsageLedger(PROJECT_ROOT).record_usage(
                usage,
                provider="freellm",
                model=str(data.get("model") or model),
                agent=agent,
                source="advisor.ask_free_llm",
            )
        except Exception:
            pass
        return {
            "success": True,
            "content": content,
            "model": data.get("model"),
            "usage": usage,
        }
    except Exception as error:
        return {"success": False, "error": f"{type(error).__name__}: {error}"}


_SENSITIVE_DIRS = {
    ".git", ".venv", "venv", "env", "node_modules", "__pycache__", "logs",
    "data", "operator_ultron/config", "config", ".ai_memory", ".mission_data",
    "sandbox", ".sandbox", "secrets",
}
_SENSITIVE_NAMES = {
    ".env", "api_keys.json", "gateway_token", "mentors.json", "mentor_invite.txt",
    "freeapi.db", "credentials.json", "id_rsa", "id_ed25519",
}
_SENSITIVE_SUFFIXES = (".pem", ".key", ".p12", ".pfx", ".sqlite", ".sqlite3", ".db", ".bak")

_REDACT_PATTERNS = [
    (re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._\-]{8,}"), r"\1[REDACTED]"),
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{10,}\b"), "[REDACTED_KEY]"),
    (re.compile(r"\b(?:gh[pousr]|github_pat)_[A-Za-z0-9_]{10,}\b"), "[REDACTED_TOKEN]"),
    (re.compile(r"\bAIza[0-9A-Za-z_\-]{20,}\b"), "[REDACTED_KEY]"),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"), "[REDACTED_TOKEN]"),
    (re.compile(r"(?i)\b(api[_-]?key|secret|token|password|passwd|pwd)\s*[:=]\s*[^\s,;\"']+"), r"\1=[REDACTED]"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[EMAIL]"),
    (re.compile(r"\b(?:\+?\d[\d\s\-/]{7,}\d)\b"), "[PHONE]"),
]


def redact_context_text(text: Any) -> str:
    """Redact secrets, tokens and personal identifiers before LLM context."""
    out = str(text or "")
    for pattern, replacement in _REDACT_PATTERNS:
        out = pattern.sub(replacement, out)
    return out


def _is_context_path_allowed(project_root: Path, rel_path: str) -> bool:
    """Allowlist check for files the advisor may read as context."""
    raw = str(rel_path or "").strip()
    if not raw:
        return False
    candidate = Path(raw)
    if candidate.is_absolute():
        return False
    try:
        root = Path(project_root).resolve()
        resolved = (root / candidate).resolve()
        resolved.relative_to(root)
        rel = resolved.relative_to(root).as_posix()
    except Exception:
        return False
    parts = [part.lower() for part in Path(rel).parts]
    if any(part in _SENSITIVE_DIRS for part in parts):
        return False
    name = parts[-1] if parts else ""
    if name in _SENSITIVE_NAMES or name.startswith(".env"):
        return False
    if name.endswith(_SENSITIVE_SUFFIXES):
        return False
    return True


def _extract_table_name(item: Dict[str, Any]) -> Optional[str]:
    text = " ".join(
        str(item.get(key, ""))
        for key in ("title", "pattern_description", "description")
    )
    match = re.search(r"table\s+['\"]([a-zA-Z_][a-zA-Z0-9_]*)['\"]", text)
    return match.group(1) if match else None


def build_advisor_context(
    project_root: Path,
    item: Dict[str, Any],
    max_chars: int = 9000,
) -> str:
    """Build a bounded context string from the proposal and relevant files."""
    project_root = Path(project_root)
    parts: List[str] = []
    parts.append("### Freigabe-Vorschlag")
    parts.append(f"Titel: {redact_context_text(item.get('title', ''))}")
    parts.append(f"Muster: {redact_context_text(item.get('pattern_description', ''))}")
    if item.get("pattern_type"):
        parts.append(f"Pattern-Typ: {item.get('pattern_type')}")
    if item.get("description"):
        parts.append("Beschreibung:\n" + redact_context_text(item.get("description"))[:3000])

    changes = item.get("changes", []) or []
    if changes:
        parts.append("\n### Geplante Änderungen")
        for change in changes:
            parts.append(
                f"- {change.get('action')} {change.get('file_path')}: "
                f"{redact_context_text(change.get('description', ''))}"
            )
            preview = change.get("code_preview")
            if preview:
                parts.append("```\n" + redact_context_text(preview)[:2500] + "\n```")

    if item.get("tests"):
        parts.append("\n### Vorgeschlagene Tests\n" + "\n".join(
            redact_context_text(t) for t in item["tests"]
        ))
    if item.get("rollback_plan"):
        parts.append("\n### Rollback-Plan\n" + redact_context_text(item["rollback_plan"])[:1200])

    # Show what currently exists at the target path(s)
    for change in changes:
        rel_path = change.get("file_path")
        if not rel_path:
            continue
        target = project_root / rel_path
        parts.append(f"\n### Ziel-Datei im Projekt: {rel_path}")
        if not _is_context_path_allowed(project_root, rel_path):
            parts.append("Zugriff gesperrt (sensible/runtime Datei — nicht Teil des Advisor-Kontexts).")
            continue
        if target.exists() and target.is_file():
            try:
                content = target.read_text(encoding="utf-8", errors="replace")
                parts.append("Existiert bereits. Anfang der Datei:\n```\n" + redact_context_text(content)[:2500] + "\n```")
            except Exception as error:
                parts.append(f"Konnte Datei nicht lesen: {error}")
        else:
            parts.append("Existiert aktuell nicht.")

    combined = "\n".join(parts)
    is_rls = "rls" in combined.lower() or "supabase" in combined.lower()
    if is_rls:
        audit_path = project_root / "RLS_AUDIT.md"
        if audit_path.exists() and _is_context_path_allowed(project_root, "RLS_AUDIT.md"):
            audit_text = redact_context_text(
                audit_path.read_text(encoding="utf-8", errors="replace")
            )
            table = _extract_table_name(item)
            header = "\n### Quell-Dokument RLS_AUDIT.md"
            if table:
                header += f" (betroffene Tabelle: {table})"
            parts.append(header + "\n```\n" + audit_text[:5000] + "\n```")
            combined = "\n".join(parts)

    if len(combined) > max_chars:
        combined = combined[:max_chars] + "\n...[gekürzt]"
    return combined


def build_advisor_messages(
    item: Dict[str, Any],
    context: str,
    mode: str = "evaluate",
    question: Optional[str] = None,
    language: str = DEFAULT_LANGUAGE,
) -> tuple[str, str]:
    language = normalize_language(language)
    instructions = {
        "evaluate": t("advisor.instr.evaluate", language),
        "alternative": t("advisor.instr.alternative", language),
        "preview": t("advisor.instr.preview", language),
        "custom": question or t("advisor.instr.custom_default", language),
    }
    instruction = instructions.get(mode, instructions["evaluate"])
    if mode == "custom" and question:
        instruction = f"{question}\n\n{t('advisor.instr.custom_suffix', language)}"
    user_prompt = f"{instruction}\n\n{context}"
    return system_prompt(language), user_prompt


def run_advisor(
    project_root: Path,
    item: Dict[str, Any],
    mode: str = "evaluate",
    question: Optional[str] = None,
    language: str = DEFAULT_LANGUAGE,
) -> Dict[str, Any]:
    """Run one advisor request and optionally append it to a local audit log."""
    context = build_advisor_context(project_root, item)
    system_prompt_text, user_prompt = build_advisor_messages(
        item, context, mode=mode, question=question, language=language
    )
    result = ask_free_llm(system_prompt_text, user_prompt)
    record = {
        "timestamp": datetime.now().isoformat(),
        "proposal_id": item.get("id"),
        "mode": mode,
        "question": question,
        "success": result.get("success", False),
        "content": result.get("content"),
        "error": result.get("error"),
        "model": result.get("model"),
        "usage": result.get("usage"),
    }
    try:
        log_dir = Path(project_root) / "logs" / "swarm"
        log_dir.mkdir(parents=True, exist_ok=True)
        with open(log_dir / "advisor_history.jsonl", "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
    except Exception:
        pass
    return record
