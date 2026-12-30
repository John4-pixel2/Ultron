"""Persist and calibrate real Master Sommelier outcomes."""

import json
import logging
import random
import statistics
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class OutcomeRecord:
    interaction_id: str
    timestamp: str
    question: str
    answer: str
    predicted_trust_score: float
    response_time_ms: float
    provider: str
    model: Optional[str] = None
    retry_count: int = 0
    error_type: Optional[str] = None
    actual_success: Optional[float] = None
    outcome: Optional[str] = None
    human_correction: Optional[str] = None
    intent: Optional[str] = None


class OutcomeLearningPipeline:
    """Store interaction outcomes and derive trust calibration."""

    def __init__(
        self,
        persistence_path: Optional[Path] = None,
        minimum_labeled_samples: int = 5,
    ):
        self.persistence_path = persistence_path or Path(
            "data/outcome_learning.jsonl"
        )
        self.minimum_labeled_samples = minimum_labeled_samples

    def record_interaction(
        self,
        question: str,
        answer: str,
        predicted_trust_score: float,
        response_time_ms: float,
        provider: str,
        model: Optional[str] = None,
        retry_count: int = 0,
        error_type: Optional[str] = None,
        intent: Optional[str] = None,
    ) -> str:
        """Append an interaction awaiting an outcome label."""
        if not 0 <= predicted_trust_score <= 100:
            raise ValueError("predicted_trust_score must be between 0 and 100")
        if response_time_ms < 0:
            raise ValueError("response_time_ms cannot be negative")

        record = OutcomeRecord(
            interaction_id=uuid.uuid4().hex,
            timestamp=datetime.now(timezone.utc).isoformat(),
            question=question,
            answer=answer,
            predicted_trust_score=float(predicted_trust_score),
            response_time_ms=float(response_time_ms),
            provider=provider,
            model=model,
            retry_count=retry_count,
            error_type=error_type,
            intent=intent,
        )
        self._append(record)
        return record.interaction_id

    def record_outcome(
        self,
        interaction_id: str,
        actual_success: float,
        outcome: Optional[str] = None,
        human_correction: Optional[str] = None,
    ) -> bool:
        """Label a recorded interaction with its actual outcome."""
        if not 0 <= actual_success <= 1:
            raise ValueError("actual_success must be between 0 and 1")

        records = self._load_records()
        for record in records:
            if record.interaction_id != interaction_id:
                continue

            record.actual_success = float(actual_success)
            record.outcome = outcome or self._derive_outcome(record.actual_success)
            record.human_correction = human_correction
            self._replace(records)
            return True

        logger.warning("Unknown interaction id: %s", interaction_id)
        return False

    def get_stats(self) -> Dict[str, Any]:
        """Return aggregate outcome and calibration statistics."""
        records = self._load_records()
        labeled = [
            record
            for record in records
            if record.actual_success is not None
        ]
        if not labeled:
            return {
                "total_interactions": len(records),
                "labeled_interactions": 0,
                "success_rate": None,
                "mean_predicted_trust": None,
                "mean_actual_success": None,
                "mean_calibration_error": None,
                "mean_response_time_ms": None,
                "retry_count": 0,
                "error_count": 0,
                "calibration_factor": 1.0,
                "calibration_interval": [1.0, 1.0],
                "calibration_ready": False,
                "provider_stats": {},
                "intent_stats": {},
            }

        predicted = [
            record.predicted_trust_score / 100
            for record in labeled
        ]
        actual = [record.actual_success for record in labeled]
        mean_predicted = statistics.mean(predicted)
        mean_actual = statistics.mean(actual)
        mean_error = statistics.mean(
            actual_value - predicted_value
            for actual_value, predicted_value in zip(actual, predicted)
        )
        factor = mean_actual / mean_predicted if mean_predicted > 0 else 1.0
        interval = self._bootstrap_interval(labeled)

        provider_stats = {}
        for provider in sorted({record.provider for record in labeled}):
            provider_records = [
                record
                for record in labeled
                if record.provider == provider
            ]
            provider_stats[provider] = {
                "labeled_interactions": len(provider_records),
                "success_rate": round(
                    statistics.mean(
                        record.actual_success
                        for record in provider_records
                    ),
                    4,
                ),
                "mean_response_time_ms": round(
                    statistics.mean(
                        record.response_time_ms
                        for record in provider_records
                    ),
                    2,
                ),
                "retry_count": sum(
                    record.retry_count
                    for record in provider_records
                ),
                "error_count": sum(
                    1
                    for record in provider_records
                    if record.error_type
                ),
            }

        intent_stats = {}
        for intent in sorted(
            {record.intent for record in labeled if record.intent}
        ):
            intent_records = [
                record
                for record in labeled
                if record.intent == intent
            ]
            intent_predicted = statistics.mean(
                record.predicted_trust_score / 100
                for record in intent_records
            )
            intent_actual = statistics.mean(
                record.actual_success
                for record in intent_records
            )
            intent_factor = (
                intent_actual / intent_predicted
                if intent_predicted > 0
                else 1.0
            )
            intent_stats[intent] = {
                "labeled_interactions": len(intent_records),
                "success_rate": round(intent_actual, 4),
                "calibration_factor": round(intent_factor, 4),
            }

        return {
            "total_interactions": len(records),
            "labeled_interactions": len(labeled),
            "success_rate": round(mean_actual, 4),
            "mean_predicted_trust": round(mean_predicted, 4),
            "mean_actual_success": round(mean_actual, 4),
            "mean_calibration_error": round(mean_error, 4),
            "mean_response_time_ms": round(
                statistics.mean(
                    record.response_time_ms
                    for record in labeled
                ),
                2,
            ),
            "retry_count": sum(
                record.retry_count
                for record in labeled
            ),
            "error_count": sum(
                1
                for record in labeled
                if record.error_type
            ),
            "calibration_factor": round(factor, 4),
            "calibration_interval": [
                round(interval[0], 4),
                round(interval[1], 4),
            ],
            "calibration_ready": len(labeled) >= self.minimum_labeled_samples,
            "provider_stats": provider_stats,
            "intent_stats": intent_stats,
        }

    def calibrate_trust_score(
        self,
        predicted_trust_score: float,
        intent: Optional[str] = None,
    ) -> float:
        """Apply learned calibration after enough labeled outcomes."""
        stats = self.get_stats()
        if not stats["calibration_ready"]:
            return predicted_trust_score
        factor = stats["calibration_factor"]
        intent_stats = stats["intent_stats"].get(intent or "")
        if intent_stats and intent_stats["labeled_interactions"] >= 5:
            factor = intent_stats["calibration_factor"]
        calibrated = predicted_trust_score * factor
        return round(max(0.0, min(100.0, calibrated)), 2)

    def is_calibration_stable(
        self,
        reference_factor: float,
        tolerance: float = 0.05,
    ) -> bool:
        """Check whether the current factor is within a stable tolerance."""
        stats = self.get_stats()
        if not stats["calibration_ready"]:
            return False
        return abs(stats["calibration_factor"] - reference_factor) <= tolerance

    @staticmethod
    def _bootstrap_interval(
        records: List[OutcomeRecord],
        iterations: int = 1000,
    ) -> tuple[float, float]:
        """Return a deterministic 95% bootstrap interval for the factor."""
        rng = random.Random(20261215)
        factors = []
        for _ in range(iterations):
            sample = [
                rng.choice(records)
                for _ in range(len(records))
            ]
            predicted = statistics.mean(
                record.predicted_trust_score / 100
                for record in sample
            )
            actual = statistics.mean(
                record.actual_success
                for record in sample
            )
            factors.append(actual / predicted if predicted > 0 else 1.0)
        factors.sort()
        lower_index = max(0, int(iterations * 0.025) - 1)
        upper_index = min(iterations - 1, int(iterations * 0.975))
        return factors[lower_index], factors[upper_index]

    def _append(self, record: OutcomeRecord) -> None:
        self.persistence_path.parent.mkdir(parents=True, exist_ok=True)
        with self.persistence_path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(asdict(record), ensure_ascii=False) + "\n")

    def _load_records(self) -> List[OutcomeRecord]:
        if not self.persistence_path.exists():
            return []

        records = []
        with self.persistence_path.open("r", encoding="utf-8") as file:
            for line in file:
                if not line.strip():
                    continue
                try:
                    records.append(OutcomeRecord(**json.loads(line)))
                except (json.JSONDecodeError, TypeError) as error:
                    logger.warning("Skipping malformed outcome record: %s", error)
        return records

    def _replace(self, records: List[OutcomeRecord]) -> None:
        temporary_path = self.persistence_path.with_suffix(".tmp")
        with temporary_path.open("w", encoding="utf-8") as file:
            for record in records:
                file.write(json.dumps(asdict(record), ensure_ascii=False) + "\n")
        temporary_path.replace(self.persistence_path)

    @staticmethod
    def _derive_outcome(actual_success: float) -> str:
        if actual_success >= 0.8:
            return "success"
        if actual_success <= 0.2:
            return "failed"
        return "partial"
