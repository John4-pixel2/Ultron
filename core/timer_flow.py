"""core/timer_flow.py — deterministic DE/EN timer conversation flow.

Handles timer intents without the LLM: parse the time, keep a short
pending context ("which time?" -> "which message?"), create/list/cancel timers
through TimerManager and confirm strictly from the stored timer state.
"""
from __future__ import annotations

import re
from datetime import datetime

from core import time_parse
from core.timer_manager import TimerError, TimerManager, get_timer_manager


_TIMER_WORD_RE = re.compile(
    r"\b(wecker|timer|alarm|erinnerung|reminder|alarm clock)\b", re.IGNORECASE
)
_TIMER_INTENT_RE = re.compile(
    r"\b(wecker|timer|alarm|erinner\w*|remind\w*|weck mich|wake me|klingel\w*)\b",
    re.IGNORECASE,
)
_SET_VERB_RE = re.compile(
    r"\b(stell\w*|setz\w*|mach\w*|füg\w*|fueg\w*|erstell\w*|programmier\w*|leg\w*|"
    r"set|start|create|schedule|add|give|activate|remind)\b",
    re.IGNORECASE,
)
_STATUS_Q_RE = re.compile(
    r"\b(hast du|habe ich|ist der|ist ein|gibt es|welche[rn]?|wie viele|status|"
    r"läuft|aktiv|eingestellt|gestellt|gesetzt|show|list|any)\b",
    re.IGNORECASE,
)
_CANCEL_RE = re.compile(
    r"\b(abbrechen|cancel|stopp\w*|stop\w*|lösch\w*|loesch\w*|entfern\w*|"
    r"ausmachen|deaktivier\w*|delete|remove|beenden)\b",
    re.IGNORECASE,
)
_PROJECT_TOPIC_RE = re.compile(
    r"\b(projekt|project|sommelier|master[-\s]?sommelier|code|doku|dokumentation|"
    r"api|datei|file|repo|swarm|gateway|dashboard|wie funktioniert|was ist|"
    r"was macht|erklär\w*|erzaehl\w*|erzähl\w*)\b",
    re.IGNORECASE,
)

_EN_HINTS_RE = re.compile(
    r"\b(set a timer|set an alarm|remind me|wake me|timer for|alarm for|"
    r"what time|how long|please|cancel|stop the)\b",
    re.IGNORECASE,
)
_DE_HINTS_RE = re.compile(
    r"[äöüß]|\b(wecker|timer für|für|stelle|bitte|erinnere|mich|uhr|heute|"
    r"morgen|abbrechen|stoppe|kannst)\b",
    re.IGNORECASE,
)

_LEAD_NOISE_RE = re.compile(
    r"^(?:ultron|boss|hey|hallo|hi|ok(?:ay)?|bitte|danke|kannst du|kannst|"
    r"könntest du|koenntest du|würdest du|wuerdest du)\b[\s,]*",
    re.IGNORECASE,
)
_VERB_LEAD_RE = re.compile(
    r"^(?:(?:mich|mir)\s+)?(?:an\s+|um\s+|für\s+|fuer\s+|about\s+|to\s+)?"
    r"(?:stelle?|stellen|setz\w*|mach\w*|füge?|fueg\w*|hinzufügen|erstelle?|"
    r"erstell\w*|programmier\w*|leg\w*|erinnere?(?:\s+mich)?|remind\s+me|"
    r"set(?:\s+up)?|start|create|schedule|give\s+me|add)\b[\s,]*",
    re.IGNORECASE,
)
_PARTICLE_LEAD_RE = re.compile(
    r"^(?:an|um|für|fuer|about|to|at|for|dass|that)\b[\s,]*", re.IGNORECASE
)
_ARTICLE_LEAD_RE = re.compile(r"^(?:a|an|the)\b[\s,]*", re.IGNORECASE)
_TIMER_NOUN_PHRASE_RE = re.compile(
    r"\b(?:(?:den|der|die|das|einen|einem|eine|meinen|meinem)\s+)?"
    r"(?:wecker|timer|alarm|erinnerung|reminder)\b",
    re.IGNORECASE,
)
_TRAIL_CONNECTOR_RE = re.compile(
    r"(?:[\s,]+(?:uhr|um|für|fuer|at|for|am|ab|in))+$", re.IGNORECASE
)
_TRAIL_NOISE_RE = re.compile(
    r"(?:[\s,]+(?:bitte|danke|ok|okay|ultron))+$", re.IGNORECASE
)


