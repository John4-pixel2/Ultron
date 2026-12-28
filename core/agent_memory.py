"""core/agent_memory.py — run state, observation compaction and repo playbook.

Three light layers for the agent loop (no vector store):
  - AgentRun: structured state per task in logs/agent_runs/<id>.json
  - compact_observation: trim tool output, keep error signatures, full log on disk
  - Playbook: verified repo facts (install/test/run commands) in logs/agent_playbook.json
"""
from __future__ import annotations

import json
import os
import re
import threading
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_RUNS_DIR = BASE_DIR / "logs" / "agent_runs"
DEFAULT_PLAYBOOK_PATH = BASE_DIR / "logs" / "agent_playbook.json"

_SECRET_KEY_RE = re.compile(r"(?i)(api[_-]?key|token|secret|password|passwd|authorization|bearer)")
_SECRET_VALUE_RE = re.compile(
    r"(?i)\b(api[_-]?key|token|secret|password|passwd|authorization|bearer)\b\s*[:=]\s*\S+"
)
_TOKEN_RES = (
    re.compile(r"\bsk-[A-Za-z0-9_\-]{10,}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{10,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{10,}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_\-]{20,}\b"),
)

_ERROR_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"ModuleNotFoundError:[^\n]{0,140}"), "missing_module"),
    (re.compile(r"ImportError:[^\n]{0,140}"), "import_error"),
    (re.compile(r"SyntaxError:[^\n]{0,140}"), "syntax_error"),
    (re.compile(r"\b[A-Za-z_]+Error:[^\n]{0,140}"), "error"),
    (re.compile(r"command not found[^\n]{0,100}", re.IGNORECASE), "command_not_found"),
    (re.compile(r"EADDRINUSE|Address already in use", re.IGNORECASE), "port_in_use"),
    (re.compile(r"Permission denied[^\n]{0,100}", re.IGNORECASE), "permission_denied"),
    (re.compile(r"fatal:[^\n]{0,140}", re.IGNORECASE), "git_fatal"),
    (re.compile(r"Command failed \(exit code \d+\)"), "exit_failure"),
)


def _now_local() -> datetime:
    return datetime.now().astimezone()


def _iso(dt: datetime | None = None) -> str:
    return (dt or _now_local()).isoformat(timespec="seconds")


def redact_secrets(text: str) -> str:
    out = str(text or "")
    out = _SECRET_VALUE_RE.sub(lambda m: f"{m.group(1)}=[REDACTED]", out)
    for rx in _TOKEN_RES:
        out = rx.sub("[REDACTED]", out)
    return out


def extract_error_signals(text: str, limit: int = 4) -> list[str]:
    src = str(text or "")
    found: list[str] = []
    for rx, _label in _ERROR_PATTERNS:
        m = rx.search(src)
        if m:
            sig = " ".join(m.group(0).split())[:160]
            if sig not in found:
                found.append(sig)
        if len(found) >= limit:
            break
    return found


def compact_observation(tool_name: str, result: Any, max_chars: int = 1200) -> str:
    """Condense raw tool output for the next loop step (full log stays on disk)."""
    text = "" if result is None else str(result)
    text = redact_secrets(text).strip()
    if not text:
        return "(keine Ausgabe)"
    if "[CONFIRMATION_PENDING]" in text:
        return text[:600]
    signals = extract_error_signals(text)
    if len(text) <= max_chars and len(text.splitlines()) <= 30:
        return text
    lines = text.splitlines()
    if len(lines) > 26:
        body = "\n".join(lines[:18] + ["…"] + lines[-8:])
    else:
        body = text
    if signals:
        body = "Signale: " + " | ".join(signals) + "\n" + body
    if len(body) > max_chars:
        body = body[: max_chars - 1] + "…"
    return body


def summarize_args(args: Any, limit: int = 200) -> str:
    try:
        from core.tool_audit import sanitize_params

        clean = sanitize_params(args if isinstance(args, dict) else {"value": args})
    except Exception:
        clean = args
    try:
        text = json.dumps(clean, ensure_ascii=False, sort_keys=True, default=str)
    except Exception:
        text = str(clean)
    if len(text) > limit:
        text = text[: limit - 1] + "…"
    return text


def _status_from_observation(observation: str) -> str:
    low = observation.lower()
    if observation.startswith("Command failed") or "traceback (most recent call last)" in low:
        return "failed"
    return "ok"


