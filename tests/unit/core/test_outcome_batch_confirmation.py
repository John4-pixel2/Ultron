"""Tests for human confirmation of the 30-case outcome batch."""

import tempfile
import unittest
from pathlib import Path

from scripts.confirm_outcome_batch import (
    build_template,
    confirm,
    validate_confirmation,
)
from scripts.calibrate_outcome_batch import load_cases


class TestOutcomeBatchConfirmation(unittest.TestCase):
    def setUp(self):
        self.cases = load_cases(Path("data/outcome_batch_rubric.json"))

    def test_template_is_not_auto_approved(self):
        template = build_template(self.cases)

        self.assertFalse(template["approved"])
        self.assertEqual(template["reviewer"], "")
        self.assertEqual(len(template["case_confirmations"]), 30)

    def test_valid_human_confirmation_produces_report(self):
        confirmation = build_template(self.cases)
        confirmation.update(
            reviewer="human-reviewer",
            confirmed_at="2026-12-15T00:00:00",
            approved=True,
        )

        report = confirm(self.cases, confirmation)

        self.assertEqual(report["status"], "human-confirmed")
        self.assertEqual(report["case_count"], 30)
        self.assertIn("calibration_factor", report)

    def test_incomplete_confirmation_is_rejected(self):
        confirmation = build_template(self.cases)
        confirmation["case_confirmations"].pop()

        with self.assertRaises(ValueError):
            validate_confirmation(self.cases, confirmation)

    def test_unapproved_confirmation_is_rejected(self):
        confirmation = build_template(self.cases)

        with self.assertRaises(ValueError):
            validate_confirmation(self.cases, confirmation)


if __name__ == "__main__":
    unittest.main()
