"""
Latency Metrics – Phase 2

Computes total latency, provider latency, retry stats, and percentile
(p50 / p95) distributions across EvaluationResponse collections.
"""

from __future__ import annotations

import statistics
from typing import Dict, List, Sequence

from evaluation_framework.metrics.schemas import (
    EvaluationResponse,
    EvaluationStatus,
    LatencyRecord,
)


# ──────────────────────────────────────────────────────────────
# Percentile helper
# ──────────────────────────────────────────────────────────────

def _percentile(data: List[float], pct: float) -> float:
    """
    Compute the p-th percentile of `data` (0 ≤ pct ≤ 100).
    Uses nearest-rank method; returns 0.0 for empty input.
    """
    if not data:
        return 0.0
    sorted_data = sorted(data)
    n = len(sorted_data)
    index = max(0, int(round(pct / 100.0 * n)) - 1)
    return sorted_data[index]


# ──────────────────────────────────────────────────────────────
# Single-response helpers
# ──────────────────────────────────────────────────────────────

def compute_latency_record(
    total_ms: float,
    provider_ms: float = 0.0,
    network_ms: float = 0.0,
    retry_count: int = 0,
    timed_out: bool = False,
) -> LatencyRecord:
    """Build a LatencyRecord from raw timing values."""
    return LatencyRecord(
        total_ms=round(total_ms, 2),
        provider_ms=round(provider_ms or total_ms, 2),
        network_ms=round(network_ms, 2),
        retry_count=retry_count,
        timed_out=timed_out,
    )


def adjusted_latency(record: LatencyRecord) -> float:
    """
    Return penalty-adjusted latency for scoring purposes.

    - Timed-out requests are assigned a 60-second penalty.
    - Each retry adds 500 ms to reflect real-world cost.
    """
    base = record.total_ms
    if record.timed_out:
        return 60_000.0
    return base + record.retry_count * 500.0


# ──────────────────────────────────────────────────────────────
# Aggregate across multiple responses
# ──────────────────────────────────────────────────────────────

def compute_latency_stats(
    responses: Sequence[EvaluationResponse],
) -> Dict[str, float]:
    """
    Compute aggregate latency statistics for a collection of responses.

    Returns:
        avg_latency_ms, p50_latency_ms, p95_latency_ms,
        avg_provider_ms, total_retries, timeout_count,
        adjusted_p95_ms (retry-penalised).
    """
    completed = [
        r for r in responses if r.status == EvaluationStatus.COMPLETED
    ]
    if not completed:
        return {
            "avg_latency_ms": 0.0,
            "p50_latency_ms": 0.0,
            "p95_latency_ms": 0.0,
            "avg_provider_ms": 0.0,
            "total_retries": 0,
            "timeout_count": 0,
            "adjusted_p95_ms": 0.0,
        }

    latencies = [r.latency.total_ms for r in completed]
    provider_latencies = [r.latency.provider_ms for r in completed]
    adjusted = [adjusted_latency(r.latency) for r in completed]

    avg_latency = statistics.mean(latencies) if latencies else 0.0
    avg_provider = statistics.mean(provider_latencies) if provider_latencies else 0.0

    return {
        "avg_latency_ms": round(avg_latency, 2),
        "p50_latency_ms": round(_percentile(latencies, 50), 2),
        "p95_latency_ms": round(_percentile(latencies, 95), 2),
        "avg_provider_ms": round(avg_provider, 2),
        "total_retries": sum(r.latency.retry_count for r in completed),
        "timeout_count": sum(1 for r in completed if r.latency.timed_out),
        "adjusted_p95_ms": round(_percentile(adjusted, 95), 2),
    }


def latency_score(
    avg_latency_ms: float,
    p95_latency_ms: float,
    target_avg_ms: float = 3000.0,
    target_p95_ms: float = 8000.0,
    max_ms: float = 30_000.0,
) -> float:
    """
    Convert latency numbers into a 0–1 score (higher = faster / better).

    Scoring function:
    - avg_latency below target_avg → contributes 0.6 of the score.
    - p95_latency below target_p95 → contributes 0.4 of the score.
    - Latencies above max_ms map to 0.

    Args:
        avg_latency_ms: Mean observed latency in ms.
        p95_latency_ms: 95th-percentile latency in ms.
        target_avg_ms:  "Good" average latency threshold (default 3 s).
        target_p95_ms:  "Good" p95 latency threshold (default 8 s).
        max_ms:         Ceiling beyond which score is 0 (default 30 s).

    Returns:
        0.0 – 1.0 quality score.
    """
    def _norm(value: float, target: float, max_val: float) -> float:
        if value <= 0:
            return 1.0
        if value >= max_val:
            return 0.0
        if value <= target:
            return 1.0
        return max(0.0, 1.0 - (value - target) / (max_val - target))

    avg_score = _norm(avg_latency_ms, target_avg_ms, max_ms)
    p95_score = _norm(p95_latency_ms, target_p95_ms, max_ms)
    return round(0.6 * avg_score + 0.4 * p95_score, 4)


def retry_penalty_score(total_retries: int, sample_count: int) -> float:
    """
    Penalize models with high retry rates.

    Score = 1.0 for 0 retries, degrades linearly to 0.0 at ≥1 retry/request.
    """
    if sample_count == 0:
        return 1.0
    retry_rate = total_retries / sample_count
    return round(max(0.0, 1.0 - retry_rate), 4)
