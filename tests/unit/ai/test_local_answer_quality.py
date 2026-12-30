"""Tests for local Master Sommelier answer quality."""

import unittest
from pathlib import Path

from src.ai.agents.master_sommelier import MasterSommelierAgent
from scripts.evaluate_local_answer_quality import evaluate, load_cases


class TestLocalAnswerQuality(unittest.TestCase):
    def test_labeled_local_answers_meet_quality_markers(self):
        cases = load_cases(Path("data/local_answer_quality.json"))
        report = evaluate(cases)

        self.assertEqual(report["pass_rate"], 1.0)
        self.assertEqual(report["passed"], len(cases))

    def test_english_next_steps_is_a_status_request(self):
        agent = MasterSommelierAgent.__new__(MasterSommelierAgent)

        self.assertEqual(
            agent._analyze_intent("What are our next steps?"),
            "status_request",
        )


if __name__ == "__main__":
    unittest.main()
