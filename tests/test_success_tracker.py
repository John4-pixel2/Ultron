"""
Tests für den SuccessTracker (JSON-Event-Storage und Knowledge-Base-Trigger).
"""

import json
import os
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import ANY, patch

PROJECT_ROOT = os.path.dirname(os.path.abspath(os.path.join(__file__, os.pardir)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from src.ai.success_tracker import SuccessTracker


class TestSuccessTracker(unittest.TestCase):
    """Test suite for the SuccessTracker class."""

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.storage_path = Path(self.temp_dir.name) / "tracker_events.json"
        self.tracker = SuccessTracker(storage_path=self.storage_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_records_and_persists_events(self):
        self.tracker.record_agent_event("Builder", "build", True, {"duration": 1.23})
        self.tracker.record_agent_event("Tester", "test", False, {"failed": 3})
        self.assertTrue(self.storage_path.exists())
        with open(self.storage_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(len(data), 2)
        self.assertEqual(data[0]["agent_name"], "Builder")
        self.assertEqual(data[0]["event_type"], "build")
        self.assertTrue(data[0]["success"])
        self.assertEqual(data[1]["agent_name"], "Tester")
        self.assertEqual(data[1]["event_type"], "test")
        self.assertFalse(data[1]["success"])

    def test_success_rate_overall_and_by_type(self):
        self.tracker.record_agent_event("Tester", "test", True)
        self.tracker.record_agent_event("Tester", "test", False)
        self.tracker.record_agent_event("Builder", "build", True)
        self.assertAlmostEqual(self.tracker.get_agent_success_rate("Tester"), 50.0)
        self.assertAlmostEqual(self.tracker.get_agent_success_rate("Builder"), 100.0)

    @patch("src.ai.success_tracker.add_interaction")
    def test_successful_fix_triggers_knowledge_base(self, mock_save_interaction):
        details = {"instruction": "Fix typo", "suggested_content": "print('hello')"}
        self.tracker.record_agent_event("Developer", "code_fix_proposal", True, details)
        mock_save_interaction.assert_called_once_with(
            interaction_id=ANY,
            text="Fix typo",
            metadata={
                "solution_code": "print('hello')",
                "agent": "Developer",
                "task": "code_fix_proposal",
            },
        )

    @patch("src.ai.success_tracker.add_interaction")
    def test_non_success_or_non_code_fix_does_not_trigger_kb(
        self, mock_save_interaction
    ):
        self.tracker.record_agent_event("Developer", "code_fix_proposal", False, {})
        self.tracker.record_agent_event("Builder", "build", True, {})
        mock_save_interaction.assert_not_called()


if __name__ == "__main__":
    unittest.main()
