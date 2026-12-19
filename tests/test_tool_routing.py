from __future__ import annotations

import sys
import unittest
from pathlib import Path

OPERATOR_DIR = Path(__file__).resolve().parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

import main  # noqa: E402
from core.action_loader import discover_actions  # noqa: E402


class ToolRoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        registry = discover_actions(
            OPERATOR_DIR / "actions",
            reserved_names={t["name"] for t in main.TOOL_DECLARATIONS},
            logger=lambda *_: None,
        )
        cls.decls = list(main.TOOL_DECLARATIONS) + registry.get_tool_declarations()

    def _selected(self, text: str) -> list[str]:
        return [d["name"] for d in main._select_tool_declarations(text, self.decls)]

    def test_german_qa_and_deploy_utterance_keeps_required_tools(self):
        selected = self._selected(
            "Prüfe die Seite, klicke Buttons, teste Fehler und deploye die App"
        )
        for name in (
            "sommelier_ask",
            "browser_control",
            "computer_control",
            "code_helper",
            "system_command",
            "git_sentinel",
        ):
            self.assertIn(name, selected)

    def test_german_page_check_selects_browser_tools(self):
        selected = self._selected(
            "Öffne die Webseite im Browser und prüfe ob der Login funktioniert"
        )
        self.assertIn("browser_control", selected)
        self.assertIn("computer_control", selected)
        self.assertIn("system_command", selected)

    def test_german_test_and_error_query_selects_code_and_shell(self):
        selected = self._selected("Führe die Tests aus und repariere den Fehler im Code")
        self.assertIn("code_helper", selected)
        self.assertIn("system_command", selected)

    def test_sommelier_question_always_has_sommelier_tools(self):
        selected = self._selected("Frag den Master Sommelier nach dem Projektwissen")
        self.assertIn("sommelier_ask", selected)
        self.assertIn("sommelier_swarm", selected)

    def test_prompt_and_briefing_wire_sommelier_and_qa_tools(self):
        briefing = (OPERATOR_DIR / "core" / "project_briefing.md").read_text(encoding="utf-8")
        prompt = (OPERATOR_DIR / "core" / "prompt.txt").read_text(encoding="utf-8")
        for token in ("sommelier_ask", "browser_control", "computer_control", "system_command", "git_sentinel"):
            self.assertIn(token, briefing)
            self.assertIn(token, prompt)
        self.assertIn("docs/PROJECT_KNOWLEDGE.md", briefing)
        limits = main._describe_limits(has_vision=True, has_mic=True)
        self.assertIn("standing knowledge", limits)
        self.assertIn("Never claim you have no project context", limits)
        self.assertNotIn("gone unless it was saved", limits)


if __name__ == "__main__":
    unittest.main()
