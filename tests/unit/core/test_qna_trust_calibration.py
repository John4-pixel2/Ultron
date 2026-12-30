"""Regression tests for labeled QnA trust calibration."""

import unittest
from pathlib import Path

from scripts.calibrate_qna_trust import evaluate, load_cases


class TestQnATrustCalibration(unittest.TestCase):
    def test_labeled_dataset_stays_within_mae_threshold(self):
        cases = load_cases(Path("data/qna_trust_calibration.json"))
        report = evaluate(cases)

        self.assertLessEqual(report["mean_absolute_error"], 15.0)
        self.assertEqual(report["case_count"], len(cases))


if __name__ == "__main__":
    unittest.main()
