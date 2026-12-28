"""Guards for the per-request LLM payload budget (free-tier TPM safety)."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

OPERATOR_DIR = Path(__file__).resolve().parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

import main  # noqa: E402
from core import llm_client  # noqa: E402
from core.action_loader import discover_actions  # noqa: E402


class PayloadBudgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        registry = discover_actions(
            OPERATOR_DIR / "actions",
            reserved_names={t["name"] for t in main.TOOL_DECLARATIONS},
            logger=lambda *_: None,
        )
        cls.decls = list(main.TOOL_DECLARATIONS) + registry.get_tool_declarations()

    def _selected(self, text: str) -> list[dict]:
        return main._select_tool_declarations(text, self.decls)

    def test_smalltalk_payload_stays_small(self):
        selected = self._selected("Hello Ultron can you hear me?")
        names = [d["name"] for d in selected]
        self.assertIn("sommelier_ask", names)
        self.assertIn("system_status", names)
        # Small talk must not drag in browser/code/git/vision tools.
        for heavy in ("browser_control", "code_helper", "git_sentinel", "file_controller", "screen_process"):
            self.assertNotIn(heavy, names)
        chars = len(json.dumps(selected, ensure_ascii=False))
        self.assertLess(chars, 6000, f"small-talk tools grew to {chars} chars (~{chars // 4} tok)")

    def test_smalltalk_briefing_skips_context_topics(self):
        small = main._load_project_briefing("Hello Ultron can you hear me?")
        project = main._load_project_briefing("Frag den Master Sommelier nach dem Projektwissen")
        self.assertLess(len(small), len(project))
        self.assertLess(len(small), 2500)

    def test_google_stt_language_mapping(self):
        self.assertEqual(main._google_stt_language("auto"), "de-DE")
        self.assertEqual(main._google_stt_language("de"), "de-DE")
        self.assertEqual(main._google_stt_language("en"), "en-US")
        self.assertEqual(main._google_stt_language("ru"), "ru-RU")
        self.assertEqual(main._google_stt_language("fr-FR"), "fr-FR")

    def test_whisper_silence_hallucinations_are_ignored(self):
        for sample in ("Thank you very much.", "Thanks for watching!", "  "):
            self.assertTrue(main._is_whisper_hallucination(sample))
        self.assertFalse(main._is_whisper_hallucination("Öffne den Browser"))
        self.assertFalse(main._is_whisper_hallucination("Thank you"))

    def test_pool_fallbacks_start_with_openrouter_bucket(self):
        self.assertEqual(llm_client._POOL_FALLBACK_MODELS[0], "auto")
        reasoning = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free"
        self.assertEqual(llm_client._POOL_FALLBACK_MODELS[-1], reasoning)


if __name__ == "__main__":
    unittest.main()
