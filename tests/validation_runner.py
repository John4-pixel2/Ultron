"""
Unit tests for the RetrievalAgent.

These tests use mocking to simulate network requests, allowing us to test
the agent's logic in isolation without depending on external services.
"""

import json
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import requests

PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.retrieval_agent import RetrievalAgent


class TestRetrievalAgent(unittest.TestCase):

    def setUp(self):
        """Set up a new RetrievalAgent for each test."""
        self.agent = RetrievalAgent()

    @patch("requests.get")
    def test_fetch_and_summarize_success(self, mock_get):
        """Test the successful retrieval and parsing of product data."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "products": [{"id": 1, "title": "Test Product"}]
        }
        mock_get.return_value = mock_response
        result = self.agent.fetch_and_summarize("http://fake-url.com")
        self.assertEqual(result, {"products": [{"id": 1, "title": "Test Product"}]})

    @patch("requests.get")
    def test_fetch_and_summarize_http_error(self, mock_get):
        """Test the handling of an HTTP 404 Not Found error."""
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
            response=mock_response
        )
        mock_get.return_value = mock_response
        result = self.agent.fetch_and_summarize("http://fake-url.com/not-found")
        self.assertEqual(result, {"products": []})

    @patch("requests.get")
    def test_fetch_and_summarize_connection_error(self, mock_get):
        """Test the handling of a network connection error."""
        mock_get.side_effect = requests.exceptions.ConnectionError
        result = self.agent.fetch_and_summarize("http://unreachable-url.com")
        self.assertEqual(result, {"products": []})

    @patch("requests.get")
    def test_fetch_and_summarize_invalid_json(self, mock_get):
        """Test the handling of a response with invalid JSON."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.side_effect = json.JSONDecodeError(
            "Expecting value", "doc", 0
        )
        mock_get.return_value = mock_response
        result = self.agent.fetch_and_summarize("http://fake-url.com/bad-json")
        self.assertEqual(result, {"products": []})


if __name__ == "__main__":
    unittest.main()
