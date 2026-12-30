"""Evaluate local Master Sommelier answer quality against labeled cases."""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.agents.master_sommelier import MasterSommelierAgent


DEFAULT_DATASET = PROJECT_ROOT / "data" / "local_answer_quality.json"


def load_cases(path: Path) -> List[Dict]:
    """Load labeled local answer quality cases."""
    with path.open("r", encoding="utf-8") as file:
        cases = json.load(file)
    if not isinstance(cases, list) or not cases:
        raise ValueError("Quality dataset must be a non-empty JSON list")
    return cases


def evaluate(cases: List[Dict]) -> Dict:
    """Evaluate response evidence and actionability markers."""
    agent = MasterSommelierAgent.__new__(MasterSommelierAgent)
    agent.last_analysis = None
    agent.project_context = {}
    rows = []

    for case in cases:
        with patch(
            "src.ai.agents.master_sommelier.goals_manager.list_goals",
            return_value=case["goals"],
        ):
            response = agent._generate_goals_response()

        missing = [
            marker
            for marker in case["expected_markers"]
            if marker not in response
        ]
        rows.append(
            {
                "id": case["id"],
                "passed": not missing,
                "missing_markers": missing,
            }
        )

    passed = sum(1 for row in rows if row["passed"])
    return {
        "case_count": len(cases),
        "passed": passed,
        "pass_rate": passed / len(cases),
        "rows": rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--min-pass-rate", type=float, default=1.0)
    args = parser.parse_args()

    report = evaluate(load_cases(args.dataset))
    print(json.dumps(report, indent=2))
    return 0 if report["pass_rate"] >= args.min_pass_rate else 1


if __name__ == "__main__":
    raise SystemExit(main())