class AgentRun:
    """Structured state of one multi-step task, persisted per run."""

    def __init__(self, goal: str, runs_dir: str | Path | None = None, now_fn=None):
        self._dir = Path(
            runs_dir
            or os.environ.get("ULTRON_AGENT_RUNS_DIR")
            or DEFAULT_RUNS_DIR
        )
        self._now = now_fn or _now_local
        started = self._now()
        self.id = f"{started.strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
        self.data: dict[str, Any] = {
            "id": self.id,
            "goal": redact_secrets(str(goal or ""))[:600],
            "created_at": _iso(started),
            "updated_at": _iso(started),
            "status": "running",
            "rounds": 0,
            "steps": [],
            "final_reply": "",
        }

    @property
    def path(self) -> Path:
        return self._dir / f"{self.id}.json"

    def set_round(self, round_no: int) -> None:
        self.data["rounds"] = int(round_no)

    def add_step(self, tool: str, args: Any, raw_result: Any, *,
                 compact_result: str | None = None, status: str | None = None) -> dict:
        tool_name = str(tool or "unknown")[:80]
        raw = "" if raw_result is None else str(raw_result)
        compact = compact_result if compact_result is not None else compact_observation(tool_name, raw)
        full_log = None
        if len(raw) > 1200:
            try:
                log_dir = self._dir / f"{self.id}_logs"
                log_dir.mkdir(parents=True, exist_ok=True)
                idx = len(self.data["steps"]) + 1
                log_path = log_dir / f"step_{idx:02d}_{re.sub(r'[^a-z0-9_]+', '_', tool_name.lower())}.log"
                log_path.write_text(redact_secrets(raw), encoding="utf-8")
                full_log = str(log_path)
            except Exception:
                full_log = None
        step = {
            "index": len(self.data["steps"]) + 1,
            "tool": tool_name,
            "args": summarize_args(args),
            "status": status or ("pending_confirm" if "[CONFIRMATION_PENDING]" in raw
                                 else _status_from_observation(compact)),
            "observation": compact[:1200],
            "error_signals": extract_error_signals(raw),
            "full_log": full_log,
            "at": _iso(self._now()),
        }
        self.data["steps"].append(step)
        self._touch()
        return step

    def _touch(self) -> None:
        self.data["updated_at"] = _iso(self._now())

    def finish(self, status: str, reply: str = "") -> None:
        self.data["status"] = str(status or "done")
        self.data["final_reply"] = redact_secrets(str(reply or "")[:1200])
        self._touch()
        self.save()

    def save(self) -> None:
        try:
            self._dir.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".json.tmp")
            tmp.write_text(
                json.dumps(self.data, ensure_ascii=False, indent=2, default=str),
                encoding="utf-8",
            )
            tmp.replace(self.path)
        except Exception as e:
            print(f"[AgentRun] Save failed: {e}")

    def summary(self, max_steps: int = 8, max_chars: int = 1500) -> str:
        lines = [
            f"Goal: {self.data['goal']}",
            f"Rounds: {self.data['rounds']}, steps: {len(self.data['steps'])}, status: {self.data['status']}",
        ]
        for step in self.data["steps"][-max_steps:]:
            obs = " ".join(str(step.get("observation") or "").split())[:220]
            lines.append(f"- [{step['status']}] {step['tool']}({step['args'][:100]}): {obs}")
        text = "\n".join(lines)
        if len(text) > max_chars:
            text = text[: max_chars - 1] + "…"
        return text


def _sanitize_entry(value: Any, depth: int = 0) -> Any:
    if depth > 5:
        return "…"
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if _SECRET_KEY_RE.search(str(k)):
                continue
            out[str(k)] = _sanitize_entry(v, depth + 1)
        return out
    if isinstance(value, (list, tuple)):
        return [_sanitize_entry(v, depth + 1) for v in value[:30]]
    if isinstance(value, str):
        return redact_secrets(value)[:400]
    if isinstance(value, (int, float, bool)) or value is None:
        return value
    return redact_secrets(repr(value))[:400]


class Playbook:
    """Verified repo facts cache (install/test/run commands), never secrets."""

    def __init__(self, path: str | Path | None = None, now_fn=None):
        self._path = Path(
            path
            or os.environ.get("ULTRON_AGENT_PLAYBOOK")
            or DEFAULT_PLAYBOOK_PATH
        )
        self._now = now_fn or _now_local
        self._lock = threading.Lock()

    def _load(self) -> dict:
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("entries"), dict):
                return data
        except FileNotFoundError:
            pass
        except Exception as e:
            print(f"[Playbook] Unreadable ({e}) — starting empty")
        return {"entries": {}}

    def _save(self, data: dict) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self._path.with_suffix(self._path.suffix + ".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self._path)

    @staticmethod
    def key_for(url: str | None = None, path: str | Path | None = None,
                name: str | None = None) -> str:
        raw = str(url or "").strip()
        if raw:
            raw = re.sub(r"\.git$", "", raw.rstrip("/"), flags=re.IGNORECASE)
            if "://" in raw:
                parts = raw.split("/")
                raw = "/".join(parts[-2:]) if len(parts) >= 2 else raw
            else:
                raw = raw.split("/")[-1]
            return raw.lower()
        if name:
            return str(name).strip().lower()
        if path:
            return Path(path).expanduser().name.strip().lower()
        return "unknown"

    def lookup(self, key: str) -> dict | None:
        with self._lock:
            entry = self._load()["entries"].get(str(key or "").lower())
            return dict(entry) if isinstance(entry, dict) else None

    def remember(self, key: str, entry: dict) -> dict | None:
        k = str(key or "").strip().lower()
        if not k or k == "unknown" or not isinstance(entry, dict):
            return None
        clean = _sanitize_entry(entry)
        clean["verified_at"] = _iso(self._now())
        clean.pop("source", None)
        clean["source"] = "repo_bootstrap"
        with self._lock:
            data = self._load()
            entries = data["entries"]
            existing = entries.get(k) if isinstance(entries.get(k), dict) else {}
            merged = {**existing, **clean}
            entries[k] = merged
            if len(entries) > 200:
                ordered = sorted(
                    entries.items(),
                    key=lambda kv: str(kv[1].get("verified_at") or ""),
                )
                entries = dict(ordered[-200:])
                data["entries"] = entries
            self._save(data)
            return dict(merged)


def get_playbook() -> Playbook:
    return Playbook()
