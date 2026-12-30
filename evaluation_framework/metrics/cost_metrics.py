"""
Cost Metrics – Phase 2

Computes per-request and aggregate costs, input/output breakdowns,
fallback penalties, and a normalised cost score for scoring.
"""

from __future__ import annotations

from typing import Dict, Optional, Sequence

from evaluation_framework.metrics.schemas import (
    CostRecord,
    EvaluationResponse,
    EvaluationStatus,
    TokenUsage,
)

# Penalty applied when a fallback model is used instead of the primary.
DEFAULT_FALLBACK_PENALTY_USD = 0.0005


# ──────────────────────────────────────────────────────────────
# Single-request cost computation
# ──────────────────────────────────────────────────────────────

def compute_cost_record(
    tokens: TokenUsage,
    input_cost_per_1k: float,
    output_cost_per_1k: float,
    is_fallback: bool = False,
    fallback_penalty_usd: float = DEFAULT_FALLBACK_PENALTY_USD,
) -> CostRecord:
    """
    Compute the cost breakdown for a single model call.

    Args:
        tokens: Token usage for the call.
        input_cost_per_1k: Provider's input token rate (USD per 1 000 tokens).
        output_cost_per_1k: Provider's output token rate (USD per 1 000 tokens).
        is_fallback: Whether the model was used as a fallback.
        fallback_penalty_usd: Penalty fee added when using a fallback model.

    Returns:
        Populated CostRecord with totals computed.
    """
    input_cost = (tokens.input_tokens / 1_000.0) * input_cost_per_1k
    output_cost = (tokens.output_tokens / 1_000.0) * output_cost_per_1k
    penalty = fallback_penalty_usd if is_fallback else 0.0

    record = CostRecord(
        input_cost_usd=round(input_cost, 8),
        output_cost_usd=round(output_cost, 8),
        fallback_penalty_usd=round(penalty, 8),
        is_fallback=is_fallback,
    )
    record.compute_total()
    return record


def estimate_cost(
    input_tokens: int,
    output_tokens: int,
    input_cost_per_1k: float,
    output_cost_per_1k: float,
) -> float:
    """Quick estimate of total cost without building a full CostRecord."""
    return round(
        (input_tokens / 1_000.0) * input_cost_per_1k
        + (output_tokens / 1_000.0) * output_cost_per_1k,
        8,
    )


# ──────────────────────────────────────────────────────────────
# Aggregate cost stats across multiple responses
# ──────────────────────────────────────────────────────────────

def compute_cost_stats(
    responses: Sequence[EvaluationResponse],
) -> Dict[str, float]:
    """
    Aggregate cost metrics across a collection of EvaluationResponse objects.

    Returns:
        total_cost_usd, avg_cost_per_request_usd, total_input_cost_usd,
        total_output_cost_usd, total_fallback_penalty_usd,
        fallback_request_count.
    """
    completed = [
        r for r in responses if r.status == EvaluationStatus.COMPLETED
    ]
    n = len(completed)

    total_input = sum(r.cost.input_cost_usd for r in completed)
    total_output = sum(r.cost.output_cost_usd for r in completed)
    total_penalty = sum(r.cost.fallback_penalty_usd for r in completed)
    total_cost = sum(r.cost.total_cost_usd for r in completed)
    fallback_count = sum(1 for r in completed if r.cost.is_fallback)

    avg_cost = total_cost / n if n else 0.0

    return {
        "total_cost_usd": round(total_cost, 8),
        "avg_cost_per_request_usd": round(avg_cost, 8),
        "total_input_cost_usd": round(total_input, 8),
        "total_output_cost_usd": round(total_output, 8),
        "total_fallback_penalty_usd": round(total_penalty, 8),
        "fallback_request_count": fallback_count,
        "sample_count": n,
    }


# ──────────────────────────────────────────────────────────────
# Cost score for scorecard
# ──────────────────────────────────────────────────────────────

def cost_score(
    avg_cost_per_request_usd: float,
    free_threshold_usd: float = 0.0,
    cheap_threshold_usd: float = 0.001,
    expensive_threshold_usd: float = 0.01,
) -> float:
    """
    Convert average cost into a 0–1 score (higher = cheaper / better).

    Bands:
    - ≤ free_threshold   → 1.0 (free model)
    - ≤ cheap_threshold  → 0.8
    - ≤ expensive_threshold → linear decay from 0.8 to 0.2
    - > expensive_threshold → 0.0

    Args:
        avg_cost_per_request_usd: Mean cost in USD per request.
        free_threshold_usd:       Maximum cost still considered "free".
        cheap_threshold_usd:      Boundary between cheap and moderate cost.
        expensive_threshold_usd:  Ceiling above which score is minimal.

    Returns:
        0.0 – 1.0 cost score.
    """
    c = avg_cost_per_request_usd
    if c <= free_threshold_usd:
        return 1.0
    if c <= cheap_threshold_usd:
        return 0.8
    if c <= expensive_threshold_usd:
        ratio = (c - cheap_threshold_usd) / (expensive_threshold_usd - cheap_threshold_usd)
        return round(max(0.2, 0.8 - 0.6 * ratio), 4)
    return 0.0


def fallback_penalty_score(
    fallback_request_count: int,
    sample_count: int,
) -> float:
    """
    Score penalizing high fallback rates (0 = all fallbacks, 1 = no fallbacks).
    """
    if sample_count == 0:
        return 1.0
    fallback_rate = fallback_request_count / sample_count
    return round(max(0.0, 1.0 - fallback_rate), 4)
