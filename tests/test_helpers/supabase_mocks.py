"""
Mock objects and test data for Supabase testing.
"""

from typing import Any, Dict, List
from unittest.mock import MagicMock


def create_mock_supabase_client() -> MagicMock:
    """Create a mock Supabase client with common methods."""
    mock_client = MagicMock()
    mock_table = MagicMock()
    mock_client.table.return_value = mock_table
    mock_table.insert.return_value.execute.return_value.data = [{"id": "123"}]
    mock_table.select.return_value.execute.return_value.data = []
    mock_table.update.return_value.eq.return_value.execute.return_value.data = [
        {"id": "123"}
    ]
    mock_table.delete.return_value.eq.return_value.execute.return_value.data = []
    return mock_client


def create_test_feedback() -> Dict[str, Any]:
    """Create a test feedback dictionary."""
    return {
        "rating": 5,
        "feedback": "Test feedback",
        "page": "/test",
        "session_id": "test_session_123",
        "user_agent": "test_script",
        "screen_size": "1920x1080",
    }


def create_test_event() -> Dict[str, Any]:
    """Create a test analytics event dictionary."""
    return {
        "event_type": "page_view",
        "metadata": {"path": "/test", "referrer": ""},
        "session_id": "test_session_123",
    }
