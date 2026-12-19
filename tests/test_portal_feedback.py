from __future__ import annotations

import sys
import unittest
from pathlib import Path

OPERATOR_DIR = Path(__file__).resolve().parent.parent
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

import mentor_portal  # noqa: E402


class FeedbackPageTests(unittest.TestCase):
    def test_german_page_explains_flow(self):
        html_text = mentor_portal.render_feedback(None, "de")
        self.assertIn("So wirkt dein Feedback", html_text)
        self.assertIn("gateway_chat.jsonl", html_text)
        self.assertIn("FreeLLM-Advisor", html_text)
        self.assertIn("Freigabe-Gate", html_text)
        self.assertNotIn("Dein Stand", html_text)

    def test_english_page_explains_flow(self):
        html_text = mentor_portal.render_feedback(None, "en")
        self.assertIn("How your feedback flows", html_text)
        self.assertIn("gateway_chat.jsonl", html_text)
        self.assertIn("FreeLLM advisor", html_text)
        self.assertIn("approval gate", html_text)

    def test_logged_in_user_sees_own_status(self):
        html_text = mentor_portal.render_feedback("nobody_here", "de")
        self.assertIn("Dein Stand", html_text)
        self.assertIn("Noch keine Nachrichten von dir protokolliert.", html_text)


if __name__ == "__main__":
    unittest.main()
