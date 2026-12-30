"""
Unit tests for the DatabaseAgent.

These tests use mocking to simulate the Supabase client, allowing us to test
the agent's logic for the AI Component Registry without a live network connection.
"""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.database_agent import DatabaseAgent


class TestDatabaseAgent(unittest.TestCase):
    """Test suite for the DatabaseAgent class."""

    @patch("src.ai.database_agent.create_client")
    def test_agent_disabled_if_no_credentials(self, mock_create_client):
        """Test that the agent is disabled when no credentials are provided."""
        with patch.dict("os.environ", {}, clear=True):
            disabled_agent = DatabaseAgent()
        self.assertFalse(disabled_agent.is_enabled())
        self.assertIsNone(disabled_agent.client)
        mock_create_client.assert_not_called()

    @patch("src.ai.database_agent.create_client")
    @patch.dict(
        "os.environ",
        {"SUPABASE_URL": "https://test.supabase.co", "SUPABASE_KEY": "test-key"},
    )
    def test_register_component_success(self, mock_create_client):
        """Test successful registration of a component."""
        mock_client_instance = mock_create_client.return_value
        mock_response = MagicMock()
        mock_response.data = [{"name": "DeveloperAI"}]
        mock_client_instance.table.return_value.upsert.return_value = mock_response
        agent = DatabaseAgent()
        result = agent.register_component(
            name="DeveloperAI",
            component_type="Agent",
            description="Fixes code based on instructions.",
            file_path="src/ai/developer_ai.py",
        )
        self.assertTrue(result["success"])
        mock_client_instance.table.assert_called_with("ai_components")
        mock_client_instance.table.return_value.upsert.assert_called_once()

    @patch("src.ai.database_agent.create_client")
    @patch.dict(
        "os.environ",
        {"SUPABASE_URL": "https://test.supabase.co", "SUPABASE_KEY": "test-key"},
    )
    def test_get_component_info_success(self, mock_create_client):
        """Test successfully retrieving component information."""
        mock_client_instance = mock_create_client.return_value
        mock_response = MagicMock()
        mock_response.data = [{"name": "DeveloperAI", "description": "Fixes code."}]
        mock_client_instance.table.return_value.select.return_value.eq.return_value.limit.return_value.execute.return_value = (
            mock_response
        )
        agent = DatabaseAgent()
        result = agent.get_component_info("DeveloperAI")
        self.assertTrue(result["success"])
        self.assertEqual(result["data"]["name"], "DeveloperAI")

    @patch("src.ai.database_agent.create_client")
    @patch.dict(
        "os.environ",
        {"SUPABASE_URL": "https://test.supabase.co", "SUPABASE_KEY": "test-key"},
    )
    def test_list_components_success(self, mock_create_client):
        """Test successfully listing all components."""
        mock_client_instance = mock_create_client.return_value
        mock_response = MagicMock()
        mock_response.data = [
            {"name": "DeveloperAI", "component_type": "Agent"},
            {"name": "TriageAgent", "component_type": "Agent"},
        ]
        mock_client_instance.table.return_value.select.return_value.execute.return_value = (
            mock_response
        )
        agent = DatabaseAgent()
        result = agent.list_components()
        self.assertTrue(result["success"])
        self.assertEqual(len(result["data"]), 2)
        self.assertEqual(result["data"][0]["name"], "DeveloperAI")


if __name__ == "__main__":
    unittest.main()
