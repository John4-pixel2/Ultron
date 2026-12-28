"""core/time_parse.py — deterministic DE/EN time expressions for Ultron timers.

No LLM involved: parses relative durations ("in 5 Minuten") and absolute
clock times ("22:15 Uhr heute", "morgen um 7") into local aware datetimes.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta


class PastTimeError(ValueError):
    """Raised when an explicitly requested time (e.g. 'heute 08:00') is past."""


_NUM_WORDS = {
    "ein": 1, "eine": 1, "einen": 1, "einem": 1, "einer": 1, "eins": 1,
    "one": 1, "a": 1, "an": 1,
    "zwei": 2, "two": 2, "drei": 3, "three": 3, "vier": 4, "four": 4,
    "fünf": 5, "fuenf": 5, "five": 5, "sechs": 6, "six": 6, "sieben": 7,
    "seven": 7, "acht": 8, "eight": 8, "neun": 9, "nine": 9, "zehn": 10,
    "ten": 10, "elf": 11, "eleven": 11, "zwölf": 12, "zwoelf": 12, "twelve": 12,
}

_UNIT_SECONDS = {
    "stunden": 3600, "stunde": 3600, "std": 3600, "hours": 3600,
    "hour": 3600, "hrs": 3600, "hr": 3600, "h": 3600,
    "minuten": 60, "minute": 60, "minutes": 60, "mins": 60, "min": 60, "m": 60,
    "sekunden": 1, "sekunde": 1, "sek": 1, "seconds": 1, "second": 1,
    "secs": 1, "sec": 1, "s": 1,
}

_NUM_ALT = "|".join(sorted(map(re.escape, _NUM_WORDS), key=len, reverse=True))
_UNIT_ALT = "|".join(sorted(map(re.escape, _UNIT_SECONDS), key=len, reverse=True))

_REL_PAIR_RE = re.compile(rf"({_NUM_ALT}|\d+)\b\s*({_UNIT_ALT})\b", re.IGNORECASE)
_HALF_HOUR_RE = re.compile(r"\bhalbe[n]?\s+stunde\b|\bhalf\s+an\s+hour\b", re.IGNORECASE)
_REL_IN_RE = re.compile(r"\bin\s+(.+)$", re.IGNORECASE | re.DOTALL)

_COLON_RE = re.compile(r"(?<!\d)([01]?\d|2[0-3])\s*:\s*([0-5]\d)(?!\d)")
_UHR_RE = re.compile(r"(?<!\d)([01]?\d|2[0-3])\s*uhr(?:\s*([0-5]\d))?(?!\d)", re.IGNORECASE)
_BARE_HOUR_RE = re.compile(r"\b(?:um|at)\s+([01]?\d|2[0-3])\b(?!\s*[:\d])", re.IGNORECASE)
_AMPM_RE = re.compile(r"(?<!\d)(\d{1,2})(?::([0-5]\d))?\s*(am|pm)\b", re.IGNORECASE)

_DAY_WORDS = (
    ("übermorgen", 2), ("uebermorgen", 2), ("day after tomorrow", 2),
    ("morgen", 1), ("tomorrow", 1),
    ("heute", 0), ("today", 0),
)
_REL_STRIP_RE = re.compile(
    r"\bin\s+(?:halbe[n]?\s+stunde|half\s+an\s+hour|"
    rf"(?:{_NUM_ALT}|\d+)\b\s*(?:{_UNIT_ALT})\b"
    rf"(?:\s*(?:und|and|,)?\s*(?:{_NUM_ALT}|\d+)\b\s*(?:{_UNIT_ALT})\b)*)",
    re.IGNORECASE,
)
_GENERIC_UNIT_RE = re.compile(rf"(?<!\d)(?:{_NUM_ALT}|\d+)\b\s*(?:{_UNIT_ALT})\b", re.IGNORECASE)
_COLON_STRIP_RE = re.compile(r"(?<!\d)([01]?\d|2[0-3])\s*:\s*([0-5]\d)(?!\d)\s*(?:uhr)?", re.IGNORECASE)
_UHR_STRIP_RE = re.compile(r"(?<!\d)([01]?\d|2[0-3])\s*uhr(?:\s*([0-5]\d))?", re.IGNORECASE)
_BARE_HOUR_STRIP_RE = re.compile(r"\b(?:um|at)\s+([01]?\d|2[0-3])\b(?!\s*[:\d])", re.IGNORECASE)
_AMPM_STRIP_RE = re.compile(r"(?<!\d)\d{1,2}(?::[0-5]\d)?\s*(?:am|pm)\b", re.IGNORECASE)
_DAY_STRIP_RE = re.compile(
    r"\b(?:übermorgen|uebermorgen|day after tomorrow|morgen|tomorrow|heute|today)\b",
    re.IGNORECASE,
)


def now_local() -> datetime:
    return datetime.now().astimezone()


def _local_now(now: datetime | None) -> datetime:
    if now is None:
        return now_local()
    if now.tzinfo is None:
        return now.astimezone()
    return now.astimezone()


def parse_duration_seconds(text: str) -> int | None:
    """Return total seconds for 'in 5 Minuten', 'for 30 seconds', 'halbe Stunde'."""
    src = text or ""
    if _HALF_HOUR_RE.search(src):
        return 1800
    clause_match = _REL_IN_RE.search(src)
    clause = clause_match.group(1) if clause_match else src
    total = 0
    for num, unit in _REL_PAIR_RE.findall(clause):
        val = int(num) if num.isdigit() else _NUM_WORDS.get(num.lower())
        if not val:
            continue
        total += val * _UNIT_SECONDS[unit.lower()]
    return total if total > 0 else None


def parse_clock(text: str) -> tuple[int, int] | None:
    """Return (hour, minute) for '22:15', '22 Uhr 15', '7 Uhr', '10 pm'."""
    src = text or ""
    m = _COLON_RE.search(src)
    if m:
        return int(m.group(1)), int(m.group(2))
    m = _UHR_RE.search(src)
    if m:
        return int(m.group(1)), int(m.group(2) or 0)
    m = _BARE_HOUR_RE.search(src)
    if m:
        return int(m.group(1)), 0
    m = _AMPM_RE.search(src)
    if m:
        hour = int(m.group(1))
        minute = int(m.group(2) or 0)
        if hour < 1 or hour > 12:
            return None
        suffix = m.group(3).lower()
        if suffix == "am":
            hour = 0 if hour == 12 else hour
        else:
            hour = 12 if hour == 12 else hour + 12
        return hour, minute
    return None


def parse_when(text: str, now: datetime | None = None) -> datetime | None:
    """Parse a time expression to a local aware datetime, or None if absent.

    Rules:
      - Relative durations ("in 5 Minuten") are added to `now`.
      - Absolute times without a day word choose today, or tomorrow if the
        clock time already passed today.
      - Explicit "heute"/"today" in the past raises PastTimeError.
    """
    base = _local_now(now)
    src = text or ""

    duration = parse_duration_seconds(src)
    if duration:
        return base + timedelta(seconds=duration)

    clock = parse_clock(src)
    if clock is None:
        return None
    hour, minute = clock

    low = src.lower()
    day_offset = None
    for word, offset in _DAY_WORDS:
        if re.search(rf"\b{re.escape(word)}\b", low):
            day_offset = offset
            break

    if day_offset is None:
        cand = base.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if cand <= base:
            cand = cand + timedelta(days=1)
        return cand

    target_date = base.date() + timedelta(days=day_offset)
    cand = base.replace(
        year=target_date.year, month=target_date.month, day=target_date.day,
        hour=hour, minute=minute, second=0, microsecond=0,
    )
    if day_offset == 0 and cand <= base:
        raise PastTimeError("Die angegebene Uhrzeit liegt heute bereits in der Vergangenheit.")
    return cand


def strip_time_expression(text: str) -> str:
    """Remove time expressions and day words from an utterance."""
    out = text or ""
    out = _REL_STRIP_RE.sub(" ", out)
    out = _AMPM_STRIP_RE.sub(" ", out)
    out = _COLON_STRIP_RE.sub(" ", out)
    out = _UHR_STRIP_RE.sub(" ", out)
    out = _BARE_HOUR_STRIP_RE.sub(" ", out)
    out = _GENERIC_UNIT_RE.sub(" ", out)
    out = _HALF_HOUR_RE.sub(" ", out)
    out = _DAY_STRIP_RE.sub(" ", out)
    return " ".join(out.split())
