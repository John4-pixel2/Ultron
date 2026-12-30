"""Evaluate a 30-case curated outcome batch and bootstrap stability."""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.outcome_learning_pipeline import OutcomeLearningPipeline


DEFAULT_DATASET = PROJECT_ROOT / "data" / "outcome_batch_rubric.json"
INTENTS = {
    "status_request",
    "information_request",
    "analysis_request",
    "optimization_request",
    "help_request",
    "general_query",
}


def load_cases(path: Path) -> List[Dict]:
    with path.open("r", encoding="utf-8") as file:
        cases = json.load(file)
    if not isinstance(cases, list) or len(cases) != 30:
        raise ValueError("Batch dataset must contain exactly 30 cases")
    return cases


def evaluate(cases: List[Dict]) -> Dict:
    """Run the curated batch through the outcome pipeline."""
    intents = {case["intent"] for case in cases}
    if intents != INTENTS:
        raise ValueError("Batch dataset must contain all six supported intents")

    pipeline = OutcomeLearningPipeline(
        persistence_path=PROJECT_ROOT / "data" / "outcome_batch_runtime.jsonl",
        minimum_labeled_samples=5,
    )
    if pipeline.persistence_path.exists():
        pipeline.persistence_path.unlink()

    rows = []
    for case in cases:
        rubric = case["rubric"]
        rubric_score = sum(rubric.values()) / len(rubric)
        interaction_id = pipeline.record_interaction(
            question=case["question"],
            answer=case["answer"],
            predicted_trust_score=case["predicted_trust_score"],
            response_time_ms=10.0,
            provider="curated",
            intent=case["intent"],
        )
        pipeline.record_outcome(
            interaction_id,
            actual_success=case["actual_success"],
            human_correction=case.get("human_correction"),
        )
        rows.append(
            {
                "id": case["id"],
                "intent": case["intent"],
                "rubric_score": round(rubric_score, 4),
                "actual_success": case["actual_success"],
                "rubric_error": round(
                    rubric_score - case["actual_success"],
                    4,
                ),
            }
        )

    stats = pipeline.get_stats()
    pipeline.persistence_path.unlink(missing_ok=True)
    return {
        "case_count": len(cases),
        "intent_counts": {
            intent: sum(1 for case in cases if case["intent"] == intent)
            for intent in sorted(INTENTS)
        },
        "mean_rubric_error": round(
            sum(row["rubric_error"] for row in rows) / len(rows),
            4,
        ),
        "calibration_factor": stats["calibration_factor"],
        "calibration_interval": stats["calibration_interval"],
        "intent_stats": stats["intent_stats"],
        "stable_vs_0_8465": abs(
            stats["calibration_factor"] - 0.8465
        ) <= 0.05,
        "rows": rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--max-rubric-error", type=float, default=0.15)
    args = parser.parse_args()

    report = evaluate(load_cases(args.dataset))
    print(json.dumps(report, indent=2))
    return (
        0
        if abs(report["mean_rubric_error"]) <= args.max_rubric_error
        else 1
    )


if __name__ == "__main__":
    raise SystemExit(main())
