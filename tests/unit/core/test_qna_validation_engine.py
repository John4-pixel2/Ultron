"""Focused tests for the QnA validation engine."""

import unittest

from src.core.qna_validation_engine import QnAValidationEngine


class TestQnAValidationEngine(unittest.TestCase):
    def setUp(self):
        self.engine = QnAValidationEngine()

    def test_validation_records_history_and_returns_bounded_score(self):
        result = self.engine.validate(
            "What does the validation engine do?",
            "It validates answers. It provides a trust score and recommendations.",
        )

        self.assertGreaterEqual(result.trust_score, 0.0)
        self.assertLessEqual(result.trust_score, 100.0)
        self.assertEqual(len(self.engine.validation_history), 1)
        self.assertEqual(self.engine.trust_score_history, [result.trust_score])

    def test_trust_score_uses_historical_smoothing(self):
        first = self.engine.validate(
            "Explain the system.",
            "The system validates answers. It gives clear scores.",
        )
        second = self.engine.validate("Explain the system.", "The system.")

        self.assertNotEqual(first.trust_score, second.trust_score)
        self.assertAlmostEqual(
            second.trust_score,
            0.3 * (second.overall_score * 100)
            + 0.7 * first.trust_score,
        )

    def test_trust_report_reflects_validation_count_and_trend(self):
        self.engine.validate(
            "Explain the system.",
            "The system validates answers. It gives clear scores.",
        )
        self.engine.validate(
            "Explain the system.",
            "The system validates answers. It gives clear scores.",
        )

        report = self.engine.get_trust_report()

        self.assertEqual(report["total_validations"], 2)
        self.assertEqual(report["latest_trust_score"], self.engine.trust_score_history[-1])
        self.assertEqual(report["trend"], "stable")

    def test_low_relevance_returns_directness_recommendation(self):
        result = self.engine.validate(
            "How does authentication work?",
            "The weather is sunny.",
        )

        self.assertIn(
            "Address the question more directly",
            result.recommendations,
        )

    def test_cross_language_next_steps_overlap_is_relevant(self):
        result = self.engine.validate(
            "What are our next steps?",
            "Nächster konkreter Schritt: Die offene Aufgabe prüfen.",
        )

        relevance = next(
            score
            for score in result.criterion_scores
            if score.criterion.value == "relevance"
        )
        self.assertGreater(relevance.score, 0.0)


if __name__ == "__main__":
    unittest.main()
