from __future__ import annotations

import importlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

OPERATOR_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = OPERATOR_DIR.parent
for path in (OPERATOR_DIR, PROJECT_ROOT):
    if str(path) not in sys.path:
        sys.path.append(str(path))

import core.sommelier_bridge as bridge  # noqa: E402

sommelier_ask_action = importlib.import_module("actions.sommelier_ask")


class SommelierBridgeTests(unittest.TestCase):
    def test_prefers_curated_project_knowledge(self):
        with mock.patch.object(bridge, "ask_curated", return_value=(True, "Projektantwort")) as curated, \
                mock.patch.object(bridge, "ask_api") as api, \
                mock.patch.object(bridge, "ask_free_llm") as free_llm:
            ok, text, source = bridge.ask_sommelier("Wie ist die Architektur?")
        self.assertTrue(ok)
        self.assertEqual(text, "Projektantwort")
        self.assertEqual(source, "Master Sommelier Projektwissen")
        curated.assert_called_once()
        api.assert_not_called()
        free_llm.assert_not_called()

    def test_falls_back_to_api_when_curated_fails(self):
        with mock.patch.object(bridge, "ask_curated", return_value=(False, "offline")), \
                mock.patch.object(bridge, "ask_api", return_value=(True, "API-Antwort")) as api, \
                mock.patch.object(bridge, "ask_free_llm") as free_llm:
            ok, text, source = bridge.ask_sommelier("Frage")
        self.assertTrue(ok)
        self.assertEqual(text, "API-Antwort")
        self.assertEqual(source, "Master Sommelier API")
        api.assert_called_once()
        free_llm.assert_not_called()

    def test_falls_back_to_free_llm_and_reports_all_errors(self):
        with mock.patch.object(bridge, "ask_curated", return_value=(False, "c-err")), \
                mock.patch.object(bridge, "ask_api", return_value=(False, "a-err")), \
                mock.patch.object(bridge, "ask_free_llm", return_value=(True, "LLM-Antwort")):
            ok, text, source = bridge.ask_sommelier("Frage")
        self.assertTrue(ok)
        self.assertEqual(text, "LLM-Antwort")
        self.assertIn("FreeLLM", source)

        with mock.patch.object(bridge, "ask_curated", return_value=(False, "c-err")), \
                mock.patch.object(bridge, "ask_api", return_value=(False, "a-err")), \
                mock.patch.object(bridge, "ask_free_llm", return_value=(False, "f-err")):
            ok, text, source = bridge.ask_sommelier("Frage")
        self.assertFalse(ok)
        self.assertEqual(source, "keiner")
        self.assertIn("c-err", text)
        self.assertIn("a-err", text)
        self.assertIn("f-err", text)

    def test_curated_uses_run_sommelier_chat_result(self):
        with mock.patch(
            "swarm.sommelier_chat.run_sommelier_chat",
            return_value={"success": True, "answer": "Kuratiertes Wissen"},
        ) as run_chat:
            ok, text = bridge.ask_curated("Was ist das Projekt?", project_root=PROJECT_ROOT)
        self.assertTrue(ok)
        self.assertEqual(text, "Kuratiertes Wissen")
        run_chat.assert_called_once()

    def test_action_logs_and_reports_source(self):
        player = mock.Mock()
        with mock.patch.object(
            bridge,
            "ask_sommelier",
            return_value=(True, "Antwort", "Master Sommelier Projektwissen"),
        ):
            result = sommelier_ask_action.sommelier_ask(
                {"question": "Wie ist die Architektur?"}, player=player
            )
        self.assertIn("Antwort", result)
        self.assertIn("Master Sommelier Projektwissen", result)
        player.write_log.assert_called_once()

    def test_empty_question_does_not_call_bridge(self):
        with mock.patch.object(bridge, "ask_sommelier") as ask:
            self.assertEqual(sommelier_ask_action.sommelier_ask({"question": ""}), "Keine Frage angegeben.")
        ask.assert_not_called()

    def test_extract_text_handles_dicts_and_strings(self):
        self.assertEqual(bridge._extract_text("direkt"), "direkt")
        self.assertEqual(bridge._extract_text({"response": "aus dict"}), "aus dict")
        self.assertEqual(bridge._extract_text({"success": True}), "")


if __name__ == "__main__":
    unittest.main()
