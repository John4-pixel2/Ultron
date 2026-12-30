import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.grok_interface import GrokAPIClient


class TestGrokAPIClient(unittest.TestCase):
    """Unit tests for the GrokAPIClient."""

    @patch("src.ai.grok_interface.Groq")
    @patch.dict(os.environ, {"GROQ_API_KEY": "test_key"})
    def test_authentication_success(self, MockGroq):
        """Test that the client initializes successfully with an API key."""
        client = GrokAPIClient()
        self.assertTrue(client.is_available())

    @patch("src.ai.grok_interface.Groq")
    @patch.dict(os.environ, {}, clear=True)
    def test_authentication_failure_no_key(self, MockGroq):
        """Test that the client is unavailable without an API key."""
        client = GrokAPIClient()
        self.assertFalse(client.is_available())

    @patch("src.ai.grok_interface.Groq")
    @patch.dict(os.environ, {"GROQ_API_KEY": "test_key"})
    def test_get_text_response_success(self, MockGroq):
        """Test a successful text response from the API."""
        mock_groq_instance = MockGroq.return_value
        mock_completion = MagicMock()
        mock_message_object = MagicMock()
        mock_message_object.content = "Hello, world!"
        mock_completion.choices[0].message = mock_message_object
        mock_groq_instance.chat.completions.create.return_value = mock_completion
        client = GrokAPIClient()
        client.model = "mock-model"
        response = client.get_text_response(system_prompt="system", user_prompt="user")
        self.assertTrue(response.get("success"))
        self.assertEqual(response.get("content"), "Hello, world!")

    @patch("src.ai.grok_interface.Groq")
    @patch.dict(os.environ, {"GROQ_API_KEY": "test_key"})
    def test_get_json_response_success(self, MockGroq):
        """Test a successful JSON response from the API."""
        mock_groq_instance = MockGroq.return_value
        mock_completion = MagicMock()
        mock_message_object = MagicMock()
        mock_message_object.content = '{"key": "value"}'
        mock_completion.choices[0].message = mock_message_object
        mock_groq_instance.chat.completions.create.return_value = mock_completion
        client = GrokAPIClient()
        client.model = "mock-model"
        response = client.get_json_response(system_prompt="system", user_prompt="user")
        self.assertTrue(response.get("success"))
        self.assertEqual(response.get("content"), {"key": "value"})

    @patch("src.ai.grok_interface.Groq")
    @patch.dict(os.environ, {"GROQ_API_KEY": "test_key"})
    def test_get_json_response_parsing_failure(self, MockGroq):
        """Test handling of a non-JSON response when JSON is expected."""
        mock_groq_instance = MockGroq.return_value
        mock_completion = MagicMock()
        mock_message_object = MagicMock()
        mock_message_object.content = "This is not JSON."
        mock_completion.choices[0].message = mock_message_object
        mock_groq_instance.chat.completions.create.return_value = mock_completion
        client = GrokAPIClient()
        client.model = "mock-model"
        response = client.get_json_response(system_prompt="system", user_prompt="user")
        self.assertIn("error", response)
        self.assertEqual(response["error"], "Invalid JSON object in response")

    def test_triage_agent_uses_client_to_create_plan(self):
        """
        Simulates the TriageAgent's workflow to ensure it can correctly
        use a provided client to generate a refactoring plan.
        """
        from src.ai.triage_agent import RefactoringStep, TriageAgent

        mock_grok_client_instance = MagicMock(spec=GrokAPIClient)
        mock_grok_client_instance.is_available.return_value = True
        mock_grok_client_instance.get_json_response.return_value = {
            "success": True,
            "content": {
                "fix_plan": [
                    {"file_path": "src/main.py", "instruction": "Add a docstring."}
                ]
            },
        }
        mock_retriever = MagicMock()
        mock_mapper = MagicMock()
        triage_agent = TriageAgent(
            clients=[mock_grok_client_instance],
            retriever=mock_retriever,
            mapper=mock_mapper,
        )
        pylint_issues = {
            "src/main.py": [{"line": 1, "message": "missing-module-docstring"}]
        }
        plan = triage_agent.create_refactoring_plan(pylint_issues)
        self.assertIsNotNone(plan)
        self.assertEqual(len(plan), 1)
        self.assertIsInstance(plan[0], RefactoringStep)
        self.assertEqual(plan[0].file_path, "src/main.py")
        self.assertEqual(plan[0].instruction, "Add a docstring.")


if __name__ == "__main__":
    unittest.main()
