"""Focused tests for the dynamic metrics dashboard."""

import unittest

from src.core.metrics_dashboard import MetricsDashboard


class TestMetricsDashboard(unittest.TestCase):
    def test_history_is_limited_to_configured_size(self):
        dashboard = MetricsDashboard(history_size=2)

        dashboard.update_trust_score(10.0)
        dashboard.update_trust_score(20.0)
        dashboard.update_trust_score(30.0)

        history = dashboard.get_historical_data("trust_score")
        self.assertEqual([point["value"] for point in history], [20.0, 30.0])

    def test_success_rate_uses_successful_task_count(self):
        dashboard = MetricsDashboard()

        dashboard.record_task_completion(True)
        dashboard.record_task_completion(False)
        dashboard.record_task_completion(True)

        data = dashboard.get_dashboard_data()
        self.assertEqual(data["total_tasks"], 3)
        self.assertEqual(data["successful_tasks"], 2)
        self.assertAlmostEqual(data["success_rate"], 2 / 3)

    def test_trends_are_calculated_from_historical_values(self):
        dashboard = MetricsDashboard()

        dashboard.update_trust_score(10.0)
        dashboard.update_trust_score(20.0)
        dashboard.update_response_time(500.0)
        dashboard.update_response_time(250.0)
        dashboard.record_task_completion(False)
        dashboard.record_task_completion(True)

        data = dashboard.get_dashboard_data()
        self.assertEqual(data["trust_trend"], "improving")
        self.assertEqual(data["response_trend"], "improving")
        self.assertEqual(data["success_trend"], "improving")

    def test_unknown_metric_returns_empty_history(self):
        dashboard = MetricsDashboard()

        self.assertEqual(dashboard.get_historical_data("unknown"), [])


if __name__ == "__main__":
    unittest.main()
