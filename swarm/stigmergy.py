"""Stigmergie-Marker: gemeinsames Umgebungsgedächtnis des Schwarms.

Agenten rufen sich nicht direkt, sondern hinterlassen/lesen Marker in einer
gemeinsamen Umgebung (``data/swarm_stigmergy.json``). Marker haben eine Stärke,
Verfallszeit (TTL) und einen Kanal (z. B. ``swarm``, ``dashboard``, ``telegram``).

Stufe 1 (aktiv verdrahtet):
- ``feedback.outcomes`` legt nach 24 h / 7 d Checks ``pattern_signal``-Marker
  je Pattern-Typ ab (verbessert = +1, regressiert = -1).
- Der Orchestrator liest aktive Marker vor der Validierung und passt ROI sowie
  Freigabepflicht neuer Vorschläge an (``apply_stigmergy_priors``).

Die Datei enthält keine Secrets (nur Pattern-Typen, Scores, Zeitstempel).
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

STIGMERGY_FILENAME = "swarm_stigmergy.json"
STATE_VERSION = 1
DEFAULT_TTL_HOURS = 168.0  # 7 Tage
MAX_STRENGTH = 2.0
PRIOR_MIN_FACTOR = 0.75
PRIOR_MAX_FACTOR = 1.25
SIGNAL_KIND = "pattern_signal"


def _now() -> datetime:
    return datetime.now().astimezone()


def _parse_ts(value: Any) -> Optional[datetime]:
    if not value:
        return None
    if isinstance(value, datetime):
        dt = value
    else:
        try:
            dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        except Exception:
            return None
    if dt.tzinfo is None:
        dt = dt.astimezone()
    return dt.astimezone()


def stigmergy_path(workspace_path: Path) -> Path:
    return Path(workspace_path) / "data" / STIGMERGY_FILENAME


def _empty_state() -> Dict[str, Any]:
    return {
        "version": STATE_VERSION,
        "updated_at": _now().isoformat(timespec="seconds"),
        "markers": {},
    }


def load_state(workspace_path: Path) -> Dict[str, Any]:
    path = stigmergy_path(workspace_path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        data = None
    if not isinstance(data, dict):
        return _empty_state()
    if not isinstance(data.get("markers"), dict):
        data["markers"] = {}
    data.setdefault("version", STATE_VERSION)
    data.setdefault("updated_at", _now().isoformat(timespec="seconds"))
    return data


def save_state(workspace_path: Path, state: Dict[str, Any], now: Optional[datetime] = None) -> None:
    path = stigmergy_path(workspace_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    state["version"] = STATE_VERSION
    state["updated_at"] = (now or _now()).isoformat(timespec="seconds")
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    os.replace(tmp, path)


def marker_id(kind: str, key: str) -> str:
    return f"{kind}::{key}"


def _is_expired(marker: Dict[str, Any], current: datetime) -> bool:
    expires_at = _parse_ts(marker.get("expires_at"))
    return expires_at is not None and expires_at <= current


def prune_expired(state: Dict[str, Any], now: Optional[datetime] = None) -> int:
    """Remove expired markers from state in-place; returns count removed."""
    current = now.astimezone() if now is not None else _now()
    markers = state.get("markers") or {}
    expired = [key for key, marker in markers.items() if not isinstance(marker, dict) or _is_expired(marker, current)]
    for key in expired:
        markers.pop(key, None)
    return len(expired)


def deposit_marker(
    workspace_path: Path,
    kind: str,
    key: str,
    value: Optional[Dict[str, Any]] = None,
    *,
    strength: float = 1.0,
    source: str = "",
    channel: str = "swarm",
    ttl_hours: float = DEFAULT_TTL_HOURS,
    now: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Deposit or reinforce a marker; returns the stored marker."""
    kind = str(kind or "").strip()
    key = str(key or "").strip()
    if not kind or not key:
        raise ValueError("Marker benötigt kind und key")
    current = now.astimezone() if now is not None else _now()
    try:
        amount = max(0.05, float(strength))
    except (TypeError, ValueError):
        amount = 1.0
    amount = min(MAX_STRENGTH, amount)

    state = load_state(workspace_path)
    prune_expired(state, now=current)
    mid = marker_id(kind, key)
    existing = state["markers"].get(mid)
    if isinstance(existing, dict):
        hits = int(existing.get("hits") or 1) + 1
        new_strength = min(MAX_STRENGTH, float(existing.get("strength") or 0.0) + amount * 0.5)
        created_at = existing.get("created_at") or current.isoformat(timespec="seconds")
    else:
        hits = 1
        new_strength = amount
        created_at = current.isoformat(timespec="seconds")

    timestamp = current.isoformat(timespec="seconds")
    marker = {
        "id": mid,
        "kind": kind,
        "key": key,
        "value": value if isinstance(value, dict) else {},
        "strength": round(new_strength, 4),
        "hits": hits,
        "source": str(source or ""),
        "channel": str(channel or "swarm"),
        "created_at": created_at,
        "updated_at": timestamp,
        "expires_at": (current + timedelta(hours=float(ttl_hours))).isoformat(timespec="seconds"),
    }
    state["markers"][mid] = marker
    save_state(workspace_path, state, now=current)
    return dict(marker)


