"""
Scoring Weights – Phase 2

Configurable per-dimension and per-task-type weights used by the scorecard.
Weights can be loaded from framework_settings.yaml or overridden programmatically.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, Optional

try:
    import yaml
    _YAML_AVAILABLE = True
except ImportError:
    _YAML_AVAILABLE = False

from evaluation_framework.metrics.schemas import TaskType


# ──────────────────────────────────────────────────────────────
# Dimension weights (shared across all task types by default)
# ──────────────────────────────────────────────────────────────

DEFAULT_DIMENSION_WEIGHTS: Dict[str, float] = {
    "quality": 0.50,
    "cost": 0.25,
    "latency": 0.15,
    "token_efficiency": 0.10,
}

# Task-type specific overrides – allow certain task types to weight
# dimensions differently. Falls back to DEFAULT_DIMENSION_WEIGHTS if
# a task type is not listed here.
TASK_TYPE_DIMENSION_OVERRIDES: Dict[TaskType, Dict[str, float]] = {
    TaskType.CODE_GENERATION: {
        "quality": 0.55,
        "cost": 0.20,
        "latency": 0.15,
        "token_efficiency": 0.10,
    },
    TaskType.TOOL_ROUTING: {
        "quality": 0.45,
        "cost": 0.15,
        "latency": 0.30,
        "token_efficiency": 0.10,
    },
    TaskType.ANALYSIS: {
        "quality": 0.60,
        "cost": 0.20,
        "latency": 0.10,
        "token_efficiency": 0.10,
    },
    TaskType.PLANNING: {
        "quality": 0.60,
        "cost": 0.25,
        "latency": 0.10,
        "token_efficiency": 0.05,
    },
    TaskType.SUMMARIZATION: {
        "quality": 0.55,
        "cost": 0.20,
        "latency": 0.15,
        "token_efficiency": 0.10,
    },
    TaskType.CLASSIFICATION: {
        "quality": 0.60,
        "cost": 0.15,
        "latency": 0.20,
        "token_efficiency": 0.05,
    },
}


# ──────────────────────────────────────────────────────────────
# WeightConfig dataclass
# ──────────────────────────────────────────────────────────────

class WeightConfig:
    """
    Holds the active scoring weights for a given context.

    Usage:
        wc = WeightConfig.for_task_type(TaskType.CODE_GENERATION)
        score = wc.compute_weighted_score(quality=0.8, cost=0.9, latency=0.7, token_efficiency=0.6)
    """

    def __init__(
        self,
        quality: float,
        cost: float,
        latency: float,
        token_efficiency: float,
        task_type: Optional[TaskType] = None,
        source: str = "default",
    ):
        total = quality + cost + latency + token_efficiency
        if not (0.999 <= total <= 1.001):
            raise ValueError(
                f"Weights must sum to 1.0, got {total:.4f} "
                f"(quality={quality}, cost={cost}, latency={latency}, token_efficiency={token_efficiency})"
            )
        self.quality = quality
        self.cost = cost
        self.latency = latency
        self.token_efficiency = token_efficiency
        self.task_type = task_type
        self.source = source

    # ------------------------------------------------------------------
    # Factories
    # ------------------------------------------------------------------

    @classmethod
    def default(cls) -> "WeightConfig":
        d = DEFAULT_DIMENSION_WEIGHTS
        return cls(
            quality=d["quality"],
            cost=d["cost"],
            latency=d["latency"],
            token_efficiency=d["token_efficiency"],
            source="default",
        )

    @classmethod
    def for_task_type(cls, task_type: TaskType) -> "WeightConfig":
        d = TASK_TYPE_DIMENSION_OVERRIDES.get(task_type, DEFAULT_DIMENSION_WEIGHTS)
        return cls(
            quality=d["quality"],
            cost=d["cost"],
            latency=d["latency"],
            token_efficiency=d["token_efficiency"],
            task_type=task_type,
            source=f"task_type:{task_type.value}",
        )

    @classmethod
    def from_dict(cls, d: Dict[str, float], task_type: Optional[TaskType] = None) -> "WeightConfig":
        return cls(
            quality=d["quality"],
            cost=d["cost"],
            latency=d["latency"],
            token_efficiency=d["token_efficiency"],
            task_type=task_type,
            source="custom",
        )

    @classmethod
    def from_yaml(
        cls,
        yaml_path: Optional[Path] = None,
        task_type: Optional[TaskType] = None,
    ) -> "WeightConfig":
        """
        Load weights from framework_settings.yaml.
        Falls back to defaults if yaml is unavailable or keys are missing.
        """
        if not _YAML_AVAILABLE:
            return cls.default()

        if yaml_path is None:
            yaml_path = (
                Path(__file__).parent.parent / "config" / "framework_settings.yaml"
            )
        if not yaml_path.exists():
            return cls.for_task_type(task_type) if task_type else cls.default()

        with open(yaml_path, "r") as fh:
            config = yaml.safe_load(fh) or {}

        weights = config.get("scoring", {}).get("weights", {})
        if not weights or set(weights.keys()) != {"quality", "cost", "latency", "token_efficiency"}:
            return cls.for_task_type(task_type) if task_type else cls.default()

        return cls(
            quality=float(weights["quality"]),
            cost=float(weights["cost"]),
            latency=float(weights["latency"]),
            token_efficiency=float(weights["token_efficiency"]),
            task_type=task_type,
            source=f"yaml:{yaml_path}",
        )

    # ------------------------------------------------------------------
    # Scoring
    # ------------------------------------------------------------------

    def compute_weighted_score(
        self,
        quality: float,
        cost: float,
        latency: float,
        token_efficiency: float,
    ) -> float:
        """
        Return a weighted composite score (0–1) from four dimension scores.

        Args:
            quality:          Quality dimension score (0–1).
            cost:             Cost dimension score (0–1, higher = cheaper).
            latency:          Latency dimension score (0–1, higher = faster).
            token_efficiency: Token efficiency score (0–1, higher = more efficient).

        Returns:
            Weighted composite score, rounded to 4 decimal places.
        """
        composite = (
            self.quality * quality
            + self.cost * cost
            + self.latency * latency
            + self.token_efficiency * token_efficiency
        )
        return round(composite, 4)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "quality": self.quality,
            "cost": self.cost,
            "latency": self.latency,
            "token_efficiency": self.token_efficiency,
            "task_type": self.task_type.value if self.task_type else None,
            "source": self.source,
        }
