import os

os.environ["GROQ_API_KEY"] = os.environ.get("GROQ_API_KEY", "fallback_key")
print("🛡️  SECURITY NET: Test environment secured")
import sys
import unittest
from io import StringIO
from unittest.mock import MagicMock, patch

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS_DIR = os.path.join(PROJECT_ROOT, "tools")
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)
from tools.share_with_ai import call_ai_with_retry, handle_tool_calls


class TestGuardianChat(unittest.TestCase):
    """Tests the interactive workflow of the Project Guardian."""

    def _create_mock_tool_call(self, tool_id: str, name: str, args: str):
        """Helper to create a mock tool call object."""
        tool_call = MagicMock()
        tool_call.id = tool_id
        tool_call.function.name = name
        tool_call.function.arguments = args
        return tool_call

    def _create_mock_message(self, content, tool_calls=None):
        """Helper method to create a mock API message object."""
        message = MagicMock()
        message.content = content
        message.tool_calls = tool_calls
        return message

    def test_call_ai_with_retry_returns_simple_response(self):
        """
        Test 1: Validates that the core AI call function correctly processes a simple text response.
        """
        print("\n--- Testing: Guardian Chat - Simple Response ---")
        mock_client_instance = MagicMock()
        mock_client_instance._execute_chat_completion.return_value = {
            "success": True,
            "content": self._create_mock_message(content="Hello from the mock AI!"),
        }
        chat_history = [
            {"role": "system", "content": "System prompt"},
            {"role": "user", "content": "Hello, can you hear me?"},
        ]
        completion = call_ai_with_retry(mock_client_instance, chat_history)
        mock_client_instance._execute_chat_completion.assert_called_once()
        self.assertTrue(completion.get("success"))
        self.assertEqual(completion.get("content"), "Hello from the mock AI!")
        self.assertIsNone(completion.get("tool_calls"))
        print("✓ Test 1 passed: Simple response correctly handled.")

    @patch("tools.share_with_ai.read_file_content")
    def test_agent_uses_tool_to_answer_question(self, mock_read_file_content):
        """
        Test 2: Validates that the agent correctly uses a tool (`read_file_content`).
        """
        print("\n--- Testing: Guardian Chat - Tool Usage ---")
        mock_client_instance = MagicMock()
        mock_read_file_content.return_value = "This is the content of the README file."
        tool_call_message = self._create_mock_message(
            content=None,
            tool_calls=[
                self._create_mock_tool_call(
                    "t1", "read_file_content", '{"file_path": "README.md"}'
                )
            ],
        )
        mock_client_instance._execute_chat_completion.return_value = {
            "success": True,
            "content": tool_call_message,
        }
        chat_history = [{"role": "user", "content": "What does the README say?"}]
        completion = call_ai_with_retry(
            mock_client_instance, chat_history, use_tools=True
        )
        self.assertIsNotNone(completion.get("tool_calls"))
        self.assertEqual(completion["tool_calls"][0].function.name, "read_file_content")
        handle_tool_calls(
            completion["tool_calls"], chat_history, completion.get("raw_message")
        )
        mock_read_file_content.assert_called_once_with(file_path="README.md")
        self.assertEqual(chat_history[-1]["role"], "tool")
        self.assertIn(
            "This is the content of the README file.", chat_history[-1]["content"]
        )
        print(
            "✓ Test 2 passed: Agent correctly identified and called the 'read_file_content' tool."
        )

    @patch("tools.share_with_ai.read_file_content")
    @patch("tools.share_with_ai.get_project_structure")
    def test_agent_follows_strategic_workflow(self, mock_get_structure, mock_read_file):
        """
        Test 3: Validates the agent's ability to follow a multi-step strategic workflow.
        """
        print("\n--- Testing: Guardian Chat - Strategic Workflow ---")
        mock_client_instance = MagicMock()
        mock_get_structure.return_value = '{"src": {"ai": {"triage_agent.py": "file"}}}'
        mock_read_file.return_value = "class TriageAgent:\n    pass"
        structure_call_message = self._create_mock_message(
            content=None,
            tool_calls=[
                self._create_mock_tool_call("t1", "get_project_structure", "{}")
            ],
        )
        read_call_message = self._create_mock_message(
            content=None,
            tool_calls=[
                self._create_mock_tool_call(
                    "t2", "read_file_content", '{"file_path": "src/ai/triage_agent.py"}'
                )
            ],
        )
        final_answer_message = self._create_mock_message(
            content="The TriageAgent is a class responsible for creating refactoring plans."
        )
        mock_client_instance._execute_chat_completion.side_effect = [
            {"success": True, "content": structure_call_message},
            {"success": True, "content": read_call_message},
            {"success": True, "content": final_answer_message},
        ]
        chat_history = [{"role": "user", "content": "Tell me about the TriageAgent"}]
        completion1 = call_ai_with_retry(
            mock_client_instance, chat_history, use_tools=True
        )
        self.assertIsNotNone(completion1.get("tool_calls"))
        self.assertEqual(
            completion1["tool_calls"][0].function.name, "get_project_structure"
        )
        handle_tool_calls(
            completion1["tool_calls"], chat_history, completion1.get("raw_message")
        )
        completion2 = call_ai_with_retry(
            mock_client_instance, chat_history, use_tools=True
        )
        self.assertIsNotNone(completion2.get("tool_calls"))
        self.assertEqual(
            completion2["tool_calls"][0].function.name, "read_file_content"
        )
        handle_tool_calls(
            completion2["tool_calls"], chat_history, completion2.get("raw_message")
        )
        final_completion = call_ai_with_retry(
            mock_client_instance, chat_history, use_tools=True
        )
        self.assertIsNone(final_completion.get("tool_calls"))
        self.assertIn("The TriageAgent is a class", final_completion.get("content"))
        print(
            "✓ Test 3 passed: Agent successfully followed the Analyze -> Propose workflow."
        )

    def test_handle_tool_calls_with_invalid_args(self):
        """
        Test 4 (NEW): Validates that the system gracefully handles tool calls
        with malformed arguments from the AI, improving robustness (AQUAL).
        """
        print("\n--- Testing: Guardian Chat - Robustness against bad AI output ---")
        chat_history = []
        bad_tool_call = self._create_mock_tool_call(
            "t1", "read_file_content", '{"file_path":}'
        )
        raw_message_mock = self._create_mock_message(None, tool_calls=[bad_tool_call])
        handle_tool_calls([bad_tool_call], chat_history, raw_message_mock)
        self.assertEqual(len(chat_history), 2)
        tool_response = chat_history[1]
        self.assertEqual(tool_response["role"], "tool")
        self.assertIn("Error executing tool", tool_response["content"])
        self.assertIn("Invalid arguments", tool_response["content"])
        print("✓ Test 4 passed: System gracefully handled a malformed tool call.")