def active_markers(
    workspace_path: Path,
    *,
    now: Optional[datetime] = None,
    kind: Optional[str] = None,
    channel: Optional[str] = None,
    limit: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """Return non-expired markers sorted by strength (read-only)."""
    current = now.astimezone() if now is not None else _now()
    state = load_state(workspace_path)
    result: List[Dict[str, Any]] = []
    for marker in state.get("markers", {}).values():
        if not isinstance(marker, dict) or _is_expired(marker, current):
            continue
        if kind and marker.get("kind") != kind:
            continue
        if channel and marker.get("channel") != channel:
            continue
        result.append(dict(marker))
    result.sort(
        key=lambda item: (
            -float(item.get("strength") or 0.0),
            str(item.get("updated_at") or ""),
            str(item.get("id") or ""),
        )
    )
    if limit is not None:
        result = result[: max(0, int(limit))]
    return result


def _marker_score(marker: Dict[str, Any]) -> Tuple[float, float]:
    value = marker.get("value") if isinstance(marker, dict) else {}
    try:
        score = float((value or {}).get("score", 0.0))
    except (TypeError, ValueError, AttributeError):
        score = 0.0
    score = max(-1.0, min(1.0, score))
    try:
        strength = max(0.0, min(MAX_STRENGTH, float(marker.get("strength") or 0.0)))
    except (TypeError, ValueError):
        strength = 0.0
    return score, strength


def stigmergy_factor(score: float, strength: float) -> float:
    factor = 1.0 + 0.1 * score * strength
    return round(max(PRIOR_MIN_FACTOR, min(PRIOR_MAX_FACTOR, factor)), 4)


def apply_stigmergy_priors(
    proposals: List[Any],
    markers: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Adjust ROI and approval requirement of proposals via active markers.

    Mirrors ``outcomes.apply_outcome_priors``: negative signals dampen expected
    ROI and force human approval; positive signals raise expected ROI.
    """
    signals: Dict[str, Dict[str, Any]] = {}
    for marker in markers or []:
        if not isinstance(marker, dict) or marker.get("kind") != SIGNAL_KIND:
            continue
        key = str(marker.get("key") or "")
        if not key:
            continue
        current = signals.get(key)
        if current is None or float(marker.get("strength") or 0.0) > float(current.get("strength") or 0.0):
            signals[key] = marker

    applied: List[Dict[str, Any]] = []
    if not signals:
        return applied

    for proposal in proposals:
        analysis = getattr(proposal, "analysis_reference", None)
        pattern = getattr(analysis, "pattern", None) if analysis is not None else None
        ptype = getattr(getattr(pattern, "pattern_type", None), "value", "") if pattern is not None else ""
        marker = signals.get(str(ptype))
        if marker is None:
            continue
        score, strength = _marker_score(marker)
        factor = stigmergy_factor(score, strength)
        if factor == 1.0:
            continue
        proposal.expected_roi = round(float(proposal.expected_roi or 0) * factor, 2)
        if factor < 1.0:
            proposal.human_approval_required = True
            note = (
                f"\n\n🕸️ Stigmergie-Marker {marker.get('id')} (Stärke {strength:.2f}): "
                "negatives Outcome-Signal — ROI gedämpft, Freigabe erforderlich."
            )
            proposal.description = (proposal.description or "") + note
        applied.append(
            {
                "title": proposal.title,
                "pattern_type": ptype,
                "factor": factor,
                "expected_roi": proposal.expected_roi,
                "marker": marker.get("id"),
                "score": score,
                "strength": strength,
            }
        )
    return applied


def record_outcome_signals(
    workspace_path: Path,
    outcome_result: Dict[str, Any],
    *,
    now: Optional[datetime] = None,
    ttl_hours: float = DEFAULT_TTL_HOURS,
) -> List[Dict[str, Any]]:
    """Deposit ``pattern_signal`` markers from checked swarm outcomes."""
    if not isinstance(outcome_result, dict):
        return []
    checked = outcome_result.get("items") or []
    if not checked:
        return []
    state = load_state(workspace_path)
    outcomes_state = _load_outcomes_state(workspace_path)
    deposited: List[Dict[str, Any]] = []
    for item in checked:
        if not isinstance(item, dict):
            continue
        outcome = str(item.get("outcome") or "")
        if outcome == "improved":
            score = 1.0
        elif outcome == "regressed":
            score = -1.0
        else:
            continue
        proposal_id = str(item.get("id") or "")
        entry = (outcomes_state.get("items") or {}).get(proposal_id) or {}
        pattern_type = str(entry.get("pattern_type") or "general")
        marker = deposit_marker(
            workspace_path,
            SIGNAL_KIND,
            pattern_type,
            {
                "score": score,
                "outcome": outcome,
                "proposal_id": proposal_id,
                "proposal_title": item.get("title") or entry.get("title") or "",
                "check": item.get("check") or "",
            },
            strength=abs(score),
            source="outcomes",
            channel="swarm",
            ttl_hours=ttl_hours,
            now=now,
        )
        deposited.append(marker)
    return deposited


def _load_outcomes_state(workspace_path: Path) -> Dict[str, Any]:
    path = Path(workspace_path) / "data" / "swarm_outcomes.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def summarize_state(
    workspace_path: Path,
    *,
    now: Optional[datetime] = None,
    limit: int = 5,
) -> Dict[str, Any]:
    """Compact summary for cycle records, Dashboard and Telegram."""
    current = now.astimezone() if now is not None else _now()
    state = load_state(workspace_path)
    markers = state.get("markers") or {}
    active = active_markers(workspace_path, now=current)
    top = [
        {
            "id": marker.get("id"),
            "kind": marker.get("kind"),
            "key": marker.get("key"),
            "strength": marker.get("strength"),
            "source": marker.get("source"),
            "channel": marker.get("channel"),
            "updated_at": marker.get("updated_at"),
            "value": marker.get("value") or {},
        }
        for marker in active[: max(0, int(limit))]
    ]
    return {
        "active": len(active),
        "total": len(markers),
        "top": top,
        "updated_at": state.get("updated_at"),
    }


def clear_expired(workspace_path: Path, now: Optional[datetime] = None) -> int:
    """Persist removal of expired markers; returns removed count."""
    current = now.astimezone() if now is not None else _now()
    state = load_state(workspace_path)
    removed = prune_expired(state, now=current)
    if removed:
        save_state(workspace_path, state, now=current)
    return removed
