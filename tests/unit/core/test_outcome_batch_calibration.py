"""Tests for curated 30-case outcome calibration."""

import unittest
from pathlib import Path

from scripts.calibrate_outcome_batch import evaluate, load_cases


class TestOutcomeBatchCalibration(unittest.TestCase):
    def test_curated_batch_has_six_intents_and_reports_stability(self):
        cases = load_cases(Path("data/outcome_batch_rubric.json"))
        report = evaluate(cases)

        self.assertEqual(report["case_count"], 30)
        self.assertEqual(
            set(report["intent_counts"].values()),
            {5},
        )
        self.assertLessEqual(abs(report["mean_rubric_error"]), 0.15)
        self.assertFalse(report["stable_vs_0_8465"])
        self.assertLess(
            report["calibration_interval"][0],
            report["calibration_interval"][1],
        )


if __name__ == "__main__":
    unittest.main()
