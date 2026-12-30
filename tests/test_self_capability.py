from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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
        self.assertTrue(main._is_self_capability_question(
            "Ultron can you recognize my screen?"))
        self.assertTrue(main._is_self_capability_question(
            "Kannst du den Bildschirm erkennen?"))
        self.assertFalse(main._is_self_capability_question(
            "Wie ist der Systemstatus?"))

    def test_context_includes_real_tool_names_only_for_self_questions(self):
        names = {"sommelier_ask", "system_status", "web_search"}
        asked = main._self_capability_context(
            "do you have self healing capabilities", names)
        self.assertIn("FACTUAL HONESTY", asked)
        self.assertIn("sommelier_ask", asked)
        self.assertIn("currently NOT built in", asked)
        self.assertIn("Never claim a capability is impossible", asked)
        self.assertIn("screen_process", asked)
        normal = main._self_capability_context("wie ist der status", names)
        self.assertIn("FACTUAL HONESTY", normal)
        self.assertNotIn("sommelier_ask", normal)

    def test_hindi_protocol_only_for_hindi_input(self):
        self.assertEqual(main._hindi_speech_context("Prüfe bitte den Bildschirm"), "")
        self.assertEqual(main._hindi_speech_context("hello Ultron can you see my screen"), "")
        self.assertIn("HINDI & BILINGUAL SPEECH PROTOCOL",
                      main._hindi_speech_context("haan Ultron kya tum helpful ho"))

    def test_pre_action_acknowledgment_matches_boss_language(self):
        live = object.__new__(main.JarvisLive)
        with mock.patch("memory.config_manager.get_user_name", return_value="Johannes"):
            de = live._get_pre_action_acknowledgment(
                "Bitte prüfe den Bildschirm", "screen_process", {})
            en = live._get_pre_action_acknowledgment(
                "please check the screen now", "screen_process", {})
        self.assertTrue(any(w in de for w in ("Einen Moment", "Bin dran")))
        self.assertNotIn("Sure", de)
        self.assertTrue("Sure" in en or "On it" in en)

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
