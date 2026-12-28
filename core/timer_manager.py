"""core/timer_manager.py — persistent timer state and single scheduler thread.

Every timer has a stable id (t_1, t_2, ...) and a status
(scheduled / fired / cancelled) persisted to disk so status queries, cancels
and restarts all see the same truth. Firing announces via the registered
speak callback (or the log callback when no speaker is bound).
"""
from __future__ import annotations

import json
import os
import threading
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_STORE = BASE_DIR / "logs" / "timers.json"


class TimerError(ValueError):
    """Invalid timer request (e.g. due time in the past)."""


def _now_local() -> datetime:
    return datetime.now().astimezone()


def _to_local_aware(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.astimezone()
    return dt.astimezone()


class TimerManager:
    def __init__(self, store_path: str | Path | None = None,
                 now_fn: Callable[[], datetime] | None = None,
                 autostart: bool = True):
        self._store_path = Path(
            store_path or os.environ.get("ULTRON_TIMER_STORE") or DEFAULT_STORE
        )
        self._now = now_fn or _now_local
        self._lock = threading.RLock()
        self._timers: dict[str, dict] = {}
        self._seq = 0
        self._speak: Callable[[str], None] | None = None
        self._log: Callable[[str], None] | None = None
        self._wakeup = threading.Event()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._load()
        if autostart and any(r.get("status") == "scheduled" for r in self._timers.values()):
            self._ensure_thread()

    # ── callbacks ────────────────────────────────────────────────────────────
    def set_callbacks(self, speak=None, log=None) -> None:
        if speak is not None:
            self._speak = speak
        if log is not None:
            self._log = log

    # ── persistence ──────────────────────────────────────────────────────────
    def _load(self) -> None:
        try:
            data = json.loads(self._store_path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return
        except Exception as e:
            print(f"[Timer] Store unreadable ({e}) — starting empty")
            return
        records = data.get("timers") if isinstance(data, dict) else None
        if not isinstance(records, list):
            return
        for rec in records:
            if not isinstance(rec, dict) or not rec.get("id") or not rec.get("due_at"):
                continue
            self._timers[str(rec["id"])] = {
                "id": str(rec["id"]),
                "message": str(rec.get("message") or "Wecker"),
                "status": str(rec.get("status") or "scheduled"),
                "created_at": rec.get("created_at"),
                "due_at": str(rec["due_at"]),
                "fired_at": rec.get("fired_at"),
            }
        seq = data.get("seq")
        if isinstance(seq, int):
            self._seq = seq
        for tid in self._timers:
            if tid.startswith("t_"):
                try:
                    self._seq = max(self._seq, int(tid[2:]))
                except ValueError:
                    pass

    def _save(self) -> None:
        payload = {"seq": self._seq, "timers": list(self._timers.values())}
        self._store_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self._store_path.with_suffix(self._store_path.suffix + ".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self._store_path)

    # ── public API ───────────────────────────────────────────────────────────
    @staticmethod
    def _public(rec: dict) -> dict:
        return {
            "id": rec["id"],
            "status": rec["status"],
            "message": rec["message"],
            "due_at": rec["due_at"],
            "created_at": rec.get("created_at"),
            "fired_at": rec.get("fired_at"),
        }

    def schedule(self, due_at: datetime | None, message: str = "Wecker", *,
                 duration_seconds: float | None = None) -> dict:
        now = _to_local_aware(self._now())
        if duration_seconds is not None:
            due = now + timedelta(seconds=float(duration_seconds))
        elif due_at is not None:
            due = _to_local_aware(due_at)
        else:
            raise TimerError("Keine Zeit angegeben.")
        if due <= now:
            raise TimerError("Die angegebene Zeit liegt in der Vergangenheit.")
        msg = " ".join(str(message or "").split())[:160] or "Wecker"
        with self._lock:
            self._seq += 1
            tid = f"t_{self._seq}"
            rec = {
                "id": tid,
                "message": msg,
                "status": "scheduled",
                "created_at": now.isoformat(timespec="seconds"),
                "due_at": due.isoformat(timespec="seconds"),
                "fired_at": None,
            }
            self._timers[tid] = rec
            try:
                self._save()
            except Exception:
                self._timers.pop(tid, None)
                raise
            self._ensure_thread()
            self._wakeup.set()
            return self._public(rec)

    def get(self, timer_id: str) -> dict | None:
        with self._lock:
            rec = self._timers.get(str(timer_id or ""))
            return self._public(rec) if rec else None

    def list(self, status: str | None = "scheduled") -> list[dict]:
        with self._lock:
            recs = [
                self._public(r) for r in self._timers.values()
                if status is None or r.get("status") == status
            ]
        recs.sort(key=lambda r: (r.get("due_at") or "", r.get("id") or ""))
        return recs

    def cancel(self, timer_id: str | None = None) -> list[dict]:
        cancelled = []
        with self._lock:
            for rec in self._timers.values():
                if rec.get("status") != "scheduled":
                    continue
                if timer_id and rec.get("id") != str(timer_id):
                    continue
                rec["status"] = "cancelled"
                cancelled.append(self._public(rec))
            if cancelled:
                try:
                    self._save()
                except Exception as e:
                    print(f"[Timer] Save failed after cancel: {e}")
            self._wakeup.set()
        return cancelled

    # ── scheduler ────────────────────────────────────────────────────────────
    def _ensure_thread(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, name="ultron-timer", daemon=True)
        self._thread.start()

    def _loop(self) -> None:
        while not self._stop.is_set():
            fire: list[dict] = []
            wait = 30.0
            with self._lock:
                now = _to_local_aware(self._now())
                for rec in self._timers.values():
                    if rec.get("status") != "scheduled":
                        continue
                    try:
                        due = datetime.fromisoformat(rec["due_at"])
                    except ValueError:
                        rec["status"] = "cancelled"
                        continue
                    if due.tzinfo is None:
                        due = due.astimezone()
                    if due <= now:
                        rec["status"] = "fired"
                        rec["fired_at"] = now.isoformat(timespec="seconds")
                        fire.append(dict(rec))
                    else:
                        wait = min(wait, max(0.05, (due - now).total_seconds()))
                if fire:
                    try:
                        self._save()
                    except Exception as e:
                        print(f"[Timer] Save failed after fire: {e}")
            for rec in fire:
                self._notify(rec)
            if not fire:
                self._wakeup.wait(wait)
                self._wakeup.clear()

    def _notify(self, rec: dict) -> None:
        text = f"⏰ Wecker: {rec.get('message') or 'Timer abgelaufen'}"
        speak = self._speak
        if callable(speak):
            try:
                speak(text)
                return
            except Exception as e:
                print(f"[Timer] speak callback failed: {e}")
        log = self._log
        if callable(log):
            try:
                log(text)
            except Exception as e:
                print(f"[Timer] log callback failed: {e}")

    def shutdown(self) -> None:
        self._stop.set()
        self._wakeup.set()
        t = self._thread
        if t is not None and t.is_alive():
            t.join(timeout=1.0)
        self._thread = None


_SINGLETON: TimerManager | None = None
_SINGLETON_LOCK = threading.Lock()


def get_timer_manager() -> TimerManager:
    global _SINGLETON
    with _SINGLETON_LOCK:
        if _SINGLETON is None:
            _SINGLETON = TimerManager()
        return _SINGLETON


def reset_timer_manager() -> None:
    """Test helper: stop and forget the singleton."""
    global _SINGLETON
    with _SINGLETON_LOCK:
        if _SINGLETON is not None:
            _SINGLETON.shutdown()
        _SINGLETON = None
