"""
Adapter: CostTrackingService – Phase 1 stub

Bridges the existing CostTrackingService into the evaluation framework,
providing normalised cost snapshots without coupling to internal file paths.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional


class CostTrackingAdapter:
    """
    Read-only wrapper around CostTrackingService for the evaluation framework.

    Phase 1 (Audit)
    ---------------
    - Read current cost summary and model costs configuration.
    - Expose usage statistics per model and agent in framework schema.

    Phase 3 (Implementation – TODO)
    --------------------------------
    - Hook into track_usage() to emit evaluation telemetry alongside
      production cost records.
    - Support budget gating: reject benchmark runs that would exceed cost limits.
    """

    def __init__(self, service: Optional[Any] = None, data_dir: Optional[Path] = None):
        self._service = service or self._load_service(data_dir)

    # ------------------------------------------------------------------
    # Phase 1 API
    # ------------------------------------------------------------------

    def get_model_cost_config(self) -> Dict[str, Dict[str, Any]]:
        """
        Return per-model cost configuration in a normalised format.
        Fields: model, provider, input_cost_per_1k, output_cost_per_1k, cost_class
        """
        try:
            raw_costs = self._service.model_costs
            result = {}
            for model, cfg in raw_costs.items():
                result[model] = {
                    "model": cfg.model_name,
                    "provider": cfg.provider,
                    "input_cost_per_1k": cfg.input_cost_per_1k,
                    "output_cost_per_1k": cfg.output_cost_per_1k,
                    "cost_class": "free" if (cfg.input_cost_per_1k == 0.0 and cfg.output_cost_per_1k == 0.0) else "paid",
                }
            return result
        except Exception as exc:
            return {"error": str(exc)}

    def get_usage_summary(self) -> Dict[str, Any]:
        """Return the full costs_summary dict from the service."""
        try:
            return self._service.get_total_costs()
        except Exception as exc:
            return {"error": str(exc)}

    def get_model_usage(self, model: str) -> Dict[str, Any]:
        """Return usage statistics for a specific model."""
        try:
            return self._service.get_model_costs(model)
        except Exception as exc:
            return {"error": str(exc)}

    def get_agent_usage(self, agent_id: str) -> Dict[str, Any]:
        """Return usage statistics for a specific agent."""
        try:
            return self._service.get_agent_costs(agent_id)
        except Exception as exc:
            return {"error": str(exc)}

    def get_current_month_status(self) -> Dict[str, Any]:
        """Return current month's token/cost usage and remaining budget."""
        try:
            return self._service.get_current_month_usage()
        except Exception as exc:
            return {"error": str(exc)}

    def get_top_models_by_usage(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Return most-used models ranked by token consumption."""
        try:
            summary = self._service.get_total_costs()
            models = [
                {"model": m, **stats}
                for m, stats in summary.get("by_model", {}).items()
            ]
            models.sort(key=lambda x: x.get("total_tokens", 0), reverse=True)
            return models[:limit]
        except Exception as exc:
            return [{"error": str(exc)}]

    def get_framework_cost_snapshot_dict(self) -> Dict[str, Any]:
        """
        Return a single dict combining config + usage for use in audit reports.
        This is the lightweight alternative to running CostSnapshotBuilder.
        """
        return {
            "model_cost_config": self.get_model_cost_config(),
            "usage_summary": self.get_usage_summary(),
            "current_month": self.get_current_month_status(),
            "top_models_by_usage": self.get_top_models_by_usage(5),
        }

    # ------------------------------------------------------------------
    # Phase 3 TODO stubs
    # ------------------------------------------------------------------

    def track_evaluation_run(self, model: str, task_type: str,
                              input_tokens: int, output_tokens: int,
                              success: bool = True) -> None:
        """
        TODO Phase 3: Record a benchmark evaluation call in the cost tracker
        so evaluation costs are tracked alongside production costs.
        """
        raise NotImplementedError("track_evaluation_run is a Phase 3 feature.")

    def check_budget_gate(self, estimated_cost_usd: float) -> bool:
        """
        TODO Phase 3: Return True if the estimated cost is within the configured
        benchmark budget; False if the run should be aborted.
        """
        raise NotImplementedError("check_budget_gate is a Phase 3 feature.")

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    @staticmethod
    def _load_service(data_dir: Optional[Path] = None) -> Any:
        try:
            from src.ai.cost_tracking_service import CostTrackingService
            return CostTrackingService(data_dir=data_dir)
        except ImportError:
            return _MockCostService()


class _MockCostService:
    """Stand-in when src.ai is not importable."""
    model_costs: Dict = {}

    def get_total_costs(self) -> Dict:
        return {"total_cost": 0.0, "total_tokens": 0, "by_agent": {}, "by_model": {}, "by_date": {}}

    def get_model_costs(self, model: str) -> Dict:
        return {"total_cost": 0.0, "total_tokens": 0, "usage_count": 0}

    def get_agent_costs(self, agent_id: str) -> Dict:
        return {"total_cost": 0.0, "total_tokens": 0, "usage_count": 0}

    def get_current_month_usage(self) -> Dict:
        return {"month": "UNKNOWN", "total_tokens": 0, "total_cost": 0.0, "usage_count": 0}
