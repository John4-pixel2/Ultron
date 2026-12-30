"""
Token Efficiency Metrics – Phase 2

Measures how efficiently a model uses tokens relative to the value
it delivers: tokens per successfully completed task, and output value
per 1 000 tokens emitted.
"""

from __future__ import annotations

from typing import Dict, Sequence

from evaluation_framework.metrics.schemas import (
    EvaluationResponse,
    EvaluationStatus,
)


# ──────────────────────────────────────────────────────────────
# Aggregate helpers
# ──────────────────────────────────────────────────────────────

def compute_token_stats(
    responses: Sequence[EvaluationResponse],
) -> Dict[str, float]:
    """
    Aggregate token usage and efficiency statistics.

    Returns:
        total_input_tokens, total_output_tokens, total_tokens,
        avg_tokens_per_request, tokens_per_successful_task,
        output_value_per_1k_tokens.
    """
    completed = [
        r for r in responses if r.status == EvaluationStatus.COMPLETED
    ]
    n = len(completed)

    total_input = sum(r.tokens.input_tokens for r in completed)
    total_output = sum(r.tokens.output_tokens for r in completed)
    total_tokens = sum(r.tokens.total_tokens for r in completed)
    if total_tokens == 0:
        total_tokens = total_input + total_output

    successful = [r for r in completed if r.quality.task_success]
    n_success = len(successful)

    avg_tokens = total_tokens / n if n else 0.0

    # Tokens per successful task: lower is more efficient
    tokens_per_task = total_tokens / n_success if n_success else float("inf")

    # Output value per 1k output tokens:
    # = (number of successful tasks / total output tokens) * 1000
    # Represents "value density" of the model's output tokens.
    if total_output > 0:
        output_value_per_1k = (n_success / total_output) * 1000.0
    else:
        output_value_per_1k = 0.0

    return {
        "total_input_tokens": total_input,
        "total_output_tokens": total_output,
        "total_tokens": total_tokens,
        "avg_tokens_per_request": round(avg_tokens, 1),
        "tokens_per_successful_task": round(tokens_per_task, 1),
        "output_value_per_1k_tokens": round(output_value_per_1k, 4),
        "successful_tasks": n_success,
        "sample_count": n,
    }


# ──────────────────────────────────────────────────────────────
# Token efficiency score for scorecard
# ──────────────────────────────────────────────────────────────

def token_efficiency_score(
    tokens_per_successful_task: float,
    output_value_per_1k_tokens: float,
    target_tokens_per_task: float = 2000.0,
    max_tokens_per_task: float = 20_000.0,
) -> float:
    """
    Combine tokens-per-task and output-value density into a single 0–1 score.

    High score = model delivers results with fewer tokens.

    Args:
        tokens_per_successful_task: Average tokens consumed per success.
        output_value_per_1k_tokens: Successful tasks per 1k output tokens.
        target_tokens_per_task:     "Good" threshold (default 2 000 tokens).
        max_tokens_per_task:        Ceiling above which score for this metric = 0.

    Returns:
        0.0 – 1.0 efficiency score.
    """
    # Tokens-per-task component (0.6 weight)
    if tokens_per_successful_task <= 0 or tokens_per_successful_task == float("inf"):
        tpt_score = 0.0
    elif tokens_per_successful_task <= target_tokens_per_task:
        tpt_score = 1.0
    elif tokens_per_successful_task >= max_tokens_per_task:
        tpt_score = 0.0
    else:
        tpt_score = max(
            0.0,
            1.0
            - (tokens_per_successful_task - target_tokens_per_task)
            / (max_tokens_per_task - target_tokens_per_task),
        )

    # Output-value density component (0.4 weight)
    # output_value_per_1k of ≥ 1.0 (1 success per 1 000 output tokens) is excellent
    ovd_score = min(1.0, output_value_per_1k_tokens) if output_value_per_1k_tokens > 0 else 0.0

    return round(0.6 * tpt_score + 0.4 * ovd_score, 4)
