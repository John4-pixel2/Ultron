from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

OPERATOR_DIR = Path(__file__).resolve().parents[1]
GOLDEN_PATH = OPERATOR_DIR / "tests" / "golden_qna.json"
QNA_EVAL_PATH = OPERATOR_DIR / "scripts" / "qna_eval.py"
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

from unittest import mock

import gateway  # noqa: E402


def _load_qna_eval():
    spec = importlib.util.spec_from_file_location("qna_eval", QNA_EVAL_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class ContextGatewayTest(unittest.TestCase):
    def test_briefing_map_is_compact(self):
        text = (OPERATOR_DIR / "core" / "project_briefing.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(text.strip()), gateway.CONTEXT_MAP_CHARS)

    def test_all_topic_files_exist_and_fit_cap(self):
        self.assertEqual(
            set(gateway._TOPIC_KEYWORDS),
            {
                "mentor_portal",
                "swarm_approvals",
                "auth_supabase",
                "llm_language",
                "masterschool",
            },
        )
        for name in gateway._TOPIC_KEYWORDS:
            path = gateway.CONTEXT_DIR / f"{name}.md"
            self.assertTrue(path.exists(), f"fehlt: {path}")
            self.assertLessEqual(
                len(path.read_text(encoding="utf-8").strip()),
                gateway.CONTEXT_TOPIC_CHARS,
            )

    def test_topic_selection_per_topic(self):
        cases = {
            "mentor_portal": "Was macht das Mentor-Portal mit Login, AGB und Tailscale?",
            "swarm_approvals": "Wie laufen Swarm-Freigaben mit HUD-Confirm und Zyklus?",
            "auth_supabase": "Wie sind Auth, JWT, CORS und Supabase mit RLS abgesichert?",
            "llm_language": "Wie funktioniert der LLM-Fallback bei 429, Cooldown und Ollama?",
            "masterschool": "Was ist der Stand bei Masterschool und CrewAI oder Hermes?",
        }
        for expected, question in cases.items():
            with self.subTest(expected=expected):
                self.assertIn(expected, gateway._select_context_topics(question))

    def test_generic_question_loads_only_map(self):
        prompt = gateway._system_prompt(question="Wie ist der allgemeine Projektstatus?")
        self.assertIn("PROJEKT-MAP", prompt)
        self.assertNotIn("[THEMA:", prompt)

    def test_english_mentor_prompt_and_addressing(self):
        prompt = gateway._system_prompt(
            lang="en",
            mentor_name="Jane Doe",
            question="How does the mentor portal work with Tailscale?",
        )
        self.assertIn("You are Ultron", prompt)
        self.assertIn("Master Jane Doe", prompt)
        self.assertIn("agb_acceptances.jsonl", prompt)

    def test_stable_context_before_live_state(self):
        original_live = gateway._live_context
        gateway._live_context = lambda: "LIVE-MARKER"
        try:
            prompt = gateway._system_prompt(
                question="Wie laufen Swarm-Freigaben mit HUD-Confirm?"
            )
        finally:
            gateway._live_context = original_live
        self.assertIn("LIVE-MARKER", prompt)
        self.assertLess(prompt.index("Projekt-Kontext:"), prompt.index("LIVE-MARKER"))

    def test_read_text_cache_identity_and_invalidation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "topic.md"
            path.write_text("erste Version", encoding="utf-8")
            key = str(path)
            try:
                first = gateway._read_text_cached(path)
                second = gateway._read_text_cached(path)
                self.assertEqual(first, "erste Version")
                self.assertEqual(second, first)
                st1 = path.stat()
                path.write_text("zweite Version", encoding="utf-8")
                os.utime(path, ns=(st1.st_atime_ns, st1.st_mtime_ns + 1_000_000))
                third = gateway._read_text_cached(path)
                self.assertEqual(third, "zweite Version")
            finally:
                with gateway._text_cache_lock:
                    gateway._text_cache.pop(key, None)

    def test_chat_page_has_command_legend(self):
        page = gateway._PAGE
        for needle in (
            "Befehlslegende",
            "Master Sommelier befragen",
            "Hey Jarvis",
            "sommelier_swarm",
            "Coding-Modus",
            "Protocol lockdown",
            "/purge",
            "Read-only Q&amp;A",
            'id="sm"',
            "sm.checked?'/dialog':'/ask'",
        ):
            self.assertIn(needle, page)

    def test_ask_ultron_checkbox_consults_sommelier_for_any_question(self):
        question = "Was ist die Hauptstadt von Nirgendwo?"
        with mock.patch.object(gateway, "_consult_sommelier", return_value="Belegter Fakt") as consult, \
             mock.patch.object(gateway, "call_unified", return_value={"content": "Antwort"}) as llm:
            _, _, consulted = gateway.ask_ultron(question, with_sommelier=False)
            self.assertFalse(consulted)
            consult.assert_not_called()

            _, _, consulted = gateway.ask_ultron(question, with_sommelier=True)
            self.assertTrue(consulted)
            consult.assert_called_once_with(question)
            system = llm.call_args.kwargs["system"]
            self.assertIn("Belegter Fakt", system)
            self.assertIn("erfinde nichts hinzu", system)


class QnaEvalTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qna_eval = _load_qna_eval()

    def test_golden_prompt_coverage_is_complete(self):
        result = self.qna_eval.evaluate_prompt(GOLDEN_PATH)
        failed = [
            (case["id"], case["failed_checks"])
            for case in result["cases"]
            if not case["passed"]
        ]
        self.assertEqual(failed, [])
        self.assertEqual(result["passed_cases"], result["total_cases"])
        self.assertEqual(result["score_pct"], 100.0)
        self.assertFalse(result["low_coverage"])

    def test_prompt_only_writes_latest_and_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            result = self.qna_eval.evaluate_prompt(GOLDEN_PATH)
            out_path = self.qna_eval.write_result(result, out_dir)
            self.assertTrue(out_path.exists())
            self.assertEqual(out_path.name, "qna_prompt_latest.json")
            saved = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["mode"], "prompt-only")
            history = (out_dir / "qna_history.jsonl").read_text(encoding="utf-8")
            self.assertEqual(len(history.strip().splitlines()), 1)

    def test_low_coverage_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            golden = Path(tmp) / "golden.json"
            golden.write_text(
                json.dumps(
                    [
                        {
                            "id": "broken",
                            "question": "Wie sind Swarm-Freigaben mit Confirm?",
                            "expected_topics": ["swarm_approvals"],
                            "must_include": ["gibt-es-nicht-im-prompt"],
                        }
                    ]
                ),
                encoding="utf-8",
            )
            result = self.qna_eval.evaluate_prompt(golden)
            self.assertTrue(result["low_coverage"])
            self.assertEqual(result["low_cases"], ["broken"])
            self.assertLess(result["score"], 1.0)
            self.assertEqual(result["cases"][0]["failed_checks"], ["include:gibt-es-nicht-im-prompt"])


if __name__ == "__main__":
    unittest.main()
