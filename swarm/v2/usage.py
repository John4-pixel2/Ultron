"""Kosten- und Token-Ledger mit Monatsbudget (lokal, append-only JSONL)."""

from __future__ import annotations

import fcntl
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _now_iso() -> str:
    return datetime.now().isoformat()


def _parse_ts(value: Any) -> Optional[datetime]:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is not None:
        parsed = parsed.astimezone().replace(tzinfo=None)
    return parsed


def _to_int(value: Any) -> int:
    try:
        return max(0, int(value or 0))
    except (TypeError, ValueError):
        return 0


def _to_float(value: Any) -> float:
    try:
        return max(0.0, float(value or 0))
    except (TypeError, ValueError):
        return 0.0


class UsageLedger:
    """Schreibt Nutzungsereignisse nach ``data/v2/usage.jsonl``.

    Das Budget liegt in ``data/v2/budget.json``. Fehlt es, ist kein Budget
    gesetzt (Status ``not_set``) – es wird nie stillschweigend ein Limit
    erfunden.
    """

    def __init__(self, project_root: Optional[Path] = None, data_dir: Optional[Path] = None):
        self.project_root = Path(project_root or PROJECT_ROOT)
        if data_dir:
            self.data_dir = Path(data_dir)
        elif os.getenv("ULTRON_V2_DATA_DIR"):
            self.data_dir = Path(os.environ["ULTRON_V2_DATA_DIR"])
        else:
            self.data_dir = self.project_root / "data" / "v2"
        self.path = self.data_dir / "usage.jsonl"
        self.budget_path = self.data_dir / "budget.json"
        self.lock_path = self.data_dir / "usage.lock"

    # -- Schreiben ---------------------------------------------------------
    def record(
        self,
        *,
        provider: str,
        model: str,
        tokens_in: int = 0,
        tokens_out: int = 0,
        cost_usd: float = 0.0,
        agent: str = "",
        source: str = "",
        timestamp: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        entry: Dict[str, Any] = {
            "timestamp": timestamp or _now_iso(),
            "provider": str(provider or "unknown"),
            "model": str(model or "unknown"),
            "agent": str(agent or ""),
            "source": str(source or ""),
            "tokens_in": _to_int(tokens_in),
            "tokens_out": _to_int(tokens_out),
            "tokens_total": _to_int(tokens_in) + _to_int(tokens_out),
            "cost_usd": round(_to_float(cost_usd), 8),
        }
        if metadata:
            entry["metadata"] = metadata
        self.data_dir.mkdir(parents=True, exist_ok=True)
        line = json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n"
        with open(self.lock_path, "w", encoding="utf-8") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                with open(self.path, "a", encoding="utf-8") as handle:
                    handle.write(line)
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        return entry

    def record_usage(
        self,
        usage: Optional[Dict[str, Any]],
        *,
        provider: str,
        model: str,
        agent: str = "",
        source: str = "",
    ) -> Optional[Dict[str, Any]]:
        """Extrahiert OpenAI-kompatible Token-Felder und schreibt sie.

        Ohne verwertbare Token-/Kostenangaben wird nichts geschrieben, damit
        das Ledger keine erfundenen Nullen sammelt.
        """
        if not isinstance(usage, dict) or not usage:
            return None
        tokens_in = _to_int(usage.get("prompt_tokens") or usage.get("input_tokens"))
        tokens_out = _to_int(usage.get("completion_tokens") or usage.get("output_tokens"))
        total = _to_int(usage.get("total_tokens"))
        if tokens_in == 0 and tokens_out == 0 and total > 0:
            tokens_in = total
        cost = usage.get("cost_usd")
        if cost is None:
            cost = usage.get("cost")
        if tokens_in == 0 and tokens_out == 0 and _to_float(cost) == 0.0:
            return None
        return self.record(
            provider=provider,
            model=model,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            cost_usd=_to_float(cost),
            agent=agent,
            source=source,
        )

    def set_budget(self, monthly_limit_usd: Optional[float]) -> Dict[str, Any]:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        payload: Dict[str, Any] = {"updated_at": _now_iso()}
        if monthly_limit_usd is not None:
            limit = _to_float(monthly_limit_usd)
            if limit <= 0:
                raise ValueError("Budget muss groesser als 0 sein")
            payload["monthly_limit_usd"] = round(limit, 6)
        tmp = self.budget_path.with_name(self.budget_path.name + ".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, self.budget_path)
        return payload

    def get_budget(self) -> Optional[float]:
        try:
            data = json.loads(self.budget_path.read_text(encoding="utf-8"))
        except Exception:
            return None
        limit = data.get("monthly_limit_usd")
        if limit is None:
            return None
        value = _to_float(limit)
        return value if value > 0 else None

    # -- Lesen / Auswerten -------------------------------------------------
    def iter_records(self) -> Iterable[Dict[str, Any]]:
        if not self.path.exists():
            return []
        records: List[Dict[str, Any]] = []
        try:
            with open(self.path, "r", encoding="utf-8") as handle:
                for line in handle:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        item = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if isinstance(item, dict):
                        records.append(item)
        except OSError:
            return []
        return records

    def summary(self, days: int = 30, now: Optional[datetime] = None) -> Dict[str, Any]:
        now = now or datetime.now()
        since = now - timedelta(days=max(1, int(days or 30)))
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        total_calls = 0
        total_in = 0
        total_out = 0
        total_cost = 0.0
        month_cost = 0.0
        by_model: Dict[str, Dict[str, Any]] = {}
        by_agent: Dict[str, Dict[str, Any]] = {}
        recent: List[Dict[str, Any]] = []

        for item in self.iter_records():
            ts = _parse_ts(item.get("timestamp"))
            if ts is None:
                continue
            if ts > now + timedelta(minutes=5):
                continue
            cost = _to_float(item.get("cost_usd"))
            if ts >= month_start:
                month_cost += cost
            if ts < since:
                continue
            tokens_in = _to_int(item.get("tokens_in"))
            tokens_out = _to_int(item.get("tokens_out"))
            total_calls += 1
            total_in += tokens_in
            total_out += tokens_out
            total_cost += cost

            model_key = f"{item.get('provider') or 'unknown'}/{item.get('model') or 'unknown'}"
            bucket = by_model.setdefault(model_key, {"calls": 0, "tokens_in": 0, "tokens_out": 0, "cost_usd": 0.0})
            bucket["calls"] += 1
            bucket["tokens_in"] += tokens_in
            bucket["tokens_out"] += tokens_out
            bucket["cost_usd"] = round(bucket["cost_usd"] + cost, 8)

            agent_key = str(item.get("agent") or "unbekannt")
            abucket = by_agent.setdefault(agent_key, {"calls": 0, "tokens": 0, "cost_usd": 0.0})
            abucket["calls"] += 1
            abucket["tokens"] += tokens_in + tokens_out
            abucket["cost_usd"] = round(abucket["cost_usd"] + cost, 8)

            recent.append(
                {
                    "timestamp": item.get("timestamp"),
                    "provider": item.get("provider"),
                    "model": item.get("model"),
                    "agent": item.get("agent"),
                    "tokens_in": tokens_in,
                    "tokens_out": tokens_out,
                    "cost_usd": round(cost, 8),
                }
            )

        recent.sort(key=lambda r: str(r.get("timestamp") or ""), reverse=True)
        limit = self.get_budget()
        if limit is None:
            budget_status = "not_set"
            remaining = None
            used_ratio = None
        else:
            remaining = round(limit - month_cost, 8)
            used_ratio = round(month_cost / limit, 4)
            if month_cost >= limit:
                budget_status = "exceeded"
            elif used_ratio >= 0.8:
                budget_status = "warn"
            else:
                budget_status = "ok"

        return {
            "days": max(1, int(days or 30)),
            "since": since.isoformat(),
            "calls": total_calls,
            "tokens_in": total_in,
            "tokens_out": total_out,
            "tokens_total": total_in + total_out,
            "cost_usd": round(total_cost, 8),
            "month_cost_usd": round(month_cost, 8),
            "by_model": by_model,
            "by_agent": by_agent,
            "recent": recent[:50],
            "budget": {
                "monthly_limit_usd": limit,
                "status": budget_status,
                "remaining_usd": remaining,
                "used_ratio": used_ratio,
            },
        }
