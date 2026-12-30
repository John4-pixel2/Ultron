"""Dynamic focus, brainstorm, mixed, and emergency mode governance."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, List, Optional


class EvolutionMode(Enum):
    """Execution modes for the Sommelier workflow."""

    FOCUS = "focus"
    BRAINSTORM = "brainstorm"
    MIXED = "mixed"
    EMERGENCY = "emergency"


@dataclass(frozen=True)
class ModeDecision:
    """A mode decision with evidence and a human-readable reason."""

    mode: EvolutionMode
    confidence: float
    reason: str
    signals: Dict[str, float]


class DynamicModeGovernor:
    """Choose the most useful workflow mode from evidence and audit risk."""

    def __init__(
        self,
        focus_confidence: float = 0.75,
        brainstorm_confidence: float = 0.55,
        divergence_threshold: float = 0.25,
        emergency_risk: float = 0.80,
    ):
        self.focus_confidence = focus_confidence
        self.brainstorm_confidence = brainstorm_confidence
        self.divergence_threshold = divergence_threshold
        self.emergency_risk = emergency_risk
        self.history: List[ModeDecision] = []

    def decide(
        self,
        *,
        expert_confidences: List[float],
        audit_risk: float,
        feasibility: float,
        approach_count: int,
        critical_failures: Optional[List[Dict[str, Any]]] = None,
        previous_mode: Optional[EvolutionMode] = None,
    ) -> ModeDecision:
        """Select focus, brainstorm, mixed, or emergency mode."""
        confidences = [max(0.0, min(1.0, value)) for value in expert_confidences]
        average_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        divergence = (
            max(confidences) - min(confidences) if len(confidences) > 1 else 0.0
        )
        audit_risk = max(0.0, min(1.0, audit_risk))
        feasibility = max(0.0, min(1.0, feasibility))
        critical_failures = critical_failures or []

        signals = {
            "average_confidence": average_confidence,
            "expert_divergence": divergence,
            "audit_risk": audit_risk,
            "feasibility": feasibility,
            "approach_count": float(approach_count),
            "critical_failures": float(len(critical_failures)),
        }

        if critical_failures or audit_risk >= self.emergency_risk or feasibility < 0.4:
            decision = ModeDecision(
                mode=EvolutionMode.EMERGENCY,
                confidence=0.95,
                reason="Critical audit evidence requires emergency review.",
                signals=signals,
            )
        elif (
            average_confidence < self.brainstorm_confidence
            or divergence >= self.divergence_threshold
            or approach_count >= 4
        ):
            decision = ModeDecision(
                mode=EvolutionMode.BRAINSTORM,
                confidence=1.0 - average_confidence,
                reason="High uncertainty or expert divergence opens the idea space.",
                signals=signals,
            )
        elif average_confidence >= self.focus_confidence and divergence <= 0.15:
            decision = ModeDecision(
                mode=EvolutionMode.FOCUS,
                confidence=average_confidence,
                reason="Strong expert agreement supports focused execution.",
                signals=signals,
            )
        else:
            decision = ModeDecision(
                mode=EvolutionMode.MIXED,
                confidence=(average_confidence + feasibility) / 2.0,
                reason="Evidence supports one main path with controlled alternatives.",
                signals=signals,
            )

        if previous_mode == EvolutionMode.EMERGENCY and decision.mode != EvolutionMode.EMERGENCY:
            decision = ModeDecision(
                mode=EvolutionMode.MIXED,
                confidence=decision.confidence,
                reason="Recover from emergency with a guarded mixed-mode transition.",
                signals=signals,
            )

        self.history.append(decision)
        return decision

    def should_rebrainstorm(self, decision: ModeDecision) -> bool:
        """Return whether the workflow should expand its idea space."""
        return decision.mode == EvolutionMode.BRAINSTORM

    def should_tighten_audit(self, decision: ModeDecision) -> bool:
        """Return whether audit and rollback gates must be strengthened."""
        return decision.mode in {
            EvolutionMode.EMERGENCY,
            EvolutionMode.MIXED,
        }
