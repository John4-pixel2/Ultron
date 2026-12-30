"""
Integration tests for Supabase operations.
These tests require a running Supabase instance with the correct schema.
"""

import os
import sys
import unittest
import uuid
from datetime import datetime, timedelta
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.core.supabase_client import SupabaseClient, get_db_client

from tests.test_helpers.supabase_mocks import create_test_event, create_test_feedback


class TestSupabaseIntegration(unittest.TestCase):
    """Integration tests for Supabase operations."""

    @classmethod
    def setUpClass(cls):
        """Set up test data and client."""
        cls.client: SupabaseClient = get_db_client()
        if not cls.client or not cls.client.is_available():
            raise unittest.SkipTest(
                "Skipping integration tests - Supabase client not available"
            )
        cls.test_session_id = f"test_session_{uuid.uuid4().hex[:8]}"
        cls.test_feedback = create_test_feedback()
        cls.test_feedback["session_id"] = cls.test_session_id
        cls.test_event = create_test_event()
        cls.test_event["session_id"] = cls.test_session_id

    def test_01_connection(self):
        """Test that we can connect to Supabase."""
        self.assertTrue(self.client.is_available())

    def test_02_submit_feedback(self):
        """Test submitting feedback to Supabase."""
        result = self.client.submit_feedback(self.test_feedback)
        self.assertTrue(result, "Failed to submit feedback")

    def test_03_get_recent_feedback(self):
        """Test retrieving recent feedback."""
        self.client.submit_feedback(self.test_feedback)
        recent = self.client.get_recent_feedback(limit=1)
        self.assertIsInstance(recent, list)
        if recent:
            self.assertIn("rating", recent[0])

    def test_04_track_event(self):
        """Test tracking an analytics event."""
        result = self.client.track_event(self.test_event)
        self.assertTrue(result, "Failed to track event")

    def test_05_get_analytics_summary(self):
        """Test getting analytics summary."""
        summary = self.client.get_analytics_summary()
        self.assertIsInstance(summary, dict)
        self.assertIn("total_feedback", summary)
        self.assertIn("average_rating", summary)

    def test_06_cleanup_test_data(self):
        """Clean up test data from the database."""
        pass


if __name__ == "__main__":
    from dotenv import load_dotenv

    env_path = PROJECT_ROOT / ".sandbox" / ".env"
    if env_path.exists():
        load_dotenv(env_path)
    unittest.main()
