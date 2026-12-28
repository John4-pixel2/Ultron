from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

OPERATOR_DIR = Path(__file__).resolve().parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

import main  # noqa: E402


class SelfCapabilityTests(unittest.TestCase):
    def test_detects_self_capability_question(self):
        self.assertTrue(main._is_self_capability_question(
            "Ultron do you have self healing capabilities"))
        self.assertTrue(main._is_self_capability_question(
            "Kannst du dich selbst heilen?"))
        self.assertFalse(main._is_self_capability_question(
            "Wie ist der Systemstatus?"))

    def test_context_includes_real_tool_names_only_for_self_questions(self):
        names = {"sommelier_ask", "system_status", "web_search"}
        asked = main._self_capability_context(
            "do you have self healing capabilities", names)
        self.assertIn("FACTUAL HONESTY", asked)
        self.assertIn("sommelier_ask", asked)
        self.assertIn("currently NOT built in", asked)
        normal = main._self_capability_context("wie ist der status", names)
        self.assertIn("FACTUAL HONESTY", normal)
        self.assertNotIn("sommelier_ask", normal)

    def test_watchdog_graceful_marker_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            marker = Path(d) / ".watchdog_graceful"
            old = main._WATCHDOG_GRACEFUL_MARKER
            try:
                main._WATCHDOG_GRACEFUL_MARKER = marker
                main._clear_watchdog_graceful()
                self.assertFalse(marker.exists())
                main._mark_watchdog_graceful()
                self.assertTrue(marker.exists())
                main._clear_watchdog_graceful()
                self.assertFalse(marker.exists())
            finally:
                main._WATCHDOG_GRACEFUL_MARKER = old


if __name__ == "__main__":
    unittest.main()
