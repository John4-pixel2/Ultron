"""
Cost Snapshot – Phase 1 (Audit)

Reads the existing CostTrackingService data files and normalises them
onto the evaluation framework's common cost schema.

Produces:
  - CostSnapshot: normalised per-model cost & token statistics
  - CostSnapshotReport: full project-level cost picture for the audit report

No data is written back; this is read-only extraction.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------------
# Normalised data models
# ---------------------------------------------------------------------------

@dataclass
class ModelCostSnapshot:
    """
    Normalised cost record for one model, extracted from cost_tracking_service data.
    Uses the framework's common field names regardless of the source file structure.
    """
    model: str
    provider: str                    # Resolved from model_costs.json or heuristic
    cost_class: str                  # "free" | "paid" | "UNKNOWN"
    input_cost_per_1k_tokens: float  # USD; 0.0 for free tier
    output_cost_per_1k_tokens: float
    observed_total_cost: float       # From usage_records (may be 0 if no history)
    observed_total_tokens: int
    observed_usage_count: int
    is_configured: bool              # True if in model_costs.json
    notes: str = ""


@dataclass
class AgentCostSnapshot:
    """Aggregated cost per agent_id from usage records."""
    agent_id: str
    total_cost: float
    total_tokens: int
    usage_count: int
    models_used: List[str] = field(default_factory=list)


@dataclass
class CostSnapshotReport:
    """Full cost audit result."""
    generated_at: str
    data_dir: str
    models: List[ModelCostSnapshot]
    agents: List[AgentCostSnapshot]
    monthly_token_limit: int
    current_month_usage: Dict[str, Any]
    total_tracked_cost: float
    total_tracked_tokens: int
    gaps: List[str]
    summary: Dict[str, Any]


# ---------------------------------------------------------------------------
# Snapshot builder
# ---------------------------------------------------------------------------

class CostSnapshotBuilder:
    """
    Reads raw cost tracking files and builds a normalised CostSnapshotReport.

    Files consumed (all optional – gaps are recorded if missing):
      data/cost_tracking/model_costs.json     – per-model price config
      data/cost_tracking/costs_summary.json   – aggregated by model / agent / date
      data/cost_tracking/usage_records.jsonl  – per-request detail (for cross-check)
    """

    DEFAULT_MONTHLY_LIMIT = 6_000_000  # Groq free tier default

    def __init__(self, data_dir: Optional[Path] = None, project_root: Optional[Path] = None):
        if data_dir:
            self.data_dir = data_dir
        else:
            root = project_root or Path(__file__).resolve().parent.parent.parent
            self.data_dir = root / "data" / "cost_tracking"

        self.gaps: List[str] = []

    def build(self) -> CostSnapshotReport:
        from datetime import datetime

        model_costs_raw = self._load_json(self.data_dir / "model_costs.json")
        costs_summary = self._load_json(self.data_dir / "costs_summary.json")
        usage_records = self._load_jsonl(self.data_dir / "usage_records.jsonl")

        model_snapshots = self._build_model_snapshots(model_costs_raw, costs_summary)
        agent_snapshots = self._build_agent_snapshots(costs_summary, usage_records)

        monthly_limit = self.DEFAULT_MONTHLY_LIMIT
        current_month_usage = self._extract_current_month(costs_summary)

        total_cost = costs_summary.get("total_cost", 0.0) if costs_summary else 0.0
        total_tokens = costs_summary.get("total_tokens", 0) if costs_summary else 0

        summary = {
            "total_models_configured": len(model_snapshots),
            "total_agents_tracked": len(agent_snapshots),
            "free_tier_models": sum(1 for m in model_snapshots if m.cost_class == "free"),
            "paid_models": sum(1 for m in model_snapshots if m.cost_class == "paid"),
            "models_with_usage": sum(1 for m in model_snapshots if m.observed_usage_count > 0),
            "models_without_cost_config": sum(1 for m in model_snapshots if not m.is_configured),
            "total_gaps": len(self.gaps),
        }

        return CostSnapshotReport(
            generated_at=datetime.now().isoformat(),
            data_dir=str(self.data_dir),
            models=model_snapshots,
            agents=agent_snapshots,
            monthly_token_limit=monthly_limit,
            current_month_usage=current_month_usage,
            total_tracked_cost=total_cost,
            total_tracked_tokens=total_tokens,
            gaps=self.gaps,
            summary=summary,
        )

    # ------------------------------------------------------------------
    # Private builders
    # ------------------------------------------------------------------

    def _build_model_snapshots(
        self,
        model_costs_raw: Optional[Dict],
        costs_summary: Optional[Dict],
    ) -> List[ModelCostSnapshot]:
        snapshots: Dict[str, ModelCostSnapshot] = {}

        by_model = (costs_summary or {}).get("by_model", {})

        # Start from model_costs.json (price configuration)
        for model, cfg in (model_costs_raw or {}).items():
            provider = cfg.get("provider", "UNKNOWN")
            in_cost = cfg.get("input_cost_per_1k", 0.0)
            out_cost = cfg.get("output_cost_per_1k", 0.0)
            cost_class = "free" if (in_cost == 0.0 and out_cost == 0.0) else "paid"

            usage = by_model.get(model, {})
            snapshots[model] = ModelCostSnapshot(
                model=model,
                provider=provider,
                cost_class=cost_class,
                input_cost_per_1k_tokens=in_cost,
                output_cost_per_1k_tokens=out_cost,
                observed_total_cost=usage.get("total_cost", 0.0),
                observed_total_tokens=usage.get("total_tokens", 0),
                observed_usage_count=usage.get("usage_count", 0),
                is_configured=True,
            )

        # Add models seen in usage summary but NOT in model_costs.json
        for model, usage in by_model.items():
            if model not in snapshots:
                self.gaps.append(
                    f"Model '{model}' has usage records but no cost configuration in model_costs.json"
                )
                snapshots[model] = ModelCostSnapshot(
                    model=model,
                    provider="UNKNOWN",
                    cost_class="UNKNOWN",
                    input_cost_per_1k_tokens=0.0,
                    output_cost_per_1k_tokens=0.0,
                    observed_total_cost=usage.get("total_cost", 0.0),
                    observed_total_tokens=usage.get("total_tokens", 0),
                    observed_usage_count=usage.get("usage_count", 0),
                    is_configured=False,
                    notes="No cost config – cost_class and provider are UNKNOWN",
                )

        if not snapshots:
            self.gaps.append(
                "No model cost data found. data/cost_tracking/ may be empty "
                "(no LLM calls recorded yet or files not yet created)."
            )

        return list(snapshots.values())

    def _build_agent_snapshots(
        self,
        costs_summary: Optional[Dict],
        usage_records: List[Dict],
    ) -> List[AgentCostSnapshot]:
        agents: Dict[str, AgentCostSnapshot] = {}

        by_agent = (costs_summary or {}).get("by_agent", {})
        for agent_id, data in by_agent.items():
            agents[agent_id] = AgentCostSnapshot(
                agent_id=agent_id,
                total_cost=data.get("total_cost", 0.0),
                total_tokens=data.get("total_tokens", 0),
                usage_count=data.get("usage_count", 0),
            )

        # Enrich with models_used from detail records
        for rec in usage_records:
            aid = rec.get("agent_id")
            model = rec.get("model")
            if aid and model and aid in agents:
                if model not in agents[aid].models_used:
                    agents[aid].models_used.append(model)

        if not agents:
            self.gaps.append(
                "No agent cost data found. Either no LLM calls have been made "
                "or cost_tracking_service has not been initialised."
            )

        return list(agents.values())

    def _extract_current_month(self, costs_summary: Optional[Dict]) -> Dict[str, Any]:
        from datetime import datetime
        current_month = datetime.now().strftime("%Y-%m")
        by_date = (costs_summary or {}).get("by_date", {})
        return by_date.get(current_month, {
            "total_tokens": 0,
            "total_cost": 0.0,
            "usage_count": 0,
            "note": "No data for current month",
        })

    # ------------------------------------------------------------------
    # File loaders
    # ------------------------------------------------------------------

    def _load_json(self, path: Path) -> Optional[Dict]:
        if not path.exists():
            self.gaps.append(f"File not found: {path.name} (expected at {path})")
            return None
        try:
            with open(path) as f:
                return json.load(f)
        except Exception as e:
            self.gaps.append(f"Could not parse {path.name}: {e}")
            return None

    def _load_jsonl(self, path: Path) -> List[Dict]:
        if not path.exists():
            self.gaps.append(f"File not found: {path.name} (expected at {path})")
            return []
        records = []
        try:
            with open(path) as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            records.append(json.loads(line))
                        except json.JSONDecodeError:
                            pass
        except Exception as e:
            self.gaps.append(f"Could not read {path.name}: {e}")
        return records


# ---------------------------------------------------------------------------
# Convenience function
# ---------------------------------------------------------------------------

def build_cost_snapshot(
    data_dir: Optional[Path] = None,
    project_root: Optional[Path] = None,
) -> CostSnapshotReport:
    """Build a normalised cost snapshot from the project's cost tracking data."""
    builder = CostSnapshotBuilder(data_dir=data_dir, project_root=project_root)
    return builder.build()


def cost_snapshot_to_dict(report: CostSnapshotReport) -> Dict[str, Any]:
    return {
        "generated_at": report.generated_at,
        "data_dir": report.data_dir,
        "summary": report.summary,
        "monthly_token_limit": report.monthly_token_limit,
        "current_month_usage": report.current_month_usage,
        "total_tracked_cost": report.total_tracked_cost,
        "total_tracked_tokens": report.total_tracked_tokens,
        "gaps": report.gaps,
        "models": [asdict(m) for m in report.models],
        "agents": [asdict(a) for a in report.agents],
    }
