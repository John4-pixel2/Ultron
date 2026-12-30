"""Tests for real outcome learning and trust calibration."""

import tempfile
import unittest
from pathlib import Path

from src.core.outcome_learning_pipeline import OutcomeLearningPipeline


class TestOutcomeLearningPipeline(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = Path(self.temp_dir.name) / "outcomes.jsonl"
        self.pipeline = OutcomeLearningPipeline(
            persistence_path=self.path,
            minimum_labeled_samples=3,
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_records_interaction_and_labels_outcome(self):
        interaction_id = self.pipeline.record_interaction(
            question="What are the next steps?",
            answer="Run the trust calibration.",
            predicted_trust_score=80.0,
            response_time_ms=25.0,
            provider="local",
        )

        updated = self.pipeline.record_outcome(
            interaction_id,
            actual_success=1.0,
            human_correction="No correction needed",
        )

        self.assertTrue(updated)
        stats = self.pipeline.get_stats()
        self.assertEqual(stats["labeled_interactions"], 1)
        self.assertEqual(stats["success_rate"], 1.0)
        self.assertEqual(stats["provider_stats"]["local"]["success_rate"], 1.0)
        self.assertEqual(
            stats["provider_stats"]["local"]["mean_response_time_ms"],
            25.0,
        )
        self.assertEqual(len(stats["calibration_interval"]), 2)
        self.assertGreaterEqual(stats["calibration_interval"][0], 0.0)
        self.assertLessEqual(stats["calibration_interval"][1], 2.0)

    def test_calibration_requires_minimum_labeled_samples(self):
        for success in (1.0, 1.0, 0.0):
            interaction_id = self.pipeline.record_interaction(
                question="Question",
                answer="Answer",
                predicted_trust_score=80.0,
                response_time_ms=10.0,
                provider="groq",
            )
            self.pipeline.record_outcome(interaction_id, success)

        stats = self.pipeline.get_stats()
        self.assertTrue(stats["calibration_ready"])
        self.assertAlmostEqual(stats["calibration_factor"], 0.8333, places=3)
        self.assertEqual(
            self.pipeline.calibrate_trust_score(80.0),
            66.66,
        )

    def test_bootstrap_interval_and_intent_factor(self):
        for index, success in enumerate((1.0, 1.0, 0.5, 0.5, 0.0)):
            interaction_id = self.pipeline.record_interaction(
                question=f"Question {index}",
                answer="Answer",
                predicted_trust_score=80.0,
                response_time_ms=10.0,
                provider="local",
                intent="status_request",
            )
            self.pipeline.record_outcome(interaction_id, success)

        stats = self.pipeline.get_stats()
        self.assertEqual(
            stats["intent_stats"]["status_request"]["labeled_interactions"],
            5,
        )
        self.assertEqual(
            stats["intent_stats"]["status_request"]["calibration_factor"],
            0.75,
        )
        self.assertLess(
            stats["calibration_interval"][0],
            stats["calibration_interval"][1],
        )
        self.assertTrue(
            self.pipeline.is_calibration_stable(
                reference_factor=stats["calibration_factor"],
                tolerance=0.05,
            )
        )

    def test_unknown_interaction_does_not_change_data(self):
        updated = self.pipeline.record_outcome(
            "unknown",
            actual_success=1.0,
        )

        self.assertFalse(updated)
        self.assertEqual(self.pipeline.get_stats()["total_interactions"], 0)

    def test_rejects_out_of_range_outcome(self):
        with self.assertRaises(ValueError):
            self.pipeline.record_outcome(
                "unknown",
                actual_success=1.5,
            )


if __name__ == "__main__":
    unittest.main()
