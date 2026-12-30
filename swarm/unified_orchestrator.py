"""Unified Orchestrator — ein Einstiegspunkt für den aktiven Schwarm-Zyklus.

Verbindet die bestehenden Rollen (SelfImprovingSwarm) mit der Agent-Registry
und dem Stigmergie-Speicher:

1. Registry-Snapshot schreiben (``logs/swarm/agent_registry.json``)
2. Improvement-Zyklus ausführen (inkl. Stigmergie-Priors im Orchestrator)
3. Outcome-Checks als Stigmergie-Marker ablegen
4. Kompakte Zusammenfassung für Cycle-Record, Dashboard und Telegram

Die eigentliche Freigabe-/Ausführungslogik bleibt unverändert im
``SelfImprovingSwarm`` (HUD/Dashboard-Freigabe, Backups, Rollback).
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from swarm.orchestrator import SelfImprovingSwarm
from swarm.registry import (
    REGISTRY_FILENAME,
    AgentRegistry,
    default_registry,
    load_registry_snapshot,
    write_registry_snapshot,
)
from swarm.stigmergy import (
    clear_expired,
    record_outcome_signals as _record_outcome_signals,
    summarize_state,
)


class UnifiedOrchestrator:
    """Single entry point for the active swarm cycle + emergence memory."""

    def __init__(
        self,
        workspace_path: Optional[Path] = None,
        registry: Optional[AgentRegistry] = None,
    ):
        self.workspace_path = Path(workspace_path) if workspace_path else Path.cwd()
        self.registry = registry or default_registry()
        self.swarm = SelfImprovingSwarm(workspace_path=self.workspace_path)
        self.latest_snapshot: Optional[Dict[str, Any]] = None

    def write_registry_snapshot(self, now: Optional[datetime] = None) -> Dict[str, Any]:
        snapshot = write_registry_snapshot(
            self.workspace_path, self.registry, now=now
        )
        self.latest_snapshot = snapshot
        return snapshot

    def registry_summary(self) -> Dict[str, Any]:
        snapshot = self.latest_snapshot or load_registry_snapshot(self.workspace_path)
        agents: List[Dict[str, Any]] = list((snapshot or {}).get("agents") or [])
        if not agents:
            agents = list(self.registry.to_dict().get("agents") or [])
        layers: Dict[str, int] = {}
        for agent in agents:
            layer = str(agent.get("layer") or "unknown")
            layers[layer] = layers.get(layer, 0) + 1
        return {
            "schema": (snapshot or {}).get("schema", ""),
            "count": len(agents),
            "layers": layers,
            "snapshot_path": f"logs/swarm/{REGISTRY_FILENAME}",
        }

    async def run_improvement_cycle(self, **kwargs: Any):
        """Write the registry snapshot, then run the bounded swarm cycle."""
        clear_expired(self.workspace_path)
        self.write_registry_snapshot()
        return await self.swarm.run_improvement_cycle(**kwargs)

    def record_outcome_signals(
        self,
        outcome_result: Dict[str, Any],
        now: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Deposit stigmergy markers from outcome checks and return summary."""
        deposited = _record_outcome_signals(
            self.workspace_path, outcome_result, now=now
        )
        return {
            "deposited": [marker.get("id") for marker in deposited],
            "summary": summarize_state(self.workspace_path, now=now),
        }

    def stigmergy_summary(self, now: Optional[datetime] = None, limit: int = 5) -> Dict[str, Any]:
        return summarize_state(self.workspace_path, now=now, limit=limit)
