"""
Unit tests for the Supabase client.
"""

import os
import sys
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from unittest.mock import ANY, MagicMock, call, create_autospec, patch

PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
os.environ["SUPABASE_URL"] = "https://test.supabase.co"
os.environ["SUPABASE_KEY"] = "test-key"
from src.core.supabase_client import (
    ConnectionError,
    DatabaseError,
    QueryError,
    SupabaseClient,
)


def create_test_feedback():
    return {
        "rating": 5,
        "feedback": "Test feedback",
        "page": "/test",
        "session_id": "test-session-123",
        "user_agent": "test-agent",
        "screen_size": "1920x1080",
    }


def create_test_event():
    return {
        "event_type": "page_view",
        "metadata": {"key": "value"},
        "session_id": "test-session-123",
    }


class MockResponse:

    def __init__(self, data=None):
        self.data = data or {}

    def execute(self):
        return self

    def __getitem__(self, key):
        return self.data[key]

    def get(self, key, default=None):
        return self.data.get(key, default)

    def __getattr__(self, name):
        if name in ["select", "order", "limit", "insert"]:
            return self
        return self


class TestSupabaseClient(unittest.TestCase):
    """Test suite for SupabaseClient."""

    def setUp(self):
        """Set up test fixtures before each test method."""
        self.mock_client = MagicMock()
        self.patcher = patch(
            "src.core.supabase_client.create_client", return_value=self.mock_client
        )
        self.mock_create_client = self.patcher.start()
        self.client = SupabaseClient()
        self.mock_table = MagicMock()
        self.mock_client.table.return_value = self.mock_table
        self.success_response = MagicMock()
        self.success_response.data = [{"id": 1, "name": "Test", "active": True}]
        self.empty_response = MagicMock()
        self.empty_response.data = []
        self.mock_table.execute.return_value = self.success_response
        self.mock_table.select.return_value = self.mock_table
        self.mock_table.insert.return_value = self.mock_table
        self.mock_table.update.return_value = self.mock_table
        self.mock_table.delete.return_value = self.mock_table
        self.mock_table.eq.return_value = self.mock_table
        self.mock_table.order.return_value = self.mock_table
        self.mock_table.limit.return_value = self.mock_table
        self.mock_rpc_response = MagicMock()
        self.mock_rpc_response.data = 4.5
        self.mock_client.rpc.return_value = self.mock_rpc_response
        from src.core.metrics_manager import metrics_manager

        metrics_manager.metrics = {}
        self.mock_connection_test = MagicMock()
        self.mock_connection_test.data = [{"tablename": "test"}]

    def tearDown(self):
        """Clean up after each test method."""
        self.patcher.stop()

    def test_initialization(self):
        """Test client initialization with environment variables."""
        self.mock_create_client.assert_called_once_with(
            os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"]
        )
        self.assertTrue(self.client.is_available())

    def test_is_available(self):
        """Test the is_available method."""
        self.assertTrue(self.client.is_available())
        self.client.client = None
        self.assertFalse(self.client.is_available())

    def test_submit_feedback_success(self):
        """Test successful feedback submission."""
        mock_response = MockResponse([{"id": "123"}])
        mock_table = MagicMock()
        mock_table.insert.return_value = mock_response
        self.mock_client.table.return_value = mock_table
        test_feedback = create_test_feedback()
        result = self.client.submit_feedback(test_feedback)
        self.assertTrue(result)
        self.mock_client.table.assert_called_once_with("feedback")
        mock_table.insert.assert_called_once()

    def test_submit_feedback_failure(self):
        """Test failed feedback submission after all retries."""
        from requests.exceptions import RequestException

        test_feedback = create_test_feedback()
        mock_table = MagicMock()
        mock_insert = MagicMock()
        mock_table.insert.return_value = mock_insert
        mock_insert.execute.side_effect = RequestException("Test error")
        self.mock_client.table.return_value = mock_table

        def mock_retry_decorator(*args, **kwargs):

            def decorator(f):

                def wrapper(*f_args, **f_kwargs):
                    try:
                        return f(*f_args, **f_kwargs)
                    except RequestException as e:
                        raise QueryError(f"Query failed: {e}") from e

                return wrapper

            return decorator

        with patch.object(self.client, "is_available", return_value=True):
            with patch(
                "src.core.supabase_client.retry_on_failure", mock_retry_decorator
            ):
                with patch("src.core.supabase_client.logging") as mock_logging:
                    with self.assertRaises(QueryError) as cm:
                        self.client.submit_feedback.__wrapped__(
                            self.client, test_feedback
                        )
                    self.assertIn("Test error", str(cm.exception))
                    self.assertTrue(mock_logging.error.called)
                self.mock_client.table.assert_called_once_with("feedback")
                mock_table.insert.assert_called_once_with(test_feedback)
                mock_insert.execute.assert_called_once()
                self.mock_client.table.reset_mock()
                mock_table.insert.reset_mock()
                mock_insert.execute.reset_mock()

    def test_track_event_success(self):
        """Test successful event tracking."""
        mock_response = MockResponse([{"id": "event-123"}])
        mock_table = MagicMock()
        mock_table.insert.return_value = mock_response
        self.mock_client.table.return_value = mock_table
        test_event = create_test_event()
        result = self.client.track_event(test_event)
        self.assertTrue(result)
        self.mock_client.table.assert_called_once_with("analytics_events")
        mock_table.insert.assert_called_once()

    def test_track_event_failure(self):
        """Test failed event tracking."""
        self.mock_table.insert.return_value.execute.side_effect = Exception(
            "Test error"
        )
        test_event = create_test_event()
        self.mock_client.table.reset_mock()
        with patch("logging.Logger.error") as mock_logger:
            result = self.client.track_event(test_event)
            self.assertFalse(result)
            mock_logger.assert_called_once()
        self.mock_client.table.assert_called_once_with("analytics_events")

    def test_get_analytics_summary_success(self):
        """Test getting analytics summary successfully."""
        feedback_count_response = MagicMock()
        feedback_count_response.count = 10
        sessions_count_response = MagicMock()
        sessions_count_response.count = 5
        active_sessions_response = MagicMock()
        active_sessions_response.count = 3
        feedback_table = MagicMock()
        sessions_table = MagicMock()
        self.mock_client.table.side_effect = [
            feedback_table,
            sessions_table,
            sessions_table,
        ]
        feedback_select = MagicMock()
        sessions_select = MagicMock()
        feedback_table.select.return_value = feedback_select
        sessions_table.select.return_value = sessions_select
        feedback_select.execute.return_value = feedback_count_response
        sessions_select.execute.return_value = sessions_count_response
        mock_gt = MagicMock()
        mock_gt.execute.return_value = active_sessions_response
        sessions_select.gt.return_value = mock_gt
        mock_rpc = MagicMock()
        rpc_response = MagicMock()
        rpc_response.data = 4.5
        mock_rpc.execute.return_value = rpc_response
        self.mock_client.rpc.return_value = mock_rpc
        fixed_time = datetime(2023, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
        with patch("src.core.supabase_client.datetime") as mock_datetime, patch(
            "src.core.supabase_client.time.sleep"
        ):
            mock_datetime.now.return_value = fixed_time
            mock_datetime.side_effect = lambda *args, **kw: datetime(*args, **kw)
            summary = self.client.get_analytics_summary()
            self.assertGreaterEqual(mock_datetime.now.call_count, 1)
        expected_time = (fixed_time - timedelta(minutes=5)).isoformat()
        sessions_select.gt.assert_called_once_with("last_activity", expected_time)
        self.assertIsInstance(summary, dict)
        self.assertEqual(summary.get("total_feedback"), 10)
        self.assertEqual(summary.get("total_sessions"), 5)
        self.assertEqual(summary.get("active_sessions"), 3)
        self.assertEqual(summary.get("average_rating"), 4.5)
        self.assertEqual(summary.get("timestamp"), fixed_time.isoformat())
        self.assertEqual(self.mock_client.table.call_count, 3)
        self.assertEqual(self.mock_client.table.call_args_list[0][0][0], "feedback")
        self.assertEqual(self.mock_client.table.call_args_list[1][0][0], "sessions")
        self.assertEqual(self.mock_client.table.call_args_list[2][0][0], "sessions")

    def test_get_analytics_summary_failure(self):
        """Test getting analytics summary when there's an error."""
        mock_table = MagicMock()
        mock_table.select.side_effect = Exception("Test error")
        self.mock_client.table.return_value = mock_table
        summary = self.client.get_analytics_summary()
        self.assertEqual(summary, {})

    def test_get_recent_feedback(self):
        """Test getting recent feedback."""
        test_feedback = [
            {"id": "1", "rating": 5, "feedback": "Great!"},
            {"id": "2", "rating": 4, "feedback": "Good"},
        ]
        mock_response = MagicMock()
        mock_response.data = test_feedback
        mock_response.__iter__.side_effect = lambda: iter(test_feedback)
        mock_response.__getitem__.side_effect = lambda i: test_feedback[i]
        mock_limit = MagicMock()
        mock_limit.execute.return_value = mock_response
        mock_order = MagicMock()
        mock_order.limit.return_value = mock_limit
        mock_select = MagicMock()
        mock_select.order.return_value = mock_order
        mock_table = MagicMock()
        mock_table.select.return_value = mock_select
        self.mock_client.table.return_value = mock_table
        feedback = self.client.get_recent_feedback(limit=2)
        self.assertEqual(len(feedback), 2)
        self.assertEqual(feedback[0]["id"], "1")
        self.assertEqual(feedback[1]["id"], "2")
        mock_table.select.assert_called_once_with("*")
        mock_select.order.assert_called_once_with("created_at", desc=True)
        mock_order.limit.assert_called_once_with(2)

    def test_get_recent_feedback(self):
        """Test getting recent feedback."""
        test_feedback = [create_test_feedback() for _ in range(3)]
        mock_response = MockResponse(test_feedback)
        mock_table = MagicMock()
        mock_table.select.return_value = mock_table
        mock_table.order.return_value = mock_table
        mock_table.limit.return_value = mock_response
        self.mock_client.table.return_value = mock_table
        result = self.client.get_recent_feedback(limit=3)
        self.assertEqual(len(result), 3)
        self.mock_client.table.assert_called_once_with("feedback")
        mock_table.select.assert_called_once_with("*")
        mock_table.order.assert_called_once_with("created_at", desc=True)
        mock_table.limit.assert_called_once_with(3)

    def test_query_with_filters(self):
        """Test querying with filters."""
        test_data = [{"id": 1, "name": "Test", "active": True}]

        class MockResponse:

            def __init__(self, data):
                self.data = data

            def eq(self, *args, **kwargs):
                return self

            def select(self, *args, **kwargs):
                return self

            def execute(self):
                return self

        mock_response = MockResponse(test_data)
        mock_table = MagicMock()
        mock_table.select.return_value = mock_response
        self.mock_client.table.return_value = mock_table
        with patch(
            "src.core.supabase_client.retry_on_failure",
            lambda *args, **kwargs: lambda f: f,
        ):
            result = self.client.query("users", {"active": "eq.true"})
            self.assertEqual(result, test_data)
            self.mock_client.table.assert_called_once_with("users")
            mock_table.select.assert_called_once_with("*")
            mock_query_builder.eq.assert_called_once_with("active", "true")
            mock_query_builder.execute.assert_called_once()

    def test_insert_record(self):
        """Test inserting a record."""
        test_data = {"name": "Test", "active": True}
        self.mock_client.reset_mock()
        self.mock_table.reset_mock()
        result = self.client.insert("users", test_data)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["name"], "Test")
        self.assertTrue(result[0]["active"])
        self.mock_client.table.assert_called_once_with("users")
        self.mock_table.insert.assert_called_once_with(test_data)
        self.mock_table.execute.assert_called_once()

    def test_update_record(self):
        """Test updating a record."""
        test_data = {"name": "Updated User"}
        record_id = "test-id"
        mock_response = MagicMock()
        mock_response.data = [{"id": record_id, **test_data}]
        self.mock_table.update.return_value = self.mock_table
        self.mock_table.eq.return_value = self.mock_table
        self.mock_table.execute.return_value = mock_response
        self.mock_client.reset_mock()
        self.mock_table.reset_mock()
        result = self.client.update("users", test_data, record_id)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["name"], "Updated User")
        self.mock_client.table.assert_called_once_with("users")
        self.mock_table.update.assert_called_once_with(test_data)
        self.mock_table.eq.assert_called_once_with("id", record_id)
        self.mock_table.execute.assert_called_once()

    def test_connection_error_handling(self):
        """Test handling of connection errors."""
        from requests.exceptions import RequestException

        self.mock_table.select.side_effect = RequestException("Connection error")
        with self.assertRaises(QueryError):
            self.client.query("users")

    def test_reconnection_logic(self):
        """Test client reconnection logic."""
        self.client.client = None
        with patch.object(self.client, "_create_client", return_value=self.mock_client):
            result = self.client.reconnect()
            self.assertTrue(result)
            self.assertEqual(self.client._connection_retry_count, 0)

    def test_circuit_breaker_pattern(self):
        """Test that the circuit breaker pattern works as expected."""
        from requests.exceptions import RequestException

        if not hasattr(self.client, "_circuit_breaker"):
            self.skipTest("Circuit breaker not implemented in SupabaseClient")
        original_execute = self.mock_table.execute
        try:
            self.mock_table.execute.side_effect = RequestException("Temporary failure")
            for _ in range(4):
                with self.assertRaises(QueryError):
                    self.client.query("users")
            with self.assertRaises(RuntimeError) as cm:
                self.client.query("users")
            self.assertIn("circuit open", str(cm.exception).lower())
            self.mock_table.execute.side_effect = None
            with self.assertRaises(RuntimeError) as cm:
                self.client.query("users")
            self.assertIn("circuit open", str(cm.exception).lower())
        finally:
            self.client._circuit_breaker._failure_count = 0
            self.client._circuit_breaker._state = "closed"
            self.mock_table.execute = original_execute


