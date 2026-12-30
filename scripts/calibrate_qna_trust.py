"""Evaluate and calibrate QnA trust scores against labeled examples."""

import argparse
import json
import math
import statistics
import sys
from pathlib import Path
from typing import Dict, List

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.qna_validation_engine import QnAValidationEngine


DEFAULT_DATASET = PROJECT_ROOT / "data" / "qna_trust_calibration.json"


def load_cases(path: Path) -> List[Dict]:
    """Load labeled QnA calibration cases."""
    with path.open("r", encoding="utf-8") as file:
        cases = json.load(file)
    if not isinstance(cases, list) or not cases:
        raise ValueError("Calibration dataset must be a non-empty JSON list")
    return cases


def evaluate(cases: List[Dict]) -> Dict:
    """Evaluate the current engine without historical smoothing."""
    errors = []
    rows = []

    for case in cases:
        engine = QnAValidationEngine()
        result = engine.validate(case["question"], case["answer"])
        error = result.trust_score - case["expected_trust_score"]
        errors.append(error)
        rows.append(
            {
                "id": case["id"],
                "label": case["label"],
                "expected": case["expected_trust_score"],
                "actual": round(result.trust_score, 2),
                "error": round(error, 2),
            }
        )

    squared_errors = [error * error for error in errors]
    return {
        "case_count": len(cases),
        "mean_absolute_error": round(statistics.mean(abs(e) for e in errors), 2),
        "root_mean_squared_error": round(math.sqrt(statistics.mean(squared_errors)), 2),
        "rows": rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--max-mae", type=float, default=15.0)
    args = parser.parse_args()

    report = evaluate(load_cases(args.dataset))
    print(json.dumps(report, indent=2))
    return 0 if report["mean_absolute_error"] <= args.max_mae else 1


if __name__ == "__main__":
    raise SystemExit(main())