def _looks_english(text: str) -> bool:
    return bool(_EN_HINTS_RE.search(text)) and not bool(_DE_HINTS_RE.search(text))


def _extract_message(text: str) -> str:
    """Return the reminder text from an utterance, or '' if nothing is left."""
    rest = time_parse.strip_time_expression(text or "")
    for _ in range(5):
        before = rest
        rest = rest.strip(" ,;:-–—")
        rest = _LEAD_NOISE_RE.sub("", rest)
        rest = _VERB_LEAD_RE.sub("", rest)
        rest = _PARTICLE_LEAD_RE.sub("", rest)
        rest = _ARTICLE_LEAD_RE.sub("", rest)
        rest = _TIMER_NOUN_PHRASE_RE.sub(" ", rest)
        rest = _TRAIL_CONNECTOR_RE.sub("", rest)
        rest = _TRAIL_NOISE_RE.sub("", rest)
        rest = " ".join(rest.split())
        if rest == before:
            break
    msg = rest.strip(" ,.;:!?–—-")
    if msg.lower() in {"", "jetzt", "sofort", "mal", "schnell", "gleich",
                       "uhr", "heute", "morgen", "jetzt gleich"}:
        return ""
    return msg[:160]


class TimerFlow:
    def __init__(self, manager: TimerManager | None = None, now_fn=None):
        self.manager = manager or get_timer_manager()
        self._now_fn = now_fn
        self._pending: dict | None = None

    # ── helpers ──────────────────────────────────────────────────────────────
    def reset(self) -> None:
        self._pending = None

    @property
    def pending(self) -> dict | None:
        return dict(self._pending) if self._pending else None

    def _now(self) -> datetime:
        if callable(self._now_fn):
            now = self._now_fn()
        else:
            now = time_parse.now_local()
        if now.tzinfo is None:
            now = now.astimezone()
        return now

    @staticmethod
    def _fmt_clock(dt: datetime) -> str:
        return dt.strftime("%H:%M") if dt.second == 0 else dt.strftime("%H:%M:%S")

    def _fmt_due(self, due: datetime, now: datetime, en: bool = False) -> str:
        if due.tzinfo is None:
            due = due.replace(tzinfo=now.tzinfo)
        due = due.astimezone(now.tzinfo)
        clock = self._fmt_clock(due)
        days = (due.date() - now.date()).days
        if days == 0:
            prefix = "today" if en else "heute"
        elif days == 1:
            prefix = "tomorrow" if en else "morgen"
        else:
            prefix = f"on {due.strftime('%d.%m.')}" if en else f"am {due.strftime('%d.%m.')}"
        return f"{prefix} {clock}" if en else f"{prefix} {clock} Uhr"

    def _status_reply(self, en: bool = False) -> str:
        items = self.manager.list("scheduled")
        if not items:
            return "No active timer, Boss." if en else "Kein Wecker aktiv, Boss."
        now = self._now()
        parts = []
        for it in items:
            try:
                due = datetime.fromisoformat(it["due_at"])
                when = self._fmt_due(due, now, en)
            except ValueError:
                when = it["due_at"]
            parts.append(f"{it['id']} – {when} – {it['message']}")
        if en:
            return "Active timers: " + "; ".join(parts) + "."
        return "Aktive Wecker: " + "; ".join(parts) + "."

    def _set_reply(self, due: datetime, message: str, en: bool, now: datetime) -> str:
        try:
            rec = self.manager.schedule(due, message)
        except (TimerError, ValueError) as e:
            return f"That did not work, Boss: {e}" if en else f"Das hat nicht geklappt, Boss: {e}"
        due_dt = datetime.fromisoformat(rec["due_at"])
        when = self._fmt_due(due_dt, now, en)
        if en:
            return f"Timer {rec['id']} set for {when} – {rec['message']}."
        return f"Wecker {rec['id']} gestellt: {when} – „{rec['message']}“."

    @staticmethod
    def _past_reply(en: bool) -> str:
        if en:
            return "That time has already passed today, Boss. Give me a later time."
        return "Diese Uhrzeit ist heute schon vorbei, Boss. Nenne bitte eine spätere Zeit."

    @staticmethod
    def _ask_time(en: bool) -> str:
        if en:
            return "For what time should I set the timer, Boss?"
        return "Für welchen Zeitpunkt soll der Wecker klingeln, Boss?"

    @staticmethod
    def _ask_message(hhmm: str, en: bool) -> str:
        if en:
            return f"What should I remind you about at {hhmm}, Boss?"
        return f"Was soll ich um {hhmm} erinnern, Boss?"

    # ── main entry ───────────────────────────────────────────────────────────
    def handle(self, text: str) -> str | None:
        raw = " ".join((text or "").split())
        if not raw:
            return None
        low = raw.lower()
        en = _looks_english(raw)
        now = self._now()
        has_intent = bool(_TIMER_INTENT_RE.search(low))
        pending = self._pending

        # Clearly a project/knowledge question that merely mentions "Timer".
        if pending is None and _PROJECT_TOPIC_RE.search(low):
            return None

        past = False
        due: datetime | None = None
        try:
            due = time_parse.parse_when(raw, now=now)
        except time_parse.PastTimeError:
            past = True

        # 1) Cancel
        if _CANCEL_RE.search(low) and (has_intent or pending is not None):
            self._pending = None
            cancelled = self.manager.cancel()
            if cancelled:
                ids = ", ".join(c["id"] for c in cancelled)
                return f"Timer cancelled: {ids}, Boss." if en else f"Wecker abgebrochen: {ids}, Boss."
            return "No active timer, Boss." if en else "Kein Wecker aktiv, Boss."

        # 2) Explicit timer intent ("Wecker", "Timer", "erinnere mich", ...)
        if has_intent:
            stripped_low = re.sub(r"\b(gestellt|gesetzt|eingestellt)\b", "", low)
            if (not due and not past and _STATUS_Q_RE.search(low)
                    and not _SET_VERB_RE.search(stripped_low)):
                return self._status_reply(en)

            if past:
                self._pending = {"stage": "time", "due_at": None, "message": None}
                return self._past_reply(en)

            if due is not None:
                msg = _extract_message(raw)
                self._pending = None
                if not msg and pending and pending.get("stage") == "message":
                    msg = pending.get("message") or ""
                return self._set_reply(due, msg or ("Alarm" if en else "Wecker"), en, now)

            self._pending = {"stage": "time", "due_at": None, "message": None}
            return self._ask_time(en)

        # 3) Pending clarification (no timer keyword in this utterance)
        if pending is not None:
            stage = pending.get("stage")
            if stage == "time":
                if past:
                    return self._past_reply(en)
                if due is not None:
                    msg = _extract_message(raw)
                    if msg:
                        self._pending = None
                        return self._set_reply(due, msg, en, now)
                    self._pending = {
                        "stage": "message", "due_at": due.isoformat(), "message": None
                    }
                    return self._ask_message(self._fmt_clock(due), en)
                self._pending = None
                return None

            if stage == "message":
                if past:
                    return self._past_reply(en)
                if due is not None:
                    msg = _extract_message(raw)
                    if msg:
                        self._pending = None
                        return self._set_reply(due, msg, en, now)
                    self._pending = {
                        "stage": "message", "due_at": due.isoformat(), "message": None
                    }
                    return self._ask_message(self._fmt_clock(due), en)
                msg = _extract_message(raw)
                if not msg or msg.lower() in {"ja", "ok", "okay", "nein", "doch", "bitte", "ultron"}:
                    try:
                        due_dt = datetime.fromisoformat(pending["due_at"])
                        hhmm = self._fmt_clock(due_dt)
                    except Exception:
                        hhmm = "?"
                    return self._ask_message(hhmm, en)
                try:
                    due_dt = datetime.fromisoformat(pending["due_at"])
                except Exception:
                    self._pending = None
                    return None
                self._pending = None
                return self._set_reply(due_dt, msg, en, now)

        return None
