"""
Evaluation Policy – Phase 2 Governance

Machine-readable model approval rules.  Defines which models may be used
for which task classes, what hard gates must pass before production use,
and the escalation path for policy violations.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set

from evaluation_framework.metrics.schemas import ModelRecommendationClass, TaskType
from evaluation_framework.scoring.recommendation_rules import (
    ModelRecommendation,
    RecommendationReport,
    RecommendationThresholds,
)


# ──────────────────────────────────────────────────────────────
# Hard Gate definitions
# ──────────────────────────────────────────────────────────────

@dataclass
class HardGate:
    """
    A single measurable condition that must be satisfied for a model to
    be approved for production use in a task class.
    """
    gate_id: str
    description: str
    metric: str
    operator: str          # "gte" | "lte" | "eq"
    threshold: float
    blocking: bool = True  # If True, failure prevents any production use.

    def evaluate(self, value: float) -> bool:
        if self.operator == "gte":
            return value >= self.threshold
        if self.operator == "lte":
            return value <= self.threshold
        if self.operator == "eq":
            return abs(value - self.threshold) < 1e-9
        raise ValueError(f"Unknown operator: {self.operator}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "gate_id": self.gate_id,
            "description": self.description,
            "metric": self.metric,
            "operator": self.operator,
            "threshold": self.threshold,
            "blocking": self.blocking,
        }


# ──────────────────────────────────────────────────────────────
# Built-in hard gates (referenced by task-class policies below)
# ──────────────────────────────────────────────────────────────

GATE_MIN_QUALITY_50 = HardGate(
    "gate-q-50", "Minimum avg quality ≥ 0.50", "avg_quality_score", "gte", 0.50
)
GATE_MIN_QUALITY_65 = HardGate(
    "gate-q-65", "Minimum avg quality ≥ 0.65 (primary tasks)", "avg_quality_score", "gte", 0.65
)
GATE_MIN_PASS_RATE_60 = HardGate(
    "gate-pr-60", "Pass rate ≥ 60 %", "pass_rate", "gte", 0.60
)
GATE_MIN_PASS_RATE_75 = HardGate(
    "gate-pr-75", "Pass rate ≥ 75 % (critical tasks)", "pass_rate", "gte", 0.75
)
GATE_MAX_COST_001 = HardGate(
    "gate-cost-001", "Avg cost per request ≤ $0.001", "avg_cost_per_request_usd", "lte", 0.001
)
GATE_MAX_COST_005 = HardGate(
    "gate-cost-005", "Avg cost per request ≤ $0.005", "avg_cost_per_request_usd", "lte", 0.005
)
GATE_MAX_LATENCY_P95_10S = HardGate(
    "gate-lat-p95-10s", "p95 latency ≤ 10 000 ms", "p95_latency_ms", "lte", 10_000.0
)
GATE_MAX_LATENCY_P95_5S = HardGate(
    "gate-lat-p95-5s", "p95 latency ≤ 5 000 ms (routing tasks)", "p95_latency_ms", "lte", 5_000.0
)


# ──────────────────────────────────────────────────────────────
# Task-class policy
# ──────────────────────────────────────────────────────────────

@dataclass
class TaskClassPolicy:
    """
    Governance rules for a single task type / class.
    """
    task_type: TaskType
    description: str

    # Minimum recommendation class required for production use.
    # "primary" → model must be classified PRIMARY
    # "allowed" → PRIMARY or ALLOWED
    # "fallback_only" → any non-deprecated model is acceptable
    min_production_class: ModelRecommendationClass

    # Hard gates that must pass
    hard_gates: List[HardGate] = field(default_factory=list)

    # Models explicitly blocked (regardless of scores)
    blocked_models: Set[str] = field(default_factory=set)

    # Models exempt from cost gates (e.g., free-tier)
    cost_gate_exempt_models: Set[str] = field(default_factory=set)

    # Notes for human reviewers
    notes: str = ""

    def is_approved_for_production(
        self,
        recommendation: ModelRecommendation,
        raw_metrics: Dict[str, float],
    ) -> tuple[bool, List[str]]:
        """
        Check whether a model recommendation passes all gates.

        Args:
            recommendation: The ModelRecommendation to evaluate.
            raw_metrics:    Dict of metric_name → value from TaskResult.

        Returns:
            (approved: bool, reasons: List[str])
        """
        reasons: List[str] = []

        # Blocked list
        if recommendation.model in self.blocked_models:
            reasons.append(f"Model '{recommendation.model}' is explicitly blocked for {self.task_type.value}.")
            return False, reasons

        # Recommendation class gate
        class_order = [
            ModelRecommendationClass.PRIMARY,
            ModelRecommendationClass.ALLOWED,
            ModelRecommendationClass.FALLBACK_ONLY,
            ModelRecommendationClass.DEPRECATED,
        ]
        required_idx = class_order.index(self.min_production_class)
        actual_idx = class_order.index(recommendation.recommendation_class)
        if actual_idx > required_idx:
            reasons.append(
                f"Recommendation class '{recommendation.recommendation_class.value}' "
                f"does not meet minimum '{self.min_production_class.value}' for {self.task_type.value}."
            )
            return False, reasons

        # Hard gates
        for gate in self.hard_gates:
            # Skip cost gates for exempt models
            if "cost" in gate.metric and recommendation.model in self.cost_gate_exempt_models:
                continue
            metric_value = raw_metrics.get(gate.metric)
            if metric_value is None:
                reasons.append(f"Gate '{gate.gate_id}': metric '{gate.metric}' not available.")
                if gate.blocking:
                    return False, reasons
                continue
            if not gate.evaluate(metric_value):
                reasons.append(
                    f"Gate '{gate.gate_id}' FAILED: {gate.metric}={metric_value} "
                    f"must be {gate.operator} {gate.threshold}."
                )
                if gate.blocking:
                    return False, reasons

        if reasons:
            return False, reasons
        return True, ["All gates passed."]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_type": self.task_type.value,
            "description": self.description,
            "min_production_class": self.min_production_class.value,
            "hard_gates": [g.to_dict() for g in self.hard_gates],
            "blocked_models": list(self.blocked_models),
            "cost_gate_exempt_models": list(self.cost_gate_exempt_models),
            "notes": self.notes,
        }


# ──────────────────────────────────────────────────────────────
# Default policy registry
# ──────────────────────────────────────────────────────────────

FREE_TIER_MODELS: Set[str] = {
    "qwen3-coder",
    "poolside-laguna-m1",
    "nemotron-3-super-120b",
    "nemotron-3-nano-30b",
    "gpt-oss-120b",
    "gpt-oss-20b",
    "glm-4.5-air",
    "liquid-lfm-2.5-1.2b",
    "qwen3-next-80b",
    "auto",
}

DEFAULT_POLICIES: Dict[str, TaskClassPolicy] = {
    TaskType.CODE_GENERATION.value: TaskClassPolicy(
        task_type=TaskType.CODE_GENERATION,
        description="Code generation tasks require high functional correctness.",
        min_production_class=ModelRecommendationClass.ALLOWED,
        hard_gates=[GATE_MIN_QUALITY_65, GATE_MIN_PASS_RATE_60, GATE_MAX_LATENCY_P95_10S],
        cost_gate_exempt_models=FREE_TIER_MODELS,
        notes="Priority: syntax + functional correctness over cost.",
    ),
    TaskType.ANALYSIS.value: TaskClassPolicy(
        task_type=TaskType.ANALYSIS,
        description="Analysis tasks require high accuracy and coverage.",
        min_production_class=ModelRecommendationClass.ALLOWED,
        hard_gates=[GATE_MIN_QUALITY_65, GATE_MIN_PASS_RATE_60, GATE_MAX_LATENCY_P95_10S],
        cost_gate_exempt_models=FREE_TIER_MODELS,
    ),
    TaskType.PLANNING.value: TaskClassPolicy(
        task_type=TaskType.PLANNING,
        description="Planning tasks are high-risk; strict quality gate.",
        min_production_class=ModelRecommendationClass.PRIMARY,
        hard_gates=[GATE_MIN_QUALITY_65, GATE_MIN_PASS_RATE_75, GATE_MAX_COST_005, GATE_MAX_LATENCY_P95_10S],
        cost_gate_exempt_models=FREE_TIER_MODELS,
        notes="Fallback-only models must not be used for planning in production.",
    ),
    TaskType.TOOL_ROUTING.value: TaskClassPolicy(
        task_type=TaskType.TOOL_ROUTING,
        description="Routing requires speed and accuracy; low latency mandatory.",
        min_production_class=ModelRecommendationClass.ALLOWED,
        hard_gates=[GATE_MIN_QUALITY_50, GATE_MIN_PASS_RATE_60, GATE_MAX_LATENCY_P95_5S],
        cost_gate_exempt_models=FREE_TIER_MODELS,
        notes="p95 latency ≤ 5 s is a non-negotiable hard gate for routing.",
    ),
    TaskType.SUMMARIZATION.value: TaskClassPolicy(
        task_type=TaskType.SUMMARIZATION,
        description="Summarization tasks require coverage and accuracy.",
        min_production_class=ModelRecommendationClass.ALLOWED,
        hard_gates=[GATE_MIN_QUALITY_50, GATE_MIN_PASS_RATE_60, GATE_MAX_LATENCY_P95_10S],
        cost_gate_exempt_models=FREE_TIER_MODELS,
    ),
    TaskType.CLASSIFICATION.value: TaskClassPolicy(
        task_type=TaskType.CLASSIFICATION,
        description="Classification tasks need label accuracy and speed.",
        min_production_class=ModelRecommendationClass.ALLOWED,
        hard_gates=[GATE_MIN_QUALITY_65, GATE_MAX_LATENCY_P95_5S],
        cost_gate_exempt_models=FREE_TIER_MODELS,
    ),
    TaskType.REASONING.value: TaskClassPolicy(
        task_type=TaskType.REASONING,
        description="Reasoning tasks require logical correctness.",
        min_production_class=ModelRecommendationClass.ALLOWED,
        hard_gates=[GATE_MIN_QUALITY_65, GATE_MIN_PASS_RATE_60, GATE_MAX_LATENCY_P95_10S],
        cost_gate_exempt_models=FREE_TIER_MODELS,
    ),
}


# ──────────────────────────────────────────────────────────────
# EvaluationPolicy
# ──────────────────────────────────────────────────────────────

class EvaluationPolicy:
    """
    Central governance object for model approval decisions.

    Usage:
        policy = EvaluationPolicy()
        approved, reasons = policy.approve(recommendation, task_type, raw_metrics)
    """

    def __init__(
        self,
        policies: Optional[Dict[str, TaskClassPolicy]] = None,
        thresholds: Optional[RecommendationThresholds] = None,
    ):
        self.policies = policies or DEFAULT_POLICIES
        self.thresholds = thresholds or RecommendationThresholds()

    def get_policy(self, task_type: TaskType) -> Optional[TaskClassPolicy]:
        return self.policies.get(task_type.value)

    def approve(
        self,
        recommendation: ModelRecommendation,
        task_type: TaskType,
        raw_metrics: Dict[str, float],
    ) -> tuple[bool, List[str]]:
        """
        Evaluate whether a model recommendation is approved for production.

        Args:
            recommendation: ModelRecommendation to check.
            task_type:      The task type for which approval is requested.
            raw_metrics:    Dict of metric_name → observed value.

        Returns:
            (approved, reasons): bool + list of human-readable explanations.
        """
        policy = self.get_policy(task_type)
        if policy is None:
            return True, [f"No policy defined for task type '{task_type.value}'; auto-approved."]
        return policy.is_approved_for_production(recommendation, raw_metrics)

    def generate_approval_matrix(
        self,
        report: RecommendationReport,
        raw_metrics_by_task_model: Dict[str, Dict[str, Dict[str, float]]],
    ) -> Dict[str, Any]:
        """
        Build a machine-readable approval matrix for all models and task types.

        Args:
            report: A RecommendationReport from the scoring layer.
            raw_metrics_by_task_model:
                Nested dict: task_type.value → model → metric_name → value.

        Returns:
            Dict with structure: task_type → model → {approved, reasons, rec_class}.
        """
        matrix: Dict[str, Any] = {}
        for task_key, recs in report.recommendations_by_task.items():
            task_type = TaskType(task_key)
            matrix[task_key] = {}
            for rec in recs:
                metrics = (
                    raw_metrics_by_task_model
                    .get(task_key, {})
                    .get(rec.model, {})
                )
                approved, reasons = self.approve(rec, task_type, metrics)
                matrix[task_key][rec.model] = {
                    "approved": approved,
                    "recommendation_class": rec.recommendation_class.value,
                    "composite_score": rec.composite_score,
                    "reasons": reasons,
                }
        return matrix

    def to_dict(self) -> Dict[str, Any]:
        return {
            "policies": {k: v.to_dict() for k, v in self.policies.items()},
            "thresholds": self.thresholds.to_dict(),
        }
