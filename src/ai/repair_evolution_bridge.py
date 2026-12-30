"""Connect safe repair outcomes to the evolutionary agent laboratory."""

from __future__ import annotations

import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from src.ai.evolution_policy import EvolutionPolicy, PromotionDecision
from src.ai.safe_repair_loop import RepairOutcome
from swarm.agents.evolutionary_lab import (
    AgentGenome,
    EvolutionaryAgentLab,
    EvolutionTrial,
)


class RepairEvolutionBridge:
    """Record repair outcomes as evolution trials and propose mutations."""

    def __init__(
        self,
        project_root: Path,
        agent_id: str = "safe_repair_loop",
        lab_base_path: Optional[Path] = None,
    ):
        self.project_root = Path(project_root).resolve()
        self.agent_id = agent_id
        self.lab = EvolutionaryAgentLab(
            base_path=lab_base_path or self.project_root / ".evolutionary_lab"
        )
        self.policy = EvolutionPolicy(self.project_root)
        self._ensure_repair_agent()

    def _ensure_repair_agent(self) -> None:
        if self.agent_id in self.lab.population:
            return

        genome = AgentGenome(
            agent_id=self.agent_id,
            parent_id=None,
            version=1.0,
            validation_strictness=0.7,
            uncertainty_threshold=0.5,
            context_awareness_level=1,
            pattern_matching_depth=1,
            created_at=datetime.now().isoformat(),
            mutations=[],
            fitness_score=0.0,
        )
        self.lab.register_agent(genome, "# Safe repair loop agent placeholder")

    def record_outcome(self, outcome: RepairOutcome) -> Dict[str, Any]:
        """Persist one repair outcome and apply the project promotion policy."""
        async def task_func() -> Dict[str, Any]:
            return {
                "success": outcome.success,
                "changes_made": outcome.changed_files,
                "error": "" if outcome.success else outcome.message,
                "warnings": [] if outcome.success else [outcome.phase],
                "uncertainty_score": 0.1 if outcome.success else 0.8,
            }

        trial = asyncio.run(
            self.lab.run_evolution_trial(
                agent_id=self.agent_id,
                task_func=task_func,
                task_description=f"safe_repair:{outcome.phase}",
            )
        )

        agent_trials = [
            item for item in self.lab.trials_history if item.agent_id == self.agent_id
        ]
        promotion = self.policy.evaluate(agent_trials)

        mutation = None
        if promotion.promote and promotion.level in {"intermediate", "slow"}:
            mutation = self.lab.evolve_agent(self.agent_id)

        learning = {
            "trial": trial,
            "mutation": mutation,
            "promotion": promotion,
            "recorded_at": datetime.now().isoformat(),
        }
        self._save_learning(learning)
        return {
            "trial_id": trial.trial_id,
            "success": trial.success,
            "fitness_score": self.lab.population[self.agent_id].fitness_score,
            "promotion": self._promotion_payload(promotion),
            "mutation": (
                {
                    "agent_id": mutation.agent_id,
                    "version": mutation.version,
                    "mutations": mutation.mutations,
                }
                if mutation
                else None
            ),
        }

    def _save_learning(self, learning: Dict[str, Any]) -> None:
        learning_path = self.lab.learnings_path / (
            f"safe_repair_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.json"
        )
        trial: EvolutionTrial = learning["trial"]
        mutation: Optional[AgentGenome] = learning["mutation"]
        promotion: PromotionDecision = learning["promotion"]
        payload = {
            "trial": {
                "trial_id": trial.trial_id,
                "agent_id": trial.agent_id,
                "task_type": trial.task_type,
                "task_description": trial.task_description,
                "success": trial.success,
                "execution_time_ms": trial.execution_time_ms,
                "changes_made": trial.changes_made,
                "errors": trial.errors,
                "warnings": trial.warnings,
                "uncertainty_score": trial.uncertainty_score,
                "root_cause": trial.root_cause,
                "fix_applied": trial.fix_applied,
                "timestamp": trial.timestamp,
            },
            "promotion": self._promotion_payload(promotion),
            "mutation": (
                {
                    "agent_id": mutation.agent_id,
                    "parent_id": mutation.parent_id,
                    "version": mutation.version,
                    "validation_strictness": mutation.validation_strictness,
                    "uncertainty_threshold": mutation.uncertainty_threshold,
                    "context_awareness_level": mutation.context_awareness_level,
                    "pattern_matching_depth": mutation.pattern_matching_depth,
                    "mutations": mutation.mutations,
                }
                if mutation
                else None
            ),
            "recorded_at": learning["recorded_at"],
        }
        learning_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    @staticmethod
    def _promotion_payload(decision: PromotionDecision) -> Dict[str, Any]:
        return {
            "level": decision.level,
            "promote": decision.promote,
            "reason": decision.reason,
            "trial_count": decision.trial_count,
            "success_count": decision.success_count,
            "success_rate": decision.success_rate,
            "critical_failures": decision.critical_failures,
        }
