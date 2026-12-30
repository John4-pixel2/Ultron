from pathlib import Path

from src.ai.dynamic_mode_governor import DynamicModeGovernor, EvolutionMode
from src.core.sommelier_orchestrator import (
    AuditResult,
    ExpertOpinion,
    MasterSommelierOrchestrator,
)


def test_governor_selects_focus_for_agreed_high_confidence_evidence():
    governor = DynamicModeGovernor()

    decision = governor.decide(
        expert_confidences=[0.9, 0.88, 0.92],
        audit_risk=0.2,
        feasibility=0.9,
        approach_count=2,
    )

    assert decision.mode == EvolutionMode.FOCUS
    assert decision.confidence >= 0.75


def test_governor_selects_brainstorm_for_divergent_experts():
    governor = DynamicModeGovernor()

    decision = governor.decide(
        expert_confidences=[0.95, 0.35],
        audit_risk=0.4,
        feasibility=0.7,
        approach_count=2,
    )

    assert decision.mode == EvolutionMode.BRAINSTORM
    assert governor.should_rebrainstorm(decision)


def test_governor_selects_mixed_for_moderate_evidence():
    governor = DynamicModeGovernor()

    decision = governor.decide(
        expert_confidences=[0.7, 0.65],
        audit_risk=0.45,
        feasibility=0.7,
        approach_count=2,
    )

    assert decision.mode == EvolutionMode.MIXED
    assert governor.should_tighten_audit(decision)


def test_governor_selects_emergency_for_critical_audit():
    governor = DynamicModeGovernor()

    decision = governor.decide(
        expert_confidences=[0.9, 0.85],
        audit_risk=0.95,
        feasibility=0.5,
        approach_count=2,
        critical_failures=[{"type": "rollback_missing"}],
    )

    assert decision.mode == EvolutionMode.EMERGENCY


def test_governor_recovers_from_emergency_to_mixed():
    governor = DynamicModeGovernor()
    emergency = governor.decide(
        expert_confidences=[0.9],
        audit_risk=0.95,
        feasibility=0.5,
        approach_count=2,
    )
    recovered = governor.decide(
        expert_confidences=[0.7],
        audit_risk=0.45,
        feasibility=0.7,
        approach_count=2,
        previous_mode=emergency.mode,
    )

    assert emergency.mode == EvolutionMode.EMERGENCY
    assert recovered.mode == EvolutionMode.MIXED


def test_orchestrator_converts_audit_and_expert_evidence(tmp_path):
    orchestrator = MasterSommelierOrchestrator(Path(tmp_path))
    opinions = [
        ExpertOpinion(
            expert_name="Architecture",
            expertise_area="architecture",
            priority=1,
            opinion="focused",
            concerns=[],
            recommendations=[],
            confidence=0.9,
        ),
        ExpertOpinion(
            expert_name="Security",
            expertise_area="security",
            priority=2,
            opinion="focused",
            concerns=[],
            recommendations=[],
            confidence=0.88,
        ),
    ]
    audit = AuditResult(
        feasibility_score=0.9,
        risk_level="LOW",
        estimated_effort="low",
        required_resources=[],
        validation_notes=[],
        approval_status="APPROVED",
    )

    decision = orchestrator._decide_workflow_mode(
        opinions,
        audit,
        approach_count=2,
        previous_mode=None,
    )

    assert decision.mode == EvolutionMode.FOCUS
