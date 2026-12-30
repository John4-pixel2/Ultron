"""Tests for live metrics dashboard integration methods."""

import unittest

from src.dashboard.dynamic_metrics_dashboard import (
    DynamicMetricsDashboard,
    MetricType,
)


class TestDynamicMetricsDashboard(unittest.IsolatedAsyncioTestCase):
    async def test_records_qna_validation_and_response_time(self):
        dashboard = DynamicMetricsDashboard()

        await dashboard.record_qna_validation(82.5)
        await dashboard.record_llm_response_time(
            125.0,
            provider="master_sommelier",
        )

        self.assertEqual(
            dashboard.collector.current_metrics[MetricType.TRUST_SCORE],
            82.5,
        )
        self.assertEqual(
            dashboard.collector.current_metrics[MetricType.RESPONSE_TIME],
            125.0,
        )

    async def test_task_completion_updates_success_rate(self):
        dashboard = DynamicMetricsDashboard()

        await dashboard.record_task_completion(True)
        await dashboard.record_task_completion(False)

        self.assertEqual(
            dashboard.collector.current_metrics[MetricType.SUCCESS_RATE],
            50.0,
        )
        self.assertEqual(dashboard._task_total, 2)
        self.assertEqual(dashboard._task_successful, 1)


if __name__ == "__main__":
    unittest.main()
