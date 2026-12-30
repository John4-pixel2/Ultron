"""
Adapter: TaskComplexityClassifier – Phase 1 stub

Exposes the existing classifier's logic as normalised evaluation framework signals.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional


class ComplexityClassifierAdapter:
    """
    Thin wrapper around TaskComplexityClassifier that maps its output onto
    the framework's task_type / model / selection_rule schema.

    Phase 1 (Audit)
    ---------------
    - Calls the classifier and returns a normalised dict.
    - Extracts the complexity→model mapping table for inventory purposes.

    Phase 3 (Implementation – TODO)
    --------------------------------
    - Feed classification results into benchmark routing logic.
    - Track classifier confidence distributions over time.
    """

    def __init__(self, classifier: Optional[Any] = None):
        self._classifier = classifier or self._load_classifier()

    # ------------------------------------------------------------------
    # Phase 1 API
    # ------------------------------------------------------------------

    def classify(self, task_description: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Classify a task and return a normalised dict compatible with
        evaluation framework schemas.
        """
        try:
            result = self._classifier.classify_task(task_description, context)
            return {
                "complexity": result.complexity.value,
                "confidence": result.confidence,
                "suggested_model": result.suggested_model,
                "task_type": result.complexity.value,  # maps complexity→task_type
                "max_tokens": result.max_tokens,
                "temperature": result.temperature,
                "reasoning": result.reasoning,
                "selection_rule": "complexity_heuristic",
            }
        except Exception as exc:
            return {
                "complexity": "UNKNOWN",
                "confidence": 0.0,
                "suggested_model": "UNKNOWN",
                "task_type": "UNKNOWN",
                "selection_rule": "complexity_heuristic",
                "error": str(exc),
            }

    def get_model_mapping_table(self) -> List[Dict[str, Any]]:
        """
        Return the full complexity→model mapping as a list of dicts
        for inventory purposes.
        """
        try:
            # Access private mapping by calling _get_model_suggestion for each level
            from src.ai.task_complexity_classifier import TaskComplexity
            rows = []
            for complexity in TaskComplexity:
                model = self._classifier._get_model_suggestion(complexity)
                params = self._classifier._get_parameters(complexity)
                rows.append({
                    "complexity": complexity.value,
                    "model": model,
                    "max_tokens": params["max_tokens"],
                    "temperature": params["temperature"],
                    "selection_rule": "complexity_heuristic",
                    "source_file": "src/ai/task_complexity_classifier.py",
                })
            return rows
        except Exception as exc:
            return [{"error": str(exc)}]

    # ------------------------------------------------------------------
    # Phase 3 TODO stubs
    # ------------------------------------------------------------------

    def track_classification(self, task_description: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        TODO Phase 3: Classify and emit telemetry record for
        complexity distribution monitoring.
        """
        raise NotImplementedError("track_classification is a Phase 3 feature.")

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    @staticmethod
    def _load_classifier() -> Any:
        try:
            from src.ai.task_complexity_classifier import get_task_classifier
            return get_task_classifier()
        except ImportError:
            return _MockClassifier()


class _MockClassifier:
    """Stand-in when src.ai is not importable."""

    def classify_task(self, task_description: str, context: Optional[Dict] = None):
        raise RuntimeError("TaskComplexityClassifier not importable – check PYTHONPATH.")

    def _get_model_suggestion(self, complexity) -> str:
        return "UNKNOWN"

    def _get_parameters(self, complexity) -> Dict:
        return {"max_tokens": 1000, "temperature": 0.5}
