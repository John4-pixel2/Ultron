"""
Self-Awareness Module

This module enables the AI system to monitor, understand, and optimize its own behavior
through continuous self-observation and learning.
"""

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from .learning_module import LearningModule
from .metrics_manager import MetricsManager, MetricType

logger = logging.getLogger(__name__)


class ReflectionLevel(Enum):
    """Levels of self-reflection and optimization."""

    BASIC = auto()
    MODERATE = auto()
    DEEP = auto()


@dataclass
class SelfReflection:
    """Represents a single self-reflection or optimization event."""

    timestamp: datetime = field(default_factory=datetime.utcnow)
    insight: str = ""
    action_taken: str = ""
    impact: float = 0.0
    confidence: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


class SelfAwareness:
    """
    Enables the AI system to monitor and optimize its own performance
    through continuous self-observation and learning.
    """

    def __init__(
        self,
        metrics: MetricsManager,
        learning: LearningModule,
        reflection_level: ReflectionLevel = ReflectionLevel.MODERATE,
        persistence_path: Optional[Path] = None,
    ):
        self.metrics = metrics
        self.learning = learning
        self.reflection_level = reflection_level
        self.persistence_path = persistence_path or Path("data/reflections.json")
        self.reflections: List[SelfReflection] = []
        self._register_self_metrics()
        self._load_reflections()

    def _register_self_metrics(self) -> None:
        """Register metrics for self-observation."""
        self.metrics.register_metric(
            "self.awareness.reflection_count",
            "Number of self-reflections performed",
            MetricType.COUNTER,
        )
        self.metrics.register_metric(
            "self.awareness.optimization_impact",
            "Cumulative impact of self-optimizations",
            MetricType.GAUGE,
        )

    def reflect_on_performance(self) -> Optional[SelfReflection]:
        """
        Perform a self-reflection on system performance.
        Returns insights and potential optimizations.
        """
        reflection = SelfReflection()
        performance_metrics = self._analyze_performance()
        insight = self._generate_insight(performance_metrics)
        if not insight:
            return None
        reflection.insight = insight
        reflection.confidence = self._calculate_confidence(insight, performance_metrics)
        self.reflections.append(reflection)
        self.metrics.increment_counter("self.awareness.reflection_count")
        self._save_reflections()
        return reflection

    def _analyze_performance(self) -> Dict[str, Any]:
        """Analyze system performance metrics."""
        recent_metrics = {
            "success_rate": self.metrics.query("task.success_rate", agg="avg") or 0,
            "avg_duration": self.metrics.query("task.duration", agg="avg") or 0,
            "error_rate": self.metrics.query("task.error_rate", agg="avg") or 0,
            "concurrent_tasks": self.metrics.query("system.concurrent_tasks", agg="avg")
            or 0,
        }
        baseline = self.learning.get_knowledge("performance_baseline") or {}
        return {
            "current": recent_metrics,
            "baseline": baseline,
            "trend": self._calculate_trends(recent_metrics, baseline),
        }

    def _generate_insight(self, metrics: Dict[str, Any]) -> str:
        """Generate actionable insights from metrics."""
        if metrics["current"]["error_rate"] > 0.1:
            return "High error rate detected. Consider reducing concurrency or increasing resources."
        return ""

    def _calculate_confidence(self, insight: str, metrics: Dict[str, Any]) -> float:
        """Calculate confidence in the generated insight."""
        if not insight:
            return 0.0
        error_deviation = abs(
            metrics["current"]["error_rate"] - metrics["baseline"].get("error_rate", 0)
        )
        return min(1.0, error_deviation * 10)

    def _calculate_trends(
        self, current: Dict[str, float], baseline: Dict[str, float]
    ) -> Dict[str, float]:
        """Calculate trends compared to baseline."""
        return {
            metric: (current.get(metric, 0) - baseline.get(metric, 0))
            / baseline.get(metric, 1)
            for metric in current
        }

    def _save_reflections(self) -> None:
        """Save reflections to disk for persistence."""
        try:
            self.persistence_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.persistence_path, "w") as f:
                reflections_data = [
                    {
                        "timestamp": r.timestamp.isoformat(),
                        "insight": r.insight,
                        "action_taken": r.action_taken,
                        "impact": r.impact,
                        "confidence": r.confidence,
                        "metadata": r.metadata,
                    }
                    for r in self.reflections
                ]
                json.dump(reflections_data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save reflections: {e}")

    def _load_reflections(self) -> None:
        """Load previous reflections from disk."""
        if not self.persistence_path.exists():
            return
        try:
            with open(self.persistence_path, "r") as f:
                reflections_data = json.load(f)
                self.reflections = [
                    SelfReflection(
                        timestamp=datetime.fromisoformat(r["timestamp"]),
                        insight=r["insight"],
                        action_taken=r.get("action_taken", ""),
                        impact=r.get("impact", 0.0),
                        confidence=r.get("confidence", 0.0),
                        metadata=r.get("metadata", {}),
                    )
                    for r in reflections_data
                ]
        except Exception as e:
            logger.error(f"Failed to load reflections: {e}")

    def optimize_system(self, reflection: SelfReflection) -> bool:
        """
        Attempt to optimize the system based on a reflection.
        Returns True if optimization was applied, False otherwise.
        """
        if not reflection.insight or reflection.confidence < 0.5:
            return False
        if (
            "error rate" in reflection.insight.lower()
            and "high" in reflection.insight.lower()
        ):
            current_concurrency = (
                self.metrics.query("system.concurrent_tasks", agg="avg") or 1
            )
            new_concurrency = max(1, int(current_concurrency * 0.8))
            reflection.action_taken = (
                f"Reduced concurrency from {current_concurrency} to {new_concurrency}"
            )
            reflection.impact = 0.7
            logger.info(f"Self-optimization applied: {reflection.action_taken}")
            self.metrics.record_summary(
                "self.awareness.optimization_impact", reflection.impact
            )
            self._save_reflections()
            return True
        return False
