"""Create and validate human confirmation for the 30-case outcome batch."""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.calibrate_outcome_batch import evaluate, load_cases


DEFAULT_DATASET = PROJECT_ROOT / "data" / "outcome_batch_rubric.json"
DEFAULT_CONFIRMATION = (
    PROJECT_ROOT / "data" / "outcome_batch_confirmation.json"
)


def build_template(cases: List[Dict]) -> Dict:
    """Build a human-review template without auto-approval."""
    return {
        "reviewer": "",
        "confirmed_at": "",
        "approved": False,
        "case_confirmations": [
            {
                "id": case["id"],
                "actual_success": case["actual_success"],
                "human_correction": "",
            }
            for case in cases
        ],
    }


def load_confirmation(path: Path) -> Dict:
    """Load a human confirmation file."""
    if not path.exists():
        raise FileNotFoundError(
            f"Human confirmation pending: {path}"
        )
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def validate_confirmation(
    cases: List[Dict],
    confirmation: Dict,
) -> List[Dict]:
    """Validate and return confirmed case labels."""
    if confirmation.get("approved") is not True:
        raise ValueError("Confirmation is not approved")
    if not confirmation.get("reviewer", "").strip():
        raise ValueError("Confirmation requires a reviewer")

    confirmed_at = confirmation.get("confirmed_at", "")
    try:
        datetime.fromisoformat(confirmed_at)
    except ValueError as error:
        raise ValueError("Confirmation requires a valid confirmed_at") from error

    confirmations = confirmation.get("case_confirmations", [])
    if len(confirmations) != len(cases):
        raise ValueError("Confirmation must contain all 30 cases")

    case_ids = {case["id"] for case in cases}
    confirmation_ids = {
        confirmation["id"]
        for confirmation in confirmations
        if isinstance(confirmation, dict) and "id" in confirmation
    }
    if confirmation_ids != case_ids:
        raise ValueError("Confirmation IDs do not match the batch")

    confirmed_cases = []
    for case in cases:
        confirmation_case = next(
            item
            for item in confirmations
            if item["id"] == case["id"]
        )
        actual_success = confirmation_case.get("actual_success")
        if (
            not isinstance(actual_success, (int, float))
            or not 0 <= actual_success <= 1
        ):
            raise ValueError(
                f"Invalid actual_success for {case['id']}"
            )
        confirmed_cases.append(
            {
                **case,
                "actual_success": float(actual_success),
                "human_correction": confirmation_case.get(
                    "human_correction",
                    "",
                ),
            }
        )

    return confirmed_cases


def confirm(cases: List[Dict], confirmation: Dict) -> Dict:
    """Evaluate a human-confirmed batch."""
    confirmed_cases = validate_confirmation(cases, confirmation)
    report = evaluate(confirmed_cases)
    return {
        "status": "human-confirmed",
        "reviewer": confirmation["reviewer"],
        "confirmed_at": confirmation["confirmed_at"],
        "case_count": len(confirmed_cases),
        "calibration_factor": report["calibration_factor"],
        "calibration_interval": report["calibration_interval"],
        "stable_vs_0_8465": report["stable_vs_0_8465"],
        "mean_rubric_error": report["mean_rubric_error"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument(
        "--confirmation",
        type=Path,
        default=DEFAULT_CONFIRMATION,
    )
    parser.add_argument("--write-template", action="store_true")
    args = parser.parse_args()

    cases = load_cases(args.dataset)
    if args.write_template:
        args.confirmation.parent.mkdir(parents=True, exist_ok=True)
        args.confirmation.write_text(
            json.dumps(build_template(cases), indent=2),
            encoding="utf-8",
        )
        print(json.dumps({"status": "template-written", "path": str(args.confirmation)}))
        return 0

    try:
        confirmation = load_confirmation(args.confirmation)
        report = confirm(cases, confirmation)
    except FileNotFoundError as error:
        print(json.dumps({"status": "pending-human-confirmation", "error": str(error)}))
        return 2
    except (json.JSONDecodeError, ValueError) as error:
        if not confirmation.get("approved", False):
            print(
                json.dumps(
                    {
                        "status": "pending-human-confirmation",
                        "error": str(error),
                    }
                )
            )
            return 2
        print(json.dumps({"status": "invalid-confirmation", "error": str(error)}))
        return 1

    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
