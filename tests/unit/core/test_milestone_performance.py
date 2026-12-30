"""Regression thresholds for critical milestone paths."""

import asyncio
import unittest

from scripts.benchmark_milestones import run_benchmarks


class TestMilestonePerformance(unittest.TestCase):
    def test_milestone_benchmark_thresholds(self):
        results = asyncio.run(
            run_benchmarks(
                parser_iterations=1000,
                qna_iterations=1000,
                chat_iterations=20,
            )
        )

        for result in results:
            with self.subTest(name=result.name):
                self.assertTrue(
                    result.passed,
                    f"{result.name} median {result.median_ms:.4f} ms "
                    f"exceeded threshold {result.threshold_ms:.4f} ms",
                )


if __name__ == "__main__":
    unittest.main()
