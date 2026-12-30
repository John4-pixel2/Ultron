"""
Unit tests for the SupabaseClient.
"""

import unittest
from unittest.mock import MagicMock, patch

from src.core.supabase_client import APIError, SupabaseClient


class TestSupabaseClient(unittest.TestCase):
    """
    Tests for the SupabaseClient.
    """

    @patch("src.core.supabase_client.create_client")
    def setUp(self, mock_create_client):
        """
        Set up a mock Supabase client for each test.
        """
        self.mock_client = MagicMock()
        mock_create_client.return_value = self.mock_client
        self.client = SupabaseClient()

    def test_initialization(self):
        """
        Test that the SupabaseClient initializes correctly.
        """
        self.assertIsNotNone(self.client)
        self.mock_client.table.assert_not_called()

    def test_get_all_accounts_data_success(self):
        """
        Test successful retrieval of all accounts data.
        """
        mock_response = MagicMock()
        mock_response.data = [{"id": 1, "name": "Test Account"}]
        self.mock_client.table.return_value.select.return_value.execute.return_value = (
            mock_response
        )
        accounts_data = self.client.get_all_accounts_data()
        self.assertEqual(accounts_data, [{"id": 1, "name": "Test Account"}])
        self.mock_client.table.assert_called_with("accounts")
        self.mock_client.table.return_value.select.assert_called_with("*")

    def test_get_all_accounts_data_failure(self):
        """
        Test failure to retrieve all accounts data.
        """
        self.mock_client.table.return_value.select.return_value.execute.side_effect = (
            APIError("Test API Error")
        )
        accounts_data = self.client.get_all_accounts_data()
        self.assertEqual(accounts_data, [])
        self.mock_client.table.assert_called_with("accounts")

    def test_save_all_accounts_data_success(self):
        """
        Test successful saving of all accounts data.
        """
        accounts_data = [{"id": 1, "name": "Test Account"}]
        result = self.client.save_all_accounts_data(accounts_data)
        self.assertTrue(result)
        self.mock_client.table.assert_any_call("accounts")
        self.mock_client.table.return_value.delete.return_value.neq.return_value.execute.assert_called_once()
        self.mock_client.table.return_value.insert.return_value.execute.assert_called_once_with(
            accounts_data
        )

    def test_save_all_accounts_data_failure(self):
        """
        Test failure to save all accounts data.
        """
        self.mock_client.table.return_value.insert.return_value.execute.side_effect = (
            APIError("Test API Error")
        )
        accounts_data = [{"id": 1, "name": "Test Account"}]
        result = self.client.save_all_accounts_data(accounts_data)
        self.assertFalse(result)
        self.mock_client.table.assert_any_call("accounts")

    def test_submit_feedback_success(self):
        """
        Test successful submission of feedback.
        """
        feedback_data = {"rating": 5, "comment": "Great service!"}
        result = self.client.submit_feedback(feedback_data)
        self.assertTrue(result)
        self.mock_client.table.assert_called_with("feedback")
        self.mock_client.table.return_value.insert.assert_called_once()

    def test_track_event_success(self):
        """
        Test successful tracking of an event.
        """
        event_data = {"event_name": "login", "user_id": "123"}
        result = self.client.track_event(event_data)
        self.assertTrue(result)
        self.mock_client.table.assert_called_with("analytics_events")
        self.mock_client.table.return_value.insert.assert_called_once()

    def test_get_analytics_summary_success(self):
        """
        Test successful retrieval of analytics summary.
        """
        self.mock_client.table.return_value.select.return_value.execute.return_value.count = (
            10
        )
        self.mock_client.rpc.return_value.execute.return_value.data = 4.5
        summary = self.client.get_analytics_summary()
        self.assertEqual(summary["total_feedback"], 10)
        self.assertEqual(summary["average_rating"], 4.5)

    def test_get_recent_feedback_success(self):
        """
        Test successful retrieval of recent feedback.
        """
        mock_response = MagicMock()
        mock_response.data = [{"id": 1, "comment": "Recent feedback"}]
        self.mock_client.table.return_value.select.return_value.order.return_value.limit.return_value.execute.return_value = (
            mock_response
        )
        feedback = self.client.get_recent_feedback(limit=5)
        self.assertEqual(feedback, [{"id": 1, "comment": "Recent feedback"}])
        self.mock_client.table.assert_called_with("feedback")
        self.mock_client.table.return_value.select.return_value.order.return_value.limit.assert_called_with(
            5
        )


if __name__ == "__main__":
    unittest.main()
