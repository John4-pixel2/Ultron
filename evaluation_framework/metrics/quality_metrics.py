"""
Quality Metrics – Phase 2

Computes task-success rates, pass/fail, judge scores, and per-criterion
quality scores from EvaluationResponse objects.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Sequence

from evaluation_framework.metrics.schemas import (
    EvaluationResponse,
    EvaluationStatus,
    QualityRecord,
    TaskResult,
    TaskType,
)

# ──────────────────────────────────────────────────────────────
# Default evaluation criteria per task type
# ──────────────────────────────────────────────────────────────

DEFAULT_CRITERIA: Dict[TaskType, Dict[str, float]] = {
    TaskType.CODE_GENERATION: {
        "syntax_correctness": 0.30,
        "functional_correctness": 0.40,
        "style_compliance": 0.15,
        "efficiency": 0.15,
    },
    TaskType.ANALYSIS: {
        "coverage": 0.40,
        "accuracy": 0.40,
        "clarity": 0.20,
    },
    TaskType.PLANNING: {
        "completeness": 0.35,
        "coherence": 0.35,
        "specificity": 0.30,
    },
    TaskType.TOOL_ROUTING: {
        "routing_accuracy": 0.60,
        "latency": 0.25,
        "confidence_calibration": 0.15,
    },
    TaskType.SUMMARIZATION: {
        "conciseness": 0.35,
        "coverage": 0.40,
        "accuracy": 0.25,
    },
    TaskType.CLASSIFICATION: {
        "label_accuracy": 0.70,
        "confidence_calibration": 0.30,
    },
    TaskType.VALIDATION: {
        "detection_rate": 0.50,
        "false_positive_rate": 0.30,
        "explanation_quality": 0.20,
    },
    TaskType.REASONING: {
        "logical_correctness": 0.50,
        "step_by_step_clarity": 0.30,
        "conclusion_accuracy": 0.20,
    },
    TaskType.DEBUGGING: {
        "root_cause_identification": 0.45,
        "fix_correctness": 0.40,
        "explanation_quality": 0.15,
    },
    TaskType.ORCHESTRATION: {
        "step_ordering": 0.40,
        "agent_selection": 0.40,
        "fallback_handling": 0.20,
    },
}

# Minimum quality threshold for task_success (weighted quality score)
TASK_SUCCESS_THRESHOLD = 0.65

# Minimum pass/fail threshold (strict binary – majority of criteria must score above this)
PASS_THRESHOLD = 0.60


# ──────────────────────────────────────────────────────────────
# Heuristic quality evaluators (for offline / judge-less scoring)
# ──────────────────────────────────────────────────────────────

def _score_syntax_correctness(output: str) -> float:
    """
    Heuristic: does the output contain a Python code block that passes ast.parse?
    Returns 1.0 if yes, 0.5 if code present but parse fails, 0.0 if no code.
    """
    import ast
    code_blocks = re.findall(r"```(?:python)?\n(.*?)```", output, re.DOTALL)
    if not code_blocks:
        # Try un-fenced code that at least looks like Python
        if "def " in output or "class " in output or "import " in output:
            code_blocks = [output]
        else:
            return 0.0
    for block in code_blocks:
        try:
            ast.parse(block)
            return 1.0
        except SyntaxError:
            return 0.5
    return 0.5


def _score_output_length(output: str, expected_min_words: int = 30) -> float:
    """Basic heuristic: outputs that are too short are penalized."""
    words = len(output.split())
    if words >= expected_min_words:
        return 1.0
    return round(words / expected_min_words, 2)


def _score_expected_match(output: str, expected: Optional[str]) -> float:
    """
    If an expected output is provided, score by token overlap (F1-style).
    Returns 0–1. Falls back to 0.5 when no expected output.
    """
    if not expected:
        return 0.5
    out_tokens = set(output.lower().split())
    exp_tokens = set(expected.lower().split())
    if not exp_tokens:
        return 0.5
    intersection = out_tokens & exp_tokens
    precision = len(intersection) / len(out_tokens) if out_tokens else 0
    recall = len(intersection) / len(exp_tokens)
    if precision + recall == 0:
        return 0.0
    f1 = 2 * precision * recall / (precision + recall)
    return round(f1, 4)


# ──────────────────────────────────────────────────────────────
# Public API
# ──────────────────────────────────────────────────────────────

def score_criterion(
    criterion: str,
    output: str,
    expected: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None,
) -> float:
    """
    Return a 0–1 score for a single evaluation criterion.

    Uses heuristics when no external judge is available. The caller can
    inject judge scores via `metadata["judge_scores"][criterion]`.
    """
    metadata = metadata or {}
    judge_scores: Dict[str, float] = metadata.get("judge_scores", {})

    if criterion in judge_scores:
        return max(0.0, min(1.0, float(judge_scores[criterion])))

    heuristic_map = {
        "syntax_correctness": lambda: _score_syntax_correctness(output),
        "functional_correctness": lambda: _score_expected_match(output, expected),
        "style_compliance": lambda: _score_output_length(output, 20),
        "efficiency": lambda: 0.8,  # conservative default when no runner
        "coverage": lambda: _score_output_length(output, 50),
        "accuracy": lambda: _score_expected_match(output, expected),
        "clarity": lambda: _score_output_length(output, 30),
        "completeness": lambda: _score_output_length(output, 80),
        "coherence": lambda: 0.75,
        "specificity": lambda: _score_output_length(output, 60),
        "routing_accuracy": lambda: _score_expected_match(output, expected),
        "latency": lambda: 0.8,
        "confidence_calibration": lambda: 0.7,
        "conciseness": lambda: (
            1.0 if 50 <= len(output.split()) <= 200 else 0.5
        ),
        "label_accuracy": lambda: _score_expected_match(output, expected),
        "detection_rate": lambda: _score_output_length(output, 20),
        "false_positive_rate": lambda: 0.8,
        "explanation_quality": lambda: _score_output_length(output, 30),
        "logical_correctness": lambda: _score_expected_match(output, expected),
        "step_by_step_clarity": lambda: _score_output_length(output, 50),
        "conclusion_accuracy": lambda: _score_expected_match(output, expected),
        "root_cause_identification": lambda: _score_expected_match(output, expected),
        "fix_correctness": lambda: _score_expected_match(output, expected),
        "step_ordering": lambda: _score_output_length(output, 40),
        "agent_selection": lambda: _score_expected_match(output, expected),
        "fallback_handling": lambda: 0.7,
    }

    fn = heuristic_map.get(criterion)
    if fn:
        return fn()
    # Unknown criterion: default midpoint
    return 0.6


def compute_quality_record(
    response: EvaluationResponse,
    criteria_weights: Optional[Dict[str, float]] = None,
    judge_scores: Optional[Dict[str, float]] = None,
) -> QualityRecord:
    """
    Compute all quality sub-scores for a single EvaluationResponse.

    Args:
        response: The completed evaluation response.
        criteria_weights: Override default weights for the task type.
        judge_scores: External judge scores keyed by criterion name (0–1).

    Returns:
        Populated QualityRecord.
    """
    weights = criteria_weights or DEFAULT_CRITERIA.get(response.task_type, {})
    metadata = {**response.metadata}
    if judge_scores:
        metadata["judge_scores"] = judge_scores

    criterion_scores: Dict[str, float] = {}
    for criterion in weights:
        criterion_scores[criterion] = score_criterion(
            criterion=criterion,
            output=response.raw_output,
            expected=None,  # expected is in the request, not the response
            metadata=metadata,
        )

    weighted_quality_score = sum(
        criterion_scores.get(c, 0.0) * w for c, w in weights.items()
    )
    task_success = weighted_quality_score >= TASK_SUCCESS_THRESHOLD
    passing_criteria = sum(
        1 for s in criterion_scores.values() if s >= PASS_THRESHOLD
    )
    pass_fail = passing_criteria >= max(1, len(criterion_scores) // 2)

    avg_judge = sum(criterion_scores.values()) / len(criterion_scores) if criterion_scores else 0.0

    return QualityRecord(
        task_success=task_success,
        pass_fail=pass_fail,
        judge_score=round(avg_judge, 4),
        criterion_scores={k: round(v, 4) for k, v in criterion_scores.items()},
        weighted_quality_score=round(weighted_quality_score, 4),
    )


def compute_quality_for_request(
    response: EvaluationResponse,
    expected_output: Optional[str] = None,
    criteria_weights: Optional[Dict[str, float]] = None,
    judge_scores: Optional[Dict[str, float]] = None,
) -> QualityRecord:
    """
    Like compute_quality_record but also uses expected_output for token overlap scoring.
    Mutates response.raw_output into metadata so that heuristics can use it.
    """
    weights = criteria_weights or DEFAULT_CRITERIA.get(response.task_type, {})
    metadata = {**response.metadata}
    if judge_scores:
        metadata["judge_scores"] = judge_scores

    criterion_scores: Dict[str, float] = {}
    for criterion in weights:
        criterion_scores[criterion] = score_criterion(
            criterion=criterion,
            output=response.raw_output,
            expected=expected_output,
            metadata=metadata,
        )

    weighted_quality_score = sum(
        criterion_scores.get(c, 0.0) * w for c, w in weights.items()
    )
    task_success = weighted_quality_score >= TASK_SUCCESS_THRESHOLD
    passing_criteria = sum(
        1 for s in criterion_scores.values() if s >= PASS_THRESHOLD
    )
    pass_fail = passing_criteria >= max(1, len(criterion_scores) // 2)
    avg_judge = sum(criterion_scores.values()) / len(criterion_scores) if criterion_scores else 0.0

    return QualityRecord(
        task_success=task_success,
        pass_fail=pass_fail,
        judge_score=round(avg_judge, 4),
        criterion_scores={k: round(v, 4) for k, v in criterion_scores.items()},
        weighted_quality_score=round(weighted_quality_score, 4),
    )


def aggregate_quality(responses: Sequence[EvaluationResponse]) -> Dict[str, float]:
    """
    Aggregate quality metrics across multiple EvaluationResponse objects.

    Returns:
        Dict with avg_quality_score, pass_rate, avg_judge_score.
    """
    if not responses:
        return {"avg_quality_score": 0.0, "pass_rate": 0.0, "avg_judge_score": 0.0}

    completed = [r for r in responses if r.status == EvaluationStatus.COMPLETED]
    if not completed:
        return {"avg_quality_score": 0.0, "pass_rate": 0.0, "avg_judge_score": 0.0}

    avg_quality = sum(r.quality.weighted_quality_score for r in completed) / len(completed)
    pass_rate = sum(1 for r in completed if r.quality.task_success) / len(completed)
    avg_judge = sum(r.quality.judge_score for r in completed) / len(completed)

    return {
        "avg_quality_score": round(avg_quality, 4),
        "pass_rate": round(pass_rate, 4),
        "avg_judge_score": round(avg_judge, 4),
    }
