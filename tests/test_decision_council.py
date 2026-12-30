from __future__ import annotations

import importlib
import json
import sys
import threading
import unittest
from pathlib import Path
from unittest import mock

OPERATOR_DIR = Path(__file__).resolve().parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

import main  # noqa: E402
from core.action_loader import discover_actions  # noqa: E402
from core.tool_policy import ALLOW, evaluate_policy  # noqa: E402

council = importlib.import_module("actions.decision_council")


class DecisionCouncilTests(unittest.TestCase):
    def _json(self, **overrides):
        data = {
            "stance": "conditional",
            "recommended_option": "Option A",
            "confidence": 0.78,
            "summary": "Pragmatic choice with a clear rollback path.",
            "pros": ["Simple to ship", "Reversible"],
            "cons": ["Needs one extra test"],
            "risks": ["Migration edge case"],
            "open_questions": ["Who owns rollout?"],
        }
        data.update(overrides)
        return json.dumps(data)

    def test_parallel_experts_and_moderator_return_structured_output(self):
        barrier = threading.Barrier(2)
        seen_roles = []
        lock = threading.Lock()

        def fake_call(system, user, timeout):
            if "executive decision council" in system:
                with lock:
                    seen_roles.append(user)
                barrier.wait(timeout=3)
                if "Principal Software Architect" in system:
                    return True, self._json(recommended_option="Option A", confidence=0.82), "MockLLM"
                return True, self._json(recommended_option="Option B", confidence=0.64), "MockLLM"
            if "neutral chair" in system:
                return True, json.dumps({
                    "recommended_option": "Option A",
                    "confidence": 0.74,
                    "rationale": "Architecture favors A while UX raises rollout conditions.",
                    "tradeoffs": ["A is simpler; B has better UX upside"],
                    "conditions": ["Clarify rollout ownership"],
                    "next_steps": ["Pilot A on one flow"],
                }), "MockLLM"
            return False, "unexpected prompt", "none"

        with mock.patch.object(council, "_call_llm", side_effect=fake_call):
            result = council.decision_council({
                "question": "Should we use Option A or Option B for the dashboard?",
                "options": ["Option A", "Option B"],
                "context": "Small team, two-week deadline.",
                "experts": ["architecture", "ux"],
                "language": "en",
            })

        self.assertEqual(len(seen_roles), 2)
        self.assertIn("DECISION COUNCIL SYNTHESIS", result)
        self.assertIn("Recommended option: Option A", result)
        self.assertIn("Trade-offs: A is simpler; B has better UX upside", result)
        self.assertIn("EXPERT SNAPSHOTS (2/2 answered, real LLM calls", result)
        self.assertIn("architecture [MockLLM]", result)
        self.assertIn("ux [MockLLM]", result)
        self.assertIn("Option B", result)

    def test_unparseable_expert_text_and_failed_moderator_fall_back(self):
        plain = "We should ship Option B because it reduces the onboarding step."

        def fake_call(system, user, timeout):
            if "executive decision council" in system:
                return True, plain, "MockLLM"
            return False, "moderator down", "none"

        with mock.patch.object(council, "_call_llm", side_effect=fake_call):
            result = council.decision_council({
                "question": "Option A oder Option B für das Design?",
                "options": ["Option A", "Option B"],
                "experts": ["ux"],
                "language": "de",
            })

        self.assertIn("DECISION-COUNCIL-SYNTHESE", result)
        self.assertIn("Moderator-Synthese nicht verfügbar", result)
        self.assertIn("Option B", result)
        self.assertIn("EXPERTEN-SNAPSHOTS (1/1 beantwortet, echte LLM-Aufrufe", result)

    def test_no_llm_route_reports_failure_without_inventing_answer(self):
        with mock.patch.object(
            council, "_call_llm", return_value=(False, "all routes down", "none")
        ):
            result = council.decision_council({
                "question": "Which architecture should we pick?",
                "experts": ["architecture"],
                "language": "en",
            })
        self.assertIn("Decision Council failed", result)
        self.assertIn("all routes down", result)
        self.assertNotIn("Recommended option", result)

    def test_empty_question_and_unknown_role_are_rejected(self):
        self.assertEqual(council.decision_council({"question": ""}, ), "Keine Entscheidungsfrage angegeben.")
        result = council.decision_council({
            "question": "What should we do?", "experts": ["wizard"], "language": "en",
        })
        self.assertIn("Unknown expert role", result)
        self.assertIn("architecture", result)

    def test_role_aliases_defaults_and_language_detection(self):
        self.assertEqual(
            council._normalize_roles("design, sicherheit, kosten, qa", "de"),
            ["ux", "security", "delivery", "qa"],
        )
        self.assertEqual(council._normalize_roles(None, "en"), list(council.DEFAULT_EXPERTS))
        self.assertEqual(council._normalize_language("", "Sollen wir A oder B nehmen?"), "de")
        self.assertEqual(council._normalize_language("", "Should we pick A or B?"), "en")
        self.assertEqual(council._normalize_language("en", "Sollen wir A nehmen?"), "en")

    def test_tool_is_discoverable_safe_and_routed(self):
        registry = discover_actions(
            OPERATOR_DIR / "actions",
            reserved_names={t["name"] for t in main.TOOL_DECLARATIONS},
            logger=lambda *_: None,
        )
        self.assertTrue(registry.has("decision_council"))
        self.assertEqual(evaluate_policy("decision_council", {"question": "x"}).action, ALLOW)
        decls = list(main.TOOL_DECLARATIONS) + registry.get_tool_declarations()
        selected = [
            d["name"] for d in main._select_tool_declarations(
                "Welche Architektur sollen wir wählen? Entscheidung mit Trade-offs.", decls
            )
        ]
        self.assertIn("decision_council", selected)
        self.assertIn("decision_council", main._CORE_TOOL_NAMES)
        self.assertIn("decision_council", main._LOOP_FOLLOWUP_TOOLS)


if __name__ == "__main__":
    unittest.main()