class TestRetryLogic(unittest.TestCase):
    """Test the retry logic in the Supabase client."""

    def setUp(self):
        """Set up test fixtures."""
        self.client = MagicMock()
        self.patcher = patch(
            "src.core.supabase_client.create_client", return_value=self.client
        )
        self.mock_create_client = self.patcher.start()
        self.supabase = SupabaseClient()
        self.supabase.client = self.client
        self.mock_table = MagicMock()
        self.client.table.return_value = self.mock_table

    def tearDown(self):
        """Clean up after tests."""
        self.patcher.stop()

    def test_retry_on_transient_failure(self):
        """Test that the client retries on transient failures."""
        from postgrest.exceptions import APIError
        from requests.exceptions import RequestException

        mock_response = MagicMock()
        mock_response.data = [{"id": "test-id"}]
        self.mock_table.insert.return_value.execute.side_effect = [
            RequestException("Temporary network error"),
            APIError({"message": "Temporary API error"}),
            mock_response,
        ]
        with patch("src.core.supabase_client.logging") as mock_logging, patch(
            "src.core.supabase_client.time.sleep"
        ), patch("src.core.supabase_client.datetime") as mock_datetime:
            fixed_time = datetime(2023, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
            mock_datetime.now.return_value = fixed_time
            feedback_data = {"rating": 5, "comment": "Great!"}
            result = self.supabase.submit_feedback(feedback_data)
            self.assertTrue(
                result, "Expected submit_feedback to return True on success"
            )
            self.assertEqual(
                self.mock_table.insert.return_value.execute.call_count,
                3,
                "Expected 3 calls to execute (initial + 2 retries)",
            )
            call_args = self.mock_table.insert.call_args[0][0]
            self.assertEqual(call_args["rating"], 5, "Rating should be preserved")
            self.assertEqual(
                call_args["comment"], "Great!", "Comment should be preserved"
            )
            self.assertEqual(
                call_args["created_at"],
                fixed_time.isoformat(),
                "Should add a timestamp to the feedback",
            )
            warning_messages = [
                str(call[0][0]) for call in mock_logging.warning.call_args_list
            ]
            self.assertTrue(
                any(("Attempt" in msg for msg in warning_messages)),
                f"Expected warning about retry attempts, but got: {warning_messages}",
            )
            self.assertFalse(
                mock_logging.error.called,
                f"Expected no error logs, but got: {mock_logging.error.call_args_list}",
            )

    def test_give_up_after_max_retries(self):
        """Test that the client gives up after max retries."""
        from requests.exceptions import RequestException

        self.mock_table.select.return_value.order.return_value.limit.return_value.execute.side_effect = RequestException(
            "Persistent network error"
        )
        with patch("src.core.supabase_client.logging") as mock_logging, patch(
            "src.core.supabase_client.time.sleep"
        ):
            with self.assertRaises(RequestException):
                self.supabase.get_recent_feedback(5)
            warning_messages = [
                str(call[0][0]) for call in mock_logging.warning.call_args_list
            ]
            self.assertGreaterEqual(
                len(warning_messages), 1, "Expected at least one warning message"
            )
            self.assertTrue(
                any(("Attempt" in msg for msg in warning_messages)),
                f"Expected warning about retry attempts, but got: {warning_messages}",
            )
            self.assertTrue(mock_logging.error.called, "Expected an error to be logged")
            self.mock_table.select.assert_called_with("*")
            self.mock_table.select.return_value.order.assert_called_with(
                "created_at", desc=True
            )
            self.mock_table.select.return_value.order.return_value.limit.assert_called_with(
                5
            )
        self.assertEqual(
            self.mock_table.select.return_value.order.return_value.limit.return_value.execute.call_count,
            4,
            "Expected 4 calls to execute (initial + 3 retries)",
        )


if __name__ == "__main__":
    unittest.main()
