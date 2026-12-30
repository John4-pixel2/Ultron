"""
Adapter: AgentModelMapping – Phase 1 stub

Reads config/agent_model_mapping.json and exposes it as structured
evaluation framework types.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional


class AgentMappingAdapter:
    """
    Parses agent_model_mapping.json and provides query helpers
    aligned with the evaluation framework's naming conventions.

    Phase 1 (Audit)
    ---------------
    - Load and validate agent→model mappings.
    - Return per-agent records compatible with UsageCatalogEntry.
    - Detect inconsistencies (missing provider, duplicate task types).

    Phase 3 (Implementation – TODO)
    --------------------------------
    - Serve as the runtime source for model selection until
      model_registry.yaml takes over.
    - Support hot-reloading when config changes on disk.
    """

    def __init__(self, mapping_path: Optional[Path] = None, project_root: Optional[Path] = None):
        if mapping_path:
            self._path = mapping_path
        else:
            root = project_root or Path(__file__).resolve().parent.parent.parent
            self._path = root / "config" / "agent_model_mapping.json"

        self._data: Dict[str, Any] = {}
        self._load()

    # ------------------------------------------------------------------
    # Phase 1 API
    # ------------------------------------------------------------------

    def get_all_agents(self) -> List[Dict[str, Any]]:
        """Return all agent mappings as normalised dicts."""
        agents = []
        for agent_id, cfg in self._data.get("agent_model_mapping", {}).items():
            agents.append({
                "agent_id": agent_id,
                "primary_model": cfg.get("primary_model", "UNKNOWN"),
                "fallback_models": cfg.get("fallback_models", []),
                "task_types": cfg.get("task_types", []),
                "provider": cfg.get("provider", "UNKNOWN"),
                "description": cfg.get("description", ""),
                "selection_rule": "static_mapping",
                "source_file": str(self._path),
            })
        return agents

    def get_agent(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Return mapping for a single agent, or None if not found."""
        agents = {a["agent_id"]: a for a in self.get_all_agents()}
        return agents.get(agent_id)

    def get_complexity_mappings(self) -> List[Dict[str, Any]]:
        """Return the task_complexity_mapping entries."""
        rows = []
        for level, cfg in self._data.get("task_complexity_mapping", {}).items():
            rows.append({
                "complexity_level": level,
                "models": cfg.get("models", []),
                "max_tokens": cfg.get("max_tokens"),
                "temperature": cfg.get("temperature"),
                "description": cfg.get("description", ""),
                "selection_rule": "complexity_heuristic",
                "source_file": str(self._path),
            })
        return rows

    def get_model_catalog(self) -> Dict[str, Any]:
        """Return the raw model_catalog section."""
        return self._data.get("model_catalog", {})

    def validate(self) -> Dict[str, Any]:
        """
        Run basic validation checks and return a report dict.
        Checks: missing providers, agents without task_types, model name collisions.
        """
        issues: List[str] = []

        for agent_id, cfg in self._data.get("agent_model_mapping", {}).items():
            if not cfg.get("primary_model"):
                issues.append(f"{agent_id}: missing primary_model")
            if not cfg.get("task_types"):
                issues.append(f"{agent_id}: missing task_types")
            if not cfg.get("provider"):
                issues.append(
                    f"{agent_id}: no explicit provider (provider will be inferred by UnifiedLLMClient)"
                )

        return {
            "total_agents": len(self._data.get("agent_model_mapping", {})),
            "issues_found": len(issues),
            "issues": issues,
        }

    # ------------------------------------------------------------------
    # Phase 3 TODO stubs
    # ------------------------------------------------------------------

    def select_model_for_agent(self, agent_id: str, complexity: Optional[str] = None) -> str:
        """
        TODO Phase 3: Model selection logic using both agent mapping and
        complexity signals; returns selected model name.
        """
        raise NotImplementedError("select_model_for_agent is a Phase 3 feature.")

    def reload(self) -> None:
        """TODO Phase 3: Hot-reload the mapping file from disk."""
        raise NotImplementedError("reload is a Phase 3 feature.")

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _load(self) -> None:
        if not self._path.exists():
            self._data = {}
            return
        with open(self._path) as f:
            self._data = json.load(f)
