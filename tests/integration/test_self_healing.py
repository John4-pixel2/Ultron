"""
Integration test for the self-healing loop.
"""

import unittest
from pathlib import Path
from unittest.mock import patch

from src.ai.system_auditor_agent import SystemAuditorAgent


class TestSelfHealing(unittest.TestCase):
    """
    Tests the full self-healing loop from detection to fix and verification.
    """

    def setUp(self):
        """
        Set up the test environment.
        """
        self.test_script_path = Path(__file__).parent / "test_script_for_healing.py"
        self.original_content = (
            "# AQUAL-Healthcheck\n\ndef health_check():\n    return True\n"
        )
        self.broken_content = (
            "# AQUAL-Healthcheck\n\ndef health_check():\n    return False\n"
        )
        with open(self.test_script_path, "w") as f:
            f.write(self.original_content)

    def tearDown(self):
        """
        Clean up the test environment.
        """
        if self.test_script_path.exists():
            self.test_script_path.unlink()

    @patch("src.ai.run_ai_debugger.AutomatedAIDebugger.propose_fix")
    def test_self_healing_loop(self, mock_propose_fix):
        """
        Test the full self-healing loop.
        """
        with open(self.test_script_path, "w") as f:
            f.write(self.broken_content)
        mock_propose_fix.return_value = (True, self.original_content)
        auditor = SystemAuditorAgent()
        auditor.discover_and_run_health_checks(directory="tests/integration")
        self.assertEqual(self.test_script_path.read_text(), self.original_content)
        mock_propose_fix.assert_called_once()


if __name__ == "__main__":
    unittest.main()
