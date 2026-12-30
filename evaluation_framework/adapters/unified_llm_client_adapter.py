"""
Adapter: UnifiedLLMClient – Phase 1 stub

Bridges the existing UnifiedLLMClient into the evaluation framework.
Phase 1: read-only introspection (model, provider, agent_type).
Phase 3: will intercept requests/responses to emit telemetry.
"""

from __future__ import annotations

from typing import Any, Dict, Optional


class UnifiedLLMClientAdapter:
    """
    Thin wrapper around UnifiedLLMClient that exposes evaluation metadata
    without modifying the existing client's behaviour.

    Phase 1 (Audit)
    ---------------
    - Reads active model, provider, and agent_type from a live or mock client.
    - Produces an inventory snapshot dict compatible with UsageCatalogEntry.

    Phase 3 (Implementation – TODO)
    --------------------------------
    - Intercept get_text_response / get_json_response to record latency,
      token counts, and success/failure per call.
    - Feed intercepted data into the telemetry collector.
    """

    def __init__(self, client: Optional[Any] = None):
        """
        Args:
            client: An existing UnifiedLLMClient instance, or None to
                    instantiate in simulation mode for inspection only.
        """
        self._client = client or self._create_simulation_client()

    # ------------------------------------------------------------------
    # Phase 1 API
    # ------------------------------------------------------------------

    def describe(self) -> Dict[str, Any]:
        """Return a metadata dict describing the active client configuration."""
        try:
            provider = self._client.active_provider
            provider_str = provider.value if provider else "UNKNOWN"
        except AttributeError:
            provider_str = "UNKNOWN"

        return {
            "model": getattr(self._client, "model", "UNKNOWN"),
            "provider": provider_str,
            "agent_type": getattr(self._client, "agent_type", None),
            "simulation_mode": getattr(self._client, "simulation_mode", False),
            "cost_tracking_enabled": getattr(self._client, "enable_cost_tracking", False),
            "source_file": "src/ai/unified_llm_client.py",
            "component": "UnifiedLLMClient",
            "selection_rule": "fallback_chain + agent_mapping + env_var(PREFER_FREE_LLMAPI)",
            "cost_source": "cost_tracking_service",
        }

    def get_agent_model_info(self, agent_type: str) -> Dict[str, Any]:
        """Return model info for a specific agent_type using the existing mapping."""
        try:
            mapping = self._client._load_agent_model_mapping()
            agent_cfg = mapping.get("agent_model_mapping", {}).get(agent_type, {})
            return {
                "agent_type": agent_type,
                "primary_model": agent_cfg.get("primary_model", "UNKNOWN"),
                "fallback_models": agent_cfg.get("fallback_models", []),
                "task_types": agent_cfg.get("task_types", []),
                "provider": agent_cfg.get("provider", "UNKNOWN"),
            }
        except Exception as exc:
            return {"agent_type": agent_type, "error": str(exc)}

    # ------------------------------------------------------------------
    # Phase 3 TODO stubs
    # ------------------------------------------------------------------

    def intercept_request(self, system_prompt: str, user_prompt: str, **kwargs) -> Dict[str, Any]:
        """
        TODO Phase 3: Record pre-request metadata (timestamps, token estimates)
        and forward the call to the underlying client.
        """
        raise NotImplementedError("intercept_request is a Phase 3 feature.")

    def get_telemetry_record(self) -> Dict[str, Any]:
        """
        TODO Phase 3: Return the last captured telemetry record
        (latency, tokens, cost, success flag).
        """
        raise NotImplementedError("get_telemetry_record is a Phase 3 feature.")

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _create_simulation_client() -> Any:
        try:
            from src.ai.unified_llm_client import UnifiedLLMClient
            return UnifiedLLMClient(simulation_mode=True, enable_cost_tracking=False)
        except ImportError:
            return _MockClient()


class _MockClient:
    """Minimal stand-in when src.ai is not importable (e.g. during standalone tests)."""
    model = "UNKNOWN"
    active_provider = None
    agent_type = None
    simulation_mode = True
    enable_cost_tracking = False

    def _load_agent_model_mapping(self) -> Dict:
        return {}
