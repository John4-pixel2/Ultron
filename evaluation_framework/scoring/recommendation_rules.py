"""
Recommendation Rules – Phase 2

Classifies models into recommendation classes (primary, allowed,
fallback_only, deprecated) based on scored Scorecard entries and
configurable hard-gate thresholds.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence

from evaluation_framework.metrics.schemas import ModelRecommendationClass, TaskType
from evaluation_framework.scoring.scorecard import ModelScoreEntry, Scorecard


# ──────────────────────────────────────────────────────────────
# Thresholds (can be overridden via RecommendationPolicy)
# ──────────────────────────────────────────────────────────────

@dataclass
class RecommendationThresholds:
    """Hard and soft gates used to assign recommendation classes."""

    # PRIMARY: high composite + high quality + not disqualified
    primary_min_composite: float = 0.72
    primary_min_quality: float = 0.70
    primary_min_pass_rate: float = 0.75

    # ALLOWED: meets baseline quality; not quite primary
    allowed_min_composite: float = 0.55
    allowed_min_quality: float = 0.60
    allowed_min_pass_rate: float = 0.60

    # FALLBACK_ONLY: low quality or cost, but not zero
    fallback_min_quality: float = 0.40

    # DEPRECATED: below fallback floor or explicitly disqualified by hard gate
    # (anything below fallback_min_quality → deprecated)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "primary_min_composite": self.primary_min_composite,
            "primary_min_quality": self.primary_min_quality,
            "primary_min_pass_rate": self.primary_min_pass_rate,
            "allowed_min_composite": self.allowed_min_composite,
            "allowed_min_quality": self.allowed_min_quality,
            "allowed_min_pass_rate": self.allowed_min_pass_rate,
            "fallback_min_quality": self.fallback_min_quality,
        }


DEFAULT_THRESHOLDS = RecommendationThresholds()


# ──────────────────────────────────────────────────────────────
# ModelRecommendation
# ──────────────────────────────────────────────────────────────

@dataclass
class ModelRecommendation:
    """A single model recommendation for a specific task type."""
    model: str
    provider: str
    task_type: TaskType
    recommendation_class: ModelRecommendationClass
    composite_score: float
    rank: int
    reason: str
    disqualified: bool = False
    disqualification_reason: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "model": self.model,
            "provider": self.provider,
            "task_type": self.task_type.value,
            "recommendation_class": self.recommendation_class.value,
            "composite_score": round(self.composite_score, 4),
            "rank": self.rank,
            "reason": self.reason,
            "disqualified": self.disqualified,
            "disqualification_reason": self.disqualification_reason,
        }


# ──────────────────────────────────────────────────────────────
# Core classification logic
# ──────────────────────────────────────────────────────────────

def classify_entry(
    entry: ModelScoreEntry,
    thresholds: RecommendationThresholds = DEFAULT_THRESHOLDS,
) -> ModelRecommendation:
    """
    Assign a recommendation class to a single ModelScoreEntry.

    Classification order (strict):
    1. Disqualified by hard gate → DEPRECATED
    2. Composite + quality + pass_rate ≥ primary thresholds → PRIMARY
    3. Composite + quality + pass_rate ≥ allowed thresholds → ALLOWED
    4. Quality ≥ fallback_min_quality → FALLBACK_ONLY
    5. Below all thresholds → DEPRECATED
    """
    if entry.disqualified:
        return ModelRecommendation(
            model=entry.model,
            provider=entry.provider,
            task_type=entry.task_type,
            recommendation_class=ModelRecommendationClass.DEPRECATED,
            composite_score=entry.composite_score,
            rank=entry.rank,
            reason=f"Hard gate disqualification: {entry.disqualification_reason}",
            disqualified=True,
            disqualification_reason=entry.disqualification_reason,
        )

    q = entry.avg_quality
    p = entry.pass_rate
    c = entry.composite_score

    if (
        c >= thresholds.primary_min_composite
        and q >= thresholds.primary_min_quality
        and p >= thresholds.primary_min_pass_rate
    ):
        rec_class = ModelRecommendationClass.PRIMARY
        reason = (
            f"Meets primary thresholds: composite={c:.4f} ≥ {thresholds.primary_min_composite}, "
            f"quality={q:.4f} ≥ {thresholds.primary_min_quality}, "
            f"pass_rate={p:.4f} ≥ {thresholds.primary_min_pass_rate}"
        )
    elif (
        c >= thresholds.allowed_min_composite
        and q >= thresholds.allowed_min_quality
        and p >= thresholds.allowed_min_pass_rate
    ):
        rec_class = ModelRecommendationClass.ALLOWED
        reason = (
            f"Meets allowed thresholds: composite={c:.4f} ≥ {thresholds.allowed_min_composite}, "
            f"quality={q:.4f} ≥ {thresholds.allowed_min_quality}, "
            f"pass_rate={p:.4f} ≥ {thresholds.allowed_min_pass_rate}"
        )
    elif q >= thresholds.fallback_min_quality:
        rec_class = ModelRecommendationClass.FALLBACK_ONLY
        reason = (
            f"Quality {q:.4f} ≥ fallback floor {thresholds.fallback_min_quality} "
            f"but below allowed thresholds (composite={c:.4f})"
        )
    else:
        rec_class = ModelRecommendationClass.DEPRECATED
        reason = (
            f"Below all thresholds: quality={q:.4f} < fallback floor {thresholds.fallback_min_quality}"
        )

    return ModelRecommendation(
        model=entry.model,
        provider=entry.provider,
        task_type=entry.task_type,
        recommendation_class=rec_class,
        composite_score=c,
        rank=entry.rank,
        reason=reason,
    )


def apply_recommendations(
    scorecard: Scorecard,
    thresholds: RecommendationThresholds = DEFAULT_THRESHOLDS,
) -> List[ModelRecommendation]:
    """
    Classify all entries in a Scorecard and return a recommendation list
    sorted by rank (ascending).
    """
    return [
        classify_entry(entry, thresholds)
        for entry in sorted(scorecard.entries, key=lambda e: e.rank)
    ]


# ──────────────────────────────────────────────────────────────
# Cross-task recommendation summary
# ──────────────────────────────────────────────────────────────

@dataclass
class RecommendationReport:
    """Aggregated recommendations across all task types."""
    recommendations_by_task: Dict[str, List[ModelRecommendation]] = field(default_factory=dict)
    thresholds: RecommendationThresholds = field(default_factory=RecommendationThresholds)

    def primary_models_for(self, task_type: TaskType) -> List[str]:
        recs = self.recommendations_by_task.get(task_type.value, [])
        return [
            r.model for r in recs
            if r.recommendation_class == ModelRecommendationClass.PRIMARY
        ]

    def allowed_models_for(self, task_type: TaskType) -> List[str]:
        recs = self.recommendations_by_task.get(task_type.value, [])
        return [
            r.model for r in recs
            if r.recommendation_class in {
                ModelRecommendationClass.PRIMARY,
                ModelRecommendationClass.ALLOWED,
            }
        ]

    def fallback_models_for(self, task_type: TaskType) -> List[str]:
        recs = self.recommendations_by_task.get(task_type.value, [])
        return [
            r.model for r in recs
            if r.recommendation_class == ModelRecommendationClass.FALLBACK_ONLY
        ]

    def deprecated_models_for(self, task_type: TaskType) -> List[str]:
        recs = self.recommendations_by_task.get(task_type.value, [])
        return [
            r.model for r in recs
            if r.recommendation_class == ModelRecommendationClass.DEPRECATED
        ]

    def to_dict(self) -> Dict[str, Any]:
        return {
            task: [r.to_dict() for r in recs]
            for task, recs in self.recommendations_by_task.items()
        }

    def summary(self) -> str:
        lines = ["=== Recommendation Report ==="]
        for task, recs in self.recommendations_by_task.items():
            lines.append(f"\n[{task}]")
            for r in recs:
                lines.append(
                    f"  {r.rank}. {r.model:<35} {r.recommendation_class.value.upper():<15} "
                    f"composite={r.composite_score:.4f}"
                )
        return "\n".join(lines)


def build_recommendation_report(
    scorecards: Dict[str, Scorecard],
    thresholds: Optional[RecommendationThresholds] = None,
) -> RecommendationReport:
    """
    Build a cross-task-type RecommendationReport from a dict of Scorecards.

    Args:
        scorecards: Mapping from task_type.value → Scorecard.
        thresholds: Optional custom thresholds; defaults to DEFAULT_THRESHOLDS.

    Returns:
        RecommendationReport with all task types classified.
    """
    thresholds = thresholds or DEFAULT_THRESHOLDS
    report = RecommendationReport(thresholds=thresholds)
    for task_key, scorecard in scorecards.items():
        report.recommendations_by_task[task_key] = apply_recommendations(
            scorecard, thresholds
        )
    return report
