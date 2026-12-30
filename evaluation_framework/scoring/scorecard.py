"""
Scorecard – Phase 2

Produces model-level scorecards that rank models across task types using
weighted sub-scores derived from quality, cost, latency, and token-efficiency
metrics.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence

from evaluation_framework.metrics.cost_metrics import cost_score, fallback_penalty_score
from evaluation_framework.metrics.latency_metrics import latency_score, retry_penalty_score
from evaluation_framework.metrics.schemas import (
    EvaluationResponse,
    EvaluationStatus,
    TaskResult,
    TaskType,
)
from evaluation_framework.metrics.token_efficiency import token_efficiency_score
from evaluation_framework.scoring.weighting import WeightConfig


# ──────────────────────────────────────────────────────────────
# Dimension score helpers
# ──────────────────────────────────────────────────────────────

def _dimension_scores(
    result: TaskResult,
    weight_config: WeightConfig,
) -> Dict[str, float]:
    """
    Compute the four dimension scores for a TaskResult.

    Returns:
        Dict with keys quality, cost, latency, token_efficiency (all 0–1).
    """
    # Quality
    q = result.avg_quality_score

    # Cost: blend avg_cost_per_request with fallback penalty
    c_raw = cost_score(result.avg_cost_per_request_usd)
    c_fallback = fallback_penalty_score(
        fallback_request_count=int(result.total_fallback_penalty_usd > 0),
        sample_count=result.sample_count,
    )
    c = round(0.8 * c_raw + 0.2 * c_fallback, 4)

    # Latency: blend avg + p95 score with retry penalty
    l_raw = latency_score(
        avg_latency_ms=result.avg_latency_ms,
        p95_latency_ms=result.p95_latency_ms,
    )
    l_retry = retry_penalty_score(result.total_retries, result.sample_count)
    l = round(0.75 * l_raw + 0.25 * l_retry, 4)

    # Token efficiency
    te = token_efficiency_score(
        tokens_per_successful_task=result.tokens_per_successful_task,
        output_value_per_1k_tokens=(
            result.successful_samples / result.total_output_tokens * 1000.0
            if result.total_output_tokens > 0
            else 0.0
        ),
    )

    return {"quality": q, "cost": c, "latency": l, "token_efficiency": te}


# ──────────────────────────────────────────────────────────────
# ModelScoreEntry
# ──────────────────────────────────────────────────────────────

@dataclass
class ModelScoreEntry:
    """Score for a single model on a single task type."""
    model: str
    provider: str
    task_type: TaskType
    benchmark_suite: str
    sample_count: int

    # Dimension scores (0–1)
    quality_score: float = 0.0
    cost_score: float = 0.0
    latency_score: float = 0.0
    token_efficiency_score: float = 0.0

    # Composite
    composite_score: float = 0.0
    rank: int = 0

    # Raw metric references
    avg_quality: float = 0.0
    pass_rate: float = 0.0
    avg_latency_ms: float = 0.0
    p95_latency_ms: float = 0.0
    avg_cost_usd: float = 0.0
    tokens_per_task: float = 0.0

    weight_config: Optional[WeightConfig] = field(default=None, repr=False)
    disqualified: bool = False
    disqualification_reason: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "model": self.model,
            "provider": self.provider,
            "task_type": self.task_type.value,
            "benchmark_suite": self.benchmark_suite,
            "sample_count": self.sample_count,
            "composite_score": round(self.composite_score, 4),
            "rank": self.rank,
            "dimension_scores": {
                "quality": round(self.quality_score, 4),
                "cost": round(self.cost_score, 4),
                "latency": round(self.latency_score, 4),
                "token_efficiency": round(self.token_efficiency_score, 4),
            },
            "raw_metrics": {
                "avg_quality": round(self.avg_quality, 4),
                "pass_rate": round(self.pass_rate, 4),
                "avg_latency_ms": round(self.avg_latency_ms, 2),
                "p95_latency_ms": round(self.p95_latency_ms, 2),
                "avg_cost_usd": round(self.avg_cost_usd, 8),
                "tokens_per_task": round(self.tokens_per_task, 1),
            },
            "weights_used": self.weight_config.to_dict() if self.weight_config else None,
            "disqualified": self.disqualified,
            "disqualification_reason": self.disqualification_reason,
        }


# ──────────────────────────────────────────────────────────────
# Scorecard (ranking across models for one task type)
# ──────────────────────────────────────────────────────────────

@dataclass
class Scorecard:
    """
    Ranking of models for a specific task type and benchmark suite.

    Produced by `build_scorecard()`. Contains ranked ModelScoreEntry objects
    and the weights used.
    """
    task_type: TaskType
    benchmark_suite: str
    entries: List[ModelScoreEntry] = field(default_factory=list)
    weight_config: Optional[WeightConfig] = None

    @property
    def winner(self) -> Optional[ModelScoreEntry]:
        qualified = [e for e in self.entries if not e.disqualified]
        return qualified[0] if qualified else None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_type": self.task_type.value,
            "benchmark_suite": self.benchmark_suite,
            "weights_used": self.weight_config.to_dict() if self.weight_config else None,
            "rankings": [e.to_dict() for e in self.entries],
            "winner": self.winner.model if self.winner else None,
        }

    def summary(self) -> str:
        lines = [
            f"Scorecard: {self.task_type.value} | Suite: {self.benchmark_suite}",
            f"{'Rank':<6}{'Model':<35}{'Composite':>10}{'Quality':>10}{'Cost':>8}{'Latency':>10}{'DisQ':<6}",
            "-" * 85,
        ]
        for e in self.entries:
            disq = "YES" if e.disqualified else ""
            lines.append(
                f"{e.rank:<6}{e.model:<35}{e.composite_score:>10.4f}"
                f"{e.quality_score:>10.4f}{e.cost_score:>8.4f}{e.latency_score:>10.4f}{disq:<6}"
            )
        if self.winner:
            lines.append(f"\nWinner: {self.winner.model} (composite={self.winner.composite_score:.4f})")
        return "\n".join(lines)


# ──────────────────────────────────────────────────────────────
# Factory function
# ──────────────────────────────────────────────────────────────

def build_scorecard(
    results: Sequence[TaskResult],
    weight_config: Optional[WeightConfig] = None,
    min_quality_gate: float = 0.50,
    max_cost_gate_usd: float = 0.05,
) -> Scorecard:
    """
    Build a ranked Scorecard from a list of TaskResult objects.

    All results must belong to the same task_type and benchmark_suite.

    Args:
        results:           TaskResult objects (one per model).
        weight_config:     Override weights; defaults to task-type weights.
        min_quality_gate:  Hard gate: models below this avg_quality_score
                           are disqualified (listed last, rank unchanged).
        max_cost_gate_usd: Hard gate: models above this avg cost per request
                           are disqualified.

    Returns:
        A fully ranked Scorecard.
    """
    if not results:
        raise ValueError("Cannot build a scorecard with no TaskResult objects.")

    task_type = results[0].task_type
    benchmark_suite = results[0].benchmark_suite

    if weight_config is None:
        weight_config = WeightConfig.for_task_type(task_type)

    entries: List[ModelScoreEntry] = []

    for result in results:
        dim = _dimension_scores(result, weight_config)
        composite = weight_config.compute_weighted_score(
            quality=dim["quality"],
            cost=dim["cost"],
            latency=dim["latency"],
            token_efficiency=dim["token_efficiency"],
        )

        entry = ModelScoreEntry(
            model=result.model,
            provider=result.provider,
            task_type=task_type,
            benchmark_suite=benchmark_suite,
            sample_count=result.sample_count,
            quality_score=dim["quality"],
            cost_score=dim["cost"],
            latency_score=dim["latency"],
            token_efficiency_score=dim["token_efficiency"],
            composite_score=composite,
            avg_quality=result.avg_quality_score,
            pass_rate=result.pass_rate,
            avg_latency_ms=result.avg_latency_ms,
            p95_latency_ms=result.p95_latency_ms,
            avg_cost_usd=result.avg_cost_per_request_usd,
            tokens_per_task=result.tokens_per_successful_task,
            weight_config=weight_config,
        )

        # Apply hard gates
        if result.avg_quality_score < min_quality_gate:
            entry.disqualified = True
            entry.disqualification_reason = (
                f"avg_quality_score {result.avg_quality_score:.4f} < gate {min_quality_gate}"
            )
        elif result.avg_cost_per_request_usd > max_cost_gate_usd:
            entry.disqualified = True
            entry.disqualification_reason = (
                f"avg_cost_per_request_usd {result.avg_cost_per_request_usd:.6f} "
                f"> gate {max_cost_gate_usd}"
            )

        entries.append(entry)

    # Sort: qualified first (by composite desc), disqualified last (by composite desc)
    qualified = sorted(
        [e for e in entries if not e.disqualified],
        key=lambda e: e.composite_score,
        reverse=True,
    )
    disqualified = sorted(
        [e for e in entries if e.disqualified],
        key=lambda e: e.composite_score,
        reverse=True,
    )
    ranked = qualified + disqualified
    for i, entry in enumerate(ranked, start=1):
        entry.rank = i

    return Scorecard(
        task_type=task_type,
        benchmark_suite=benchmark_suite,
        entries=ranked,
        weight_config=weight_config,
    )


def build_multi_task_scorecards(
    all_results: Sequence[TaskResult],
    weight_config: Optional[WeightConfig] = None,
    min_quality_gate: float = 0.50,
    max_cost_gate_usd: float = 0.05,
) -> Dict[str, Scorecard]:
    """
    Partition results by task_type, build a Scorecard per task type,
    and return a dict keyed by task_type.value.
    """
    by_task: Dict[str, List[TaskResult]] = {}
    for r in all_results:
        key = r.task_type.value
        by_task.setdefault(key, []).append(r)

    scorecards: Dict[str, Scorecard] = {}
    for task_key, group in by_task.items():
        task_type = TaskType(task_key)
        cfg = weight_config or WeightConfig.for_task_type(task_type)
        scorecards[task_key] = build_scorecard(
            group, cfg, min_quality_gate, max_cost_gate_usd
        )
    return scorecards
