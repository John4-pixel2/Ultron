"""
Canonical data models for the Model Evaluation Framework – Phase 2.

These dataclasses are the single source of truth for evaluation inputs
and outputs. All metric calculators, scorecards, and benchmark runners
consume and produce these types.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


# ──────────────────────────────────────────────────────────────
# Enumerations
# ──────────────────────────────────────────────────────────────

class TaskType(str, Enum):
    CODE_GENERATION = "code_generation"
    ANALYSIS = "analysis"
    PLANNING = "planning"
    TOOL_ROUTING = "tool_routing"
    SUMMARIZATION = "summarization"
    CLASSIFICATION = "classification"
    VALIDATION = "validation"
    REASONING = "reasoning"
    DEBUGGING = "debugging"
    ORCHESTRATION = "orchestration"


class ModelRecommendationClass(str, Enum):
    PRIMARY = "primary"
    ALLOWED = "allowed"
    FALLBACK_ONLY = "fallback_only"
    DEPRECATED = "deprecated"


class EvaluationStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


# ──────────────────────────────────────────────────────────────
# Core Evaluation Request / Response
# ──────────────────────────────────────────────────────────────

@dataclass
class EvaluationRequest:
    """A single evaluation request sent to a model."""
    task_id: str
    task_type: TaskType
    model: str
    provider: str
    prompt: str
    system_prompt: Optional[str] = None
    expected_output: Optional[str] = None
    evaluation_criteria: Dict[str, float] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    benchmark_suite: Optional[str] = None
    request_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class TokenUsage:
    """Token counts for a single model call."""
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    cached_tokens: int = 0

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "TokenUsage":
        return cls(
            input_tokens=d.get("input_tokens", d.get("prompt_tokens", 0)),
            output_tokens=d.get("output_tokens", d.get("completion_tokens", 0)),
            total_tokens=d.get("total_tokens", 0),
            cached_tokens=d.get("cached_tokens", 0),
        )

    def compute_total(self) -> "TokenUsage":
        if self.total_tokens == 0:
            self.total_tokens = self.input_tokens + self.output_tokens
        return self


@dataclass
class LatencyRecord:
    """Timing data for a model call."""
    total_ms: float = 0.0
    provider_ms: float = 0.0
    network_ms: float = 0.0
    retry_count: int = 0
    timed_out: bool = False


@dataclass
class CostRecord:
    """Cost breakdown for a model call."""
    input_cost_usd: float = 0.0
    output_cost_usd: float = 0.0
    total_cost_usd: float = 0.0
    fallback_penalty_usd: float = 0.0
    is_fallback: bool = False

    def compute_total(self) -> "CostRecord":
        self.total_cost_usd = self.input_cost_usd + self.output_cost_usd + self.fallback_penalty_usd
        return self


@dataclass
class QualityRecord:
    """Quality scores for a single evaluation result."""
    task_success: bool = False
    pass_fail: Optional[bool] = None
    judge_score: float = 0.0
    criterion_scores: Dict[str, float] = field(default_factory=dict)
    weighted_quality_score: float = 0.0
    notes: str = ""


@dataclass
class EvaluationResponse:
    """
    Complete result of evaluating one model on one task.
    Aggregates all metric dimensions into a single record.
    """
    request_id: str
    task_id: str
    task_type: TaskType
    model: str
    provider: str
    status: EvaluationStatus

    # Raw model output
    raw_output: str = ""
    parsed_output: Optional[Any] = None

    # Metric dimensions
    tokens: TokenUsage = field(default_factory=TokenUsage)
    latency: LatencyRecord = field(default_factory=LatencyRecord)
    cost: CostRecord = field(default_factory=CostRecord)
    quality: QualityRecord = field(default_factory=QualityRecord)

    # Metadata
    error_message: Optional[str] = None
    benchmark_suite: Optional[str] = None
    evaluated_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "request_id": self.request_id,
            "task_id": self.task_id,
            "task_type": self.task_type.value,
            "model": self.model,
            "provider": self.provider,
            "status": self.status.value,
            "raw_output": self.raw_output,
            "tokens": {
                "input_tokens": self.tokens.input_tokens,
                "output_tokens": self.tokens.output_tokens,
                "total_tokens": self.tokens.total_tokens,
                "cached_tokens": self.tokens.cached_tokens,
            },
            "latency": {
                "total_ms": self.latency.total_ms,
                "provider_ms": self.latency.provider_ms,
                "network_ms": self.latency.network_ms,
                "retry_count": self.latency.retry_count,
                "timed_out": self.latency.timed_out,
            },
            "cost": {
                "input_cost_usd": self.cost.input_cost_usd,
                "output_cost_usd": self.cost.output_cost_usd,
                "total_cost_usd": self.cost.total_cost_usd,
                "fallback_penalty_usd": self.cost.fallback_penalty_usd,
                "is_fallback": self.cost.is_fallback,
            },
            "quality": {
                "task_success": self.quality.task_success,
                "pass_fail": self.quality.pass_fail,
                "judge_score": self.quality.judge_score,
                "criterion_scores": self.quality.criterion_scores,
                "weighted_quality_score": self.quality.weighted_quality_score,
                "notes": self.quality.notes,
            },
            "error_message": self.error_message,
            "benchmark_suite": self.benchmark_suite,
            "evaluated_at": self.evaluated_at.isoformat(),
            "metadata": self.metadata,
        }


# ──────────────────────────────────────────────────────────────
# Aggregate TaskResult (across all samples for one model+task_type)
# ──────────────────────────────────────────────────────────────

@dataclass
class TaskResult:
    """
    Aggregated metrics for a model evaluated over a full benchmark suite
    for a single task type.
    """
    model: str
    provider: str
    task_type: TaskType
    benchmark_suite: str
    sample_count: int = 0
    successful_samples: int = 0

    # Quality
    avg_quality_score: float = 0.0
    pass_rate: float = 0.0
    avg_judge_score: float = 0.0

    # Latency
    avg_latency_ms: float = 0.0
    p50_latency_ms: float = 0.0
    p95_latency_ms: float = 0.0
    total_retries: int = 0

    # Cost
    total_cost_usd: float = 0.0
    avg_cost_per_request_usd: float = 0.0
    total_fallback_penalty_usd: float = 0.0

    # Tokens
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    avg_tokens_per_request: float = 0.0
    tokens_per_successful_task: float = 0.0

    # Raw responses for drill-down
    responses: List[EvaluationResponse] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "model": self.model,
            "provider": self.provider,
            "task_type": self.task_type.value,
            "benchmark_suite": self.benchmark_suite,
            "sample_count": self.sample_count,
            "successful_samples": self.successful_samples,
            "avg_quality_score": round(self.avg_quality_score, 4),
            "pass_rate": round(self.pass_rate, 4),
            "avg_judge_score": round(self.avg_judge_score, 4),
            "avg_latency_ms": round(self.avg_latency_ms, 2),
            "p50_latency_ms": round(self.p50_latency_ms, 2),
            "p95_latency_ms": round(self.p95_latency_ms, 2),
            "total_retries": self.total_retries,
            "total_cost_usd": round(self.total_cost_usd, 6),
            "avg_cost_per_request_usd": round(self.avg_cost_per_request_usd, 6),
            "total_fallback_penalty_usd": round(self.total_fallback_penalty_usd, 6),
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "avg_tokens_per_request": round(self.avg_tokens_per_request, 1),
            "tokens_per_successful_task": round(self.tokens_per_successful_task, 1),
        }


# ──────────────────────────────────────────────────────────────
# BenchmarkTask (single entry from .jsonl file)
# ──────────────────────────────────────────────────────────────

@dataclass
class BenchmarkTask:
    """Represents one task entry loaded from a .jsonl benchmark file."""
    task_id: str
    task_type: TaskType
    prompt: str
    expected_output: Optional[str] = None
    system_prompt: Optional[str] = None
    evaluation_criteria: Dict[str, float] = field(default_factory=dict)
    difficulty: str = "medium"
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "BenchmarkTask":
        return cls(
            task_id=d["task_id"],
            task_type=TaskType(d["task_type"]),
            prompt=d["prompt"],
            expected_output=d.get("expected_output"),
            system_prompt=d.get("system_prompt"),
            evaluation_criteria=d.get("evaluation_criteria", {}),
            difficulty=d.get("difficulty", "medium"),
            tags=d.get("tags", []),
            metadata=d.get("metadata", {}),
        )
