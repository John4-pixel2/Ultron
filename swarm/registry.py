"""Agent Registry for the active Self-Improving Swarm (Emergenz-Layer, Stufe 1).

Definiert einmalig, welche Rollen/Kanäle im aktiven Schwarm-Betrieb existieren
und schreibt einen Snapshot nach ``logs/swarm/agent_registry.json``. Die Registry
ist rein deklarativ (keine Importe, keine Seiteneffekte beim Lesen) und dient
als gemeinsame Landkarte für Orchestrator, Dashboard und Telegram.

Schema (``swarm-registry/v1``):
    {
      "schema": "swarm-registry/v1",
      "generated_at": "<ISO-8601>",
      "agents": [
        {
          "id": "swarm.observer",
          "name": "Observer",
          "role": "observer",
          "layer": "swarm",            # swarm | feedback | channel | memory
          "capabilities": ["scan", ...],
          "module": "swarm.agents.observer",
          "attr": "ObserverAgent",
          "requires_approval": false,
          "writes": ["opportunities"],
          "description": "..."
        }
      ]
    }
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

REGISTRY_SCHEMA = "swarm-registry/v1"
REGISTRY_FILENAME = "agent_registry.json"


@dataclass(frozen=True)
class AgentSpec:
    """One registered role/channel of the swarm system."""

    id: str
    name: str
    role: str
    layer: str
    capabilities: Tuple[str, ...] = field(default_factory=tuple)
    module: str = ""
    attr: str = ""
    requires_approval: bool = False
    writes: Tuple[str, ...] = field(default_factory=tuple)
    description: str = ""

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["capabilities"] = list(self.capabilities)
        data["writes"] = list(self.writes)
        return data


class AgentRegistry:
    """In-memory registry with deterministic ordering by id."""

    def __init__(self, agents: Optional[Iterable[AgentSpec]] = None):
        self._agents: Dict[str, AgentSpec] = {}
        for spec in agents or ():
            self.register(spec)

    def register(self, spec: AgentSpec) -> None:
        if not spec.id or not spec.role:
            raise ValueError("AgentSpec benötigt id und role")
        if spec.id in self._agents:
            raise ValueError(f"Agent bereits registriert: {spec.id}")
        self._agents[spec.id] = spec

    def get(self, agent_id: str) -> Optional[AgentSpec]:
        return self._agents.get(agent_id)

    def list_agents(self) -> List[AgentSpec]:
        return [self._agents[key] for key in sorted(self._agents)]

    def by_role(self, role: str) -> List[AgentSpec]:
        return [spec for spec in self.list_agents() if spec.role == role]

    def by_layer(self, layer: str) -> List[AgentSpec]:
        return [spec for spec in self.list_agents() if spec.layer == layer]

    def __len__(self) -> int:
        return len(self._agents)

    def to_dict(self, now: Optional[datetime] = None) -> Dict[str, Any]:
        generated = (now or datetime.now().astimezone()).isoformat(timespec="seconds")
        return {
            "schema": REGISTRY_SCHEMA,
            "generated_at": generated,
            "agents": [spec.to_dict() for spec in self.list_agents()],
        }


def default_registry() -> AgentRegistry:
    """Registry of the components active in the hourly swarm cycle + channels."""
    specs = [
        AgentSpec(
            id="swarm.observer",
            name="Observer",
            role="observer",
            layer="swarm",
            capabilities=("scan_opportunities",),
            module="swarm.agents.observer",
            attr="ObserverAgent",
            writes=("opportunities",),
            description="Beobachtet Logs/History deterministisch und erkennt Muster.",
        ),
        AgentSpec(
            id="swarm.analyst",
            name="Analyst",
            role="analyst",
            layer="swarm",
            capabilities=("analyze_patterns",),
            module="swarm.agents.analyst",
            attr="AnalystAgent",
            writes=("recommendations",),
            description="Bewertet Muster und Prioritäten.",
        ),
        AgentSpec(
            id="swarm.proposer",
            name="Proposer",
            role="proposer",
            layer="swarm",
            capabilities=("generate_proposals",),
            module="swarm.agents.proposer",
            attr="ProposerAgent",
            writes=("proposals",),
            description="Erzeugt Verbesserungsvorschläge.",
        ),
        AgentSpec(
            id="swarm.validator",
            name="Validator",
            role="validator",
            layer="swarm",
            capabilities=("validate_proposal",),
            module="swarm.agents.validator",
            attr="ValidatorAgent",
            writes=("validation",),
            description="Prüft Vorschläge (Syntax, Tests/Sandbox).",
        ),
        AgentSpec(
            id="swarm.executor",
            name="Executor",
            role="executor",
            layer="swarm",
            capabilities=("execute_proposal", "rollback"),
            module="swarm.agents.executor",
            attr="ExecutorAgent",
            requires_approval=True,
            writes=("files", "backups"),
            description="Führt freigegebene Vorschläge mit Backup/Rollback aus.",
        ),
        AgentSpec(
            id="swarm.librarian",
            name="Librarian",
            role="librarian",
            layer="swarm",
            capabilities=("document_improvement",),
            module="swarm.agents.librarian",
            attr="LibrarianAgent",
            writes=("knowledge", "history"),
            description="Dokumentiert Verbesserungen und Lernerfahrungen.",
        ),
        AgentSpec(
            id="swarm.learner",
            name="Learning Agent",
            role="learner",
            layer="swarm",
            capabilities=("learning_cycle",),
            module="swarm.agents.learning_agent",
            attr="ProjectBasedLearningAgent",
            writes=("learning_sessions",),
            description="Projektbasiertes Lernen (nicht im Standardzyklus aktiv).",
        ),
        AgentSpec(
            id="feedback.outcomes",
            name="Outcome Tracker",
            role="feedback",
            layer="feedback",
            capabilities=("register_execution", "evaluate_due_outcomes", "priority_priors"),
            module="swarm.outcomes",
            attr="evaluate_due_outcomes",
            writes=("swarm_outcomes", "stigmergy"),
            description="Misst ausgeführte Vorschläge nach 24 h / 7 d gegen Baseline.",
        ),
        AgentSpec(
            id="feedback.decision_feedback",
            name="Decision Feedback",
            role="feedback",
            layer="feedback",
            capabilities=("filter_proposals", "dampen_proposals"),
            module="swarm.decision_feedback",
            attr="apply_decision_feedback",
            writes=("proposals",),
            description="Filtert/dämpft Vorschläge anhand menschlicher Entscheidungen.",
        ),
        AgentSpec(
            id="feedback.advisor",
            name="FreeLLM Advisor",
            role="advisor",
            layer="feedback",
            capabilities=("advisory_summary",),
            module="swarm.advisor",
            attr="run_advisor",
            writes=("advisory_log",),
            description="Beratende Zusammenfassung (1 LLM-Call, optional).",
        ),
        AgentSpec(
            id="memory.approvals",
            name="Approvals Store",
            role="memory",
            layer="memory",
            capabilities=("load_approvals", "upsert_pending", "mark_executed"),
            module="swarm.approvals",
            attr="load_approvals",
            writes=("swarm_approvals",),
            description="Freigabe-Queue (Schreiben nur über HUD/Dashboard-Freigabe).",
        ),
        AgentSpec(
            id="memory.stigmergy",
            name="Stigmergie-Marker",
            role="memory",
            layer="memory",
            capabilities=("deposit_marker", "active_markers", "apply_priors"),
            module="swarm.stigmergy",
            attr="active_markers",
            writes=("swarm_stigmergy",),
            description="Gemeinsame Umgebungsmarker (decay/expiry) als Koordinationsmedium.",
        ),
        AgentSpec(
            id="channel.dashboard",
            name="Swarm Control Center",
            role="channel",
            layer="channel",
            capabilities=("read_overview", "approvals_hitl", "read_emergence"),
            module="scripts.swarm_dashboard",
            attr="",
            writes=("approvals_decisions",),
            description="Streamlit-Dashboard :8501 (Übersicht, Freigaben, Emergenz-Layer).",
        ),
        AgentSpec(
            id="channel.telegram",
            name="Telegram Operator",
            role="channel",
            layer="channel",
            capabilities=("read_status", "swarm_summary"),
            module="operator_ultron.core.telegram_bot",
            attr="format_swarm_status",
            writes=(),
            description="Read-only /swarm-Zusammenfassung über den Ultron-Telegram-Bot.",
        ),
        AgentSpec(
            id="orchestrator.unified",
            name="Unified Orchestrator",
            role="orchestrator",
            layer="swarm",
            capabilities=("run_improvement_cycle", "registry_snapshot", "record_outcomes"),
            module="swarm.unified_orchestrator",
            attr="UnifiedOrchestrator",
            writes=("logs_swarm", "stigmergy", "registry_snapshot"),
            description="Ein Einstiegspunkt für den aktiven Schwarm-Zyklus.",
        ),
    ]
    return AgentRegistry(specs)


def snapshot_path(workspace_path: Path) -> Path:
    return Path(workspace_path) / "logs" / "swarm" / REGISTRY_FILENAME


def write_registry_snapshot(
    workspace_path: Path,
    registry: Optional[AgentRegistry] = None,
    now: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Persist the registry snapshot atomically and return it."""
    registry = registry or default_registry()
    snapshot = registry.to_dict(now=now)
    path = snapshot_path(workspace_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)
    return snapshot


def load_registry_snapshot(workspace_path: Path) -> Dict[str, Any]:
    """Read the persisted registry snapshot; empty dict if missing/invalid."""
    path = snapshot_path(workspace_path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}
