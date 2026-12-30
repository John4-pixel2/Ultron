"""Outcome tracking for executed swarm proposals (24h/7d follow-up checks)."""

from __future__ import annotations

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

CHECK_HOURS = {"24h": 24.0, "7d": 168.0}
DEFAULT_WINDOW_HOURS = 24
OUTCOMES_FILENAME = "swarm_outcomes.json"


def _outcomes_path(workspace_path: Path) -> Path:
    return Path(workspace_path) / "data" / OUTCOMES_FILENAME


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


def _load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def load_outcomes(workspace_path: Path) -> Dict[str, Any]:
    data = _load_json(_outcomes_path(workspace_path))
    if not isinstance(data, dict):
        data = {}
    data.setdefault("updated_at", _now().isoformat(timespec="seconds"))
    data.setdefault("items", {})
    return data


def save_outcomes(workspace_path: Path, state: Dict[str, Any]) -> None:
    path = _outcomes_path(workspace_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    state["updated_at"] = _now().isoformat(timespec="seconds")
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    os.replace(tmp, path)


def snapshot_metrics(
    workspace_path: Path,
    now: Optional[datetime] = None,
    window_hours: int = DEFAULT_WINDOW_HOURS,
) -> Dict[str, Any]:
    """Snapshot available project metrics for the last window (default 24h)."""
    workspace = Path(workspace_path)
    current = now.astimezone() if now is not None else _now()
    cutoff = current - timedelta(hours=window_hours)

    eval_score_pct: Optional[float] = None
    eval_timestamp: Optional[str] = None
    prompt_eval = _load_json(workspace / "logs" / "evals" / "qna_prompt_latest.json")
    if isinstance(prompt_eval, dict) and prompt_eval.get("score_pct") is not None:
        try:
            eval_score_pct = float(prompt_eval["score_pct"])
            eval_timestamp = prompt_eval.get("timestamp")
        except (TypeError, ValueError):
            eval_score_pct = None

    live_score_pct: Optional[float] = None
    live_eval = _load_json(workspace / "logs" / "evals" / "qna_live_latest.json")
    if isinstance(live_eval, dict) and live_eval.get("score_pct") is not None:
        try:
            live_score_pct = float(live_eval["score_pct"])
        except (TypeError, ValueError):
            live_score_pct = None

    latencies: List[float] = []
    gateway_log = workspace / "logs" / "ultron" / "gateway_chat.jsonl"
    try:
        lines = gateway_log.read_text(encoding="utf-8").splitlines()[-5000:]
    except OSError:
        lines = []
    for line in lines:
        try:
            rec = json.loads(line)
        except Exception:
            continue
        ts = _parse_ts(rec.get("timestamp"))
        if ts is None or ts < cutoff or ts > current:
            continue
        elapsed = rec.get("elapsed_ms")
        if isinstance(elapsed, (int, float)) and elapsed >= 0:
            latencies.append(float(elapsed))
    avg_latency_ms = round(sum(latencies) / len(latencies), 1) if latencies else None

    cycles = 0
    errors = 0
    for cycle_file in sorted((workspace / "logs" / "swarm").glob("cycle_*.json")):
        try:
            rec = json.loads(cycle_file.read_text(encoding="utf-8"))
        except Exception:
            continue
        ts = _parse_ts(rec.get("started_at"))
        if ts is None or ts < cutoff or ts > current:
            continue
        cycles += 1
        if rec.get("status") not in {"completed", "no_opportunities", "no_actionable"}:
            errors += 1
    swarm_error_rate = round(errors / cycles, 4) if cycles else None

    return {
        "captured_at": current.isoformat(timespec="seconds"),
        "window_hours": window_hours,
        "eval_score_pct": eval_score_pct,
        "eval_timestamp": eval_timestamp,
        "live_eval_score_pct": live_score_pct,
        "avg_latency_ms": avg_latency_ms,
        "gateway_samples": len(latencies),
        "swarm_error_rate": swarm_error_rate,
        "swarm_cycles": cycles,
    }


def _compare_metrics(baseline: Dict[str, Any], current: Dict[str, Any]) -> Dict[str, Any]:
    deltas: Dict[str, Any] = {}
    improved = 0
    regressed = 0
    notes: List[str] = []

    base_eval, cur_eval = baseline.get("eval_score_pct"), current.get("eval_score_pct")
    if isinstance(base_eval, (int, float)) and isinstance(cur_eval, (int, float)):
        delta = round(cur_eval - base_eval, 2)
        deltas["eval_score_pp"] = delta
        if delta >= 0.5:
            improved += 1
            notes.append(f"Eval-Score +{delta} pp")
        elif delta <= -0.5:
            regressed += 1
            notes.append(f"Eval-Score {delta} pp")

    base_lat, cur_lat = baseline.get("avg_latency_ms"), current.get("avg_latency_ms")
    if isinstance(base_lat, (int, float)) and isinstance(cur_lat, (int, float)) and base_lat > 0:
        delta_pct = round((cur_lat - base_lat) / base_lat * 100, 1)
        deltas["latency_pct"] = delta_pct
        if delta_pct <= -5:
            improved += 1
            notes.append(f"Latenz {delta_pct} %")
        elif delta_pct >= 5:
            regressed += 1
            notes.append(f"Latenz +{delta_pct} %")

    base_err, cur_err = baseline.get("swarm_error_rate"), current.get("swarm_error_rate")
    if isinstance(base_err, (int, float)) and isinstance(cur_err, (int, float)):
        delta_pp = round((cur_err - base_err) * 100, 1)
        deltas["error_rate_pp"] = delta_pp
        if delta_pp <= -1.0:
            improved += 1
            notes.append(f"Fehlerrate {delta_pp} pp")
        elif delta_pp >= 1.0:
            regressed += 1
            notes.append(f"Fehlerrate +{delta_pp} pp")

    if regressed > improved:
        outcome, score = "regressed", -1.0
    elif improved > 0 and regressed == 0:
        outcome, score = "improved", 1.0
    elif improved > 0 and regressed > 0:
        outcome, score = "mixed", 0.0
    else:
        outcome, score = "neutral", 0.0
    return {"deltas": deltas, "outcome": outcome, "score": score, "notes": notes}


def register_execution(
    workspace_path: Path,
    executed: Dict[str, Any],
    now: Optional[datetime] = None,
) -> Optional[Dict[str, Any]]:
    """Store baseline metrics directly after a successful proposal execution."""
    if not isinstance(executed, dict) or not executed.get("success", True):
        return None
    proposal_id = executed.get("id")
    if not proposal_id:
        return None
    state = load_outcomes(workspace_path)
    items = state["items"]
    if proposal_id in items:
        return items[proposal_id]
    current = now.astimezone() if now is not None else _now()
    entry = {
        "id": proposal_id,
        "title": executed.get("title", ""),
        "pattern_type": executed.get("pattern_type", ""),
        "executed_at": current.isoformat(timespec="seconds"),
        "baseline": snapshot_metrics(workspace_path, now=current),
        "checks": {},
        "latest_outcome": "pending",
        "latest_score": 0.0,
    }
    items[proposal_id] = entry
    save_outcomes(workspace_path, state)
    return entry


def evaluate_due_outcomes(
    workspace_path: Path,
    now: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Run due 24h/7d outcome checks and persist results."""
    state = load_outcomes(workspace_path)
    current = now.astimezone() if now is not None else _now()
    checked: List[Dict[str, Any]] = []
    due = 0
    changed = False
    for entry in state.get("items", {}).values():
        if not isinstance(entry, dict):
            continue
        executed_at = _parse_ts(entry.get("executed_at"))
        if executed_at is None:
            continue
        elapsed = (current - executed_at).total_seconds() / 3600.0
        checks = entry.setdefault("checks", {})
        for label, hours in CHECK_HOURS.items():
            if elapsed < hours or label in checks:
                continue
            due += 1
            metrics = snapshot_metrics(workspace_path, now=current)
            comparison = _compare_metrics(entry.get("baseline") or {}, metrics)
            check = {
                "checked_at": current.isoformat(timespec="seconds"),
                "elapsed_hours": round(elapsed, 1),
                "metrics": metrics,
                "deltas": comparison["deltas"],
                "outcome": comparison["outcome"],
                "notes": comparison["notes"],
            }
            checks[label] = check
            entry["latest_outcome"] = comparison["outcome"]
            entry["latest_score"] = comparison["score"]
            checked.append(
                {
                    "id": entry.get("id"),
                    "title": entry.get("title", ""),
                    "check": label,
                    "outcome": comparison["outcome"],
                    "deltas": comparison["deltas"],
                }
            )
            changed = True
    if changed:
        save_outcomes(workspace_path, state)
    outcomes: Dict[str, int] = {}
    for entry in state.get("items", {}).values():
        if isinstance(entry, dict):
            label = str(entry.get("latest_outcome") or "pending")
            outcomes[label] = outcomes.get(label, 0) + 1
    return {
        "due": due,
        "checked": len(checked),
        "items": checked,
        "outcomes": outcomes,
        "total": len(state.get("items", {})),
    }


def get_priority_priors(workspace_path: Path) -> Dict[str, float]:
    """Derive per-pattern-type priority factors from completed outcome checks."""
    state = load_outcomes(workspace_path)
    by_type: Dict[str, List[float]] = {}
    for entry in state.get("items", {}).values():
        if not isinstance(entry, dict):
            continue
        if not entry.get("checks"):
            continue
        ptype = str(entry.get("pattern_type") or "")
        if not ptype:
            continue
        by_type.setdefault(ptype, []).append(float(entry.get("latest_score") or 0.0))
    priors: Dict[str, float] = {}
    for ptype, scores in by_type.items():
        avg = sum(scores) / len(scores)
        priors[ptype] = round(max(0.75, min(1.25, 1.0 + 0.25 * avg)), 3)
    return priors


def apply_outcome_priors(proposals: List[Any], priors: Dict[str, float]) -> List[Dict[str, Any]]:
    """Adjust expected ROI / approval requirement of new proposals via priors."""
    applied: List[Dict[str, Any]] = []
    if not priors:
        return applied
    for proposal in proposals:
        analysis = getattr(proposal, "analysis_reference", None)
        pattern = getattr(analysis, "pattern", None) if analysis is not None else None
        ptype = getattr(getattr(pattern, "pattern_type", None), "value", "") if pattern is not None else ""
        factor = priors.get(ptype, 1.0)
        if factor == 1.0:
            continue
        proposal.expected_roi = round(float(proposal.expected_roi or 0) * factor, 2)
        if factor < 1.0:
            proposal.human_approval_required = True
        applied.append(
            {
                "title": proposal.title,
                "pattern_type": ptype,
                "factor": factor,
                "expected_roi": proposal.expected_roi,
            }
        )
    return applied
