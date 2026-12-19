"""Append-only, hash-chained audit trail for centrally dispatched tool calls.

This is tamper-*evident*, not tamper-proof: the log still lives under the same
OS user as the assistant, so a process with full local rights can rewrite the
whole chain. It closes the "nothing was logged at all" gap and gives every
registry call a verifiable receipt id, parent hash and redacted parameters.

Secrets are never written: values under secret-looking keys are replaced, and
inline assignments such as ``token=...`` or ``password: ...`` are masked.
"""

from __future__ import annotations

import hashlib
import json
import re
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PATH = _PROJECT_ROOT / "logs" / "ultron" / "tool_audit.jsonl"

_SECRET_KEY_RE = re.compile(
    r"(?i)(token|secret|password|passwd|api[_-]?key|apikey|authorization|"
    r"cookie|credential|private[_-]?key)"
)
_AUTH_TEXT_RE = re.compile(
    r"(?i)((?:authorization|proxy-authorization)\s*[=:]\s*)(?:(?:bearer|basic|token)\s+)?\S+"
)
_SECRET_TEXT_RE = re.compile(
    r"(?i)((?:token|secret|password|passwd|api[_-]?key|apikey|"
    r"cookie|credential)\s*[=:]\s*)(\S+)"
)
_MAX_TEXT = 300


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, default=str)


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _mask_text(text: str) -> str:
    text = _AUTH_TEXT_RE.sub(r"\1***", str(text))
    text = _SECRET_TEXT_RE.sub(r"\1***", text)
    if len(text) > _MAX_TEXT:
        return text[:_MAX_TEXT] + f"…({len(text)} chars)"
    return text


def sanitize_params(value: Any, depth: int = 0) -> Any:
    """Return a JSON-safe copy with secret-looking values redacted."""
    if depth > 6:
        return "…"
    if isinstance(value, dict):
        out = {}
        for key, val in value.items():
            if _SECRET_KEY_RE.search(str(key)):
                out[str(key)] = "***"
            else:
                out[str(key)] = sanitize_params(val, depth + 1)
        return out
    if isinstance(value, (list, tuple)):
        return [sanitize_params(v, depth + 1) for v in value[:50]]
    if isinstance(value, str):
        return _mask_text(value)
    if isinstance(value, (int, float, bool)) or value is None:
        return value
    return _mask_text(repr(value))


def _entry_hash(prev_hash: str, body: dict) -> str:
    return hashlib.sha256((prev_hash + ":" + _canonical(body)).encode("utf-8")).hexdigest()


def verify_chain(path: Path | str | None = None) -> tuple[bool, str]:
    """Walk the file and check sequence, parent hashes and entry hashes."""
    target = Path(path) if path is not None else DEFAULT_PATH
    if not target.exists():
        return True, "no entries"
    prev = ""
    expected_seq = 1
    count = 0
    try:
        with target.open("r", encoding="utf-8") as fh:
            for lineno, line in enumerate(fh, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except Exception:
                    return False, f"line {lineno}: invalid JSON"
                if not isinstance(rec, dict):
                    return False, f"line {lineno}: entry is not an object"
                if rec.get("seq") != expected_seq:
                    return False, f"line {lineno}: expected seq {expected_seq}, got {rec.get('seq')}"
                if rec.get("prev_hash", "") != prev:
                    return False, f"line {lineno}: prev_hash does not match previous entry"
                given = rec.get("hash", "")
                body = {k: v for k, v in rec.items() if k != "hash"}
                if given != _entry_hash(prev, body):
                    return False, f"line {lineno}: hash mismatch"
                prev = given
                expected_seq += 1
                count += 1
    except Exception as exc:
        return False, f"read failed: {exc}"
    return True, f"{count} entries verified"


class ToolAuditLog:
    """Thread-safe append-only JSONL log with a sha256 hash chain."""

    def __init__(self, path: Path | str | None = None):
        self.path = Path(path) if path is not None else DEFAULT_PATH
        self._lock = threading.Lock()
        self._seq, self._last_hash = self._read_tail()

    def _read_tail(self) -> tuple[int, str]:
        if not self.path.exists():
            return 0, ""
        try:
            last = None
            with self.path.open("r", encoding="utf-8") as fh:
                for line in fh:
                    if line.strip():
                        last = line
            if not last:
                return 0, ""
            rec = json.loads(last)
            return int(rec.get("seq", 0)), str(rec.get("hash", ""))
        except Exception:
            return 0, ""

    def record(
        self,
        tool: str,
        parameters: Any = None,
        *,
        kind: str = "action",
        status: str = "ok",
        duration_ms: float = 0.0,
        result: str = "",
    ) -> dict:
        """Append one receipt. Returns the written entry (including receipt id)."""
        with self._lock:
            seq = self._seq + 1
            prev = self._last_hash
            entry = {
                "seq": seq,
                "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                "receipt": uuid.uuid4().hex[:16],
                "kind": kind,
                "tool": str(tool),
                "status": status,
                "duration_ms": round(float(duration_ms), 3),
                "params": sanitize_params(parameters if parameters is not None else {}),
                "params_sha256": _digest(parameters if parameters is not None else {}),
                "result_sha256": _digest(str(result)) if result else "",
                "result_chars": len(str(result)) if result else 0,
                "prev_hash": prev,
            }
            entry["hash"] = _entry_hash(prev, entry)
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(_canonical(entry) + "\n")
            self._seq = seq
            self._last_hash = entry["hash"]
            return entry

    def verify(self) -> tuple[bool, str]:
        return verify_chain(self.path)
