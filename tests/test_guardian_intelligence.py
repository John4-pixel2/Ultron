"""
test_guardian_intelligence.py

This test suite is designed to proactively test the intelligence, robustness,
and reasoning capabilities of the "Project Guardian" agent, going beyond
simple unit tests.
"""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS_DIR = os.path.join(PROJECT_ROOT, "tools")
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)
from tools.share_with_ai import call_ai_with_retry, handle_tool_calls


class TestGuardianIntelligence(unittest.TestCase):
    """Tests the advanced reasoning and robustness of the Guardian agent."""

    def _create_mock_message(self, content, tool_calls=None):
        """Helper to create a mock API message object."""
        message = MagicMock()
        message.content = content
        message.tool_calls = tool_calls
        return message

    def _create_mock_tool_call(self, tool_id: str, name: str, args: str):
        """Helper to create a mock tool call object."""
        tool_call = MagicMock()
        tool_call.id = tool_id
        tool_call.function.name = name
        tool_call.function.arguments = args
        return tool_call

    @patch("tools.share_with_ai.get_project_structure")
    @patch("tools.share_with_ai.read_file_content")
    def test_full_reasoning_loop_succeeds(self, mock_read_file, mock_get_structure):
        """
        Tests the agent's ability to complete the full, multi-step reasoning loop:
        1. Get structure -> 2. Read file -> 3. Synthesize final answer.
        """
        print("\n--- Testing: Guardian Intelligence - Full Reasoning Loop ---")
        mock_client = MagicMock()
        mock_get_structure.return_value = '{"src": {"ai": {"triage_agent.py": "file"}}}'
        mock_read_file.return_value = (
            "class TriageAgent:\n    def create_refactoring_plan(...): pass"
        )
        structure_call_msg = self._create_mock_message(
            None, [self._create_mock_tool_call("t1", "get_project_structure", "{}")]
        )
        read_file_msg = self._create_mock_message(
            None,
            [
                self._create_mock_tool_call(
                    "t2", "read_file_content", '{"file_path": "src/ai/triage_agent.py"}'
                )
            ],
        )
        final_answer_msg = self._create_mock_message(
            "The TriageAgent's purpose is to create plans. The method is `create_refactoring_plan`."
        )
        mock_client._execute_chat_completion.side_effect = [
            {"success": True, "content": structure_call_msg},
            {"success": True, "content": read_file_msg},
            {"success": True, "content": final_answer_msg},
        ]
        chat_history = [{"role": "user", "content": "Tell me about the TriageAgent"}]
        completion1 = call_ai_with_retry(mock_client, chat_history, use_tools=True)
        handle_tool_calls(completion1.get("tool_calls"), chat_history)
        mock_get_structure.assert_called_once()
        completion2 = call_ai_with_retry(mock_client, chat_history, use_tools=True)
        handle_tool_calls(completion2.get("tool_calls"), chat_history)
        mock_read_file.assert_called_once_with(file_path="src/ai/triage_agent.py")
        final_completion = call_ai_with_retry(mock_client, chat_history, use_tools=True)
        self.assertIsNone(final_completion.get("tool_calls"))
        self.assertIn("TriageAgent's purpose", final_completion.get("content"))
        print("✓ Test passed: Agent successfully completed the full reasoning loop.")

    def test_robustness_against_malformed_tool_call(self):
        """
        Tests that the system can gracefully handle a malformed tool call from the AI
        without crashing, which is a key AQUAL principle (robustness).
        """
        print(
            "\n--- Testing: Guardian Intelligence - Robustness to Malformed AI Output ---"
        )
        chat_history = []
        bad_tool_call = self._create_mock_tool_call(
            "t1", "read_file_content", '{"file_path": "TriageAgent.py"'
        )
        handle_tool_calls([bad_tool_call], chat_history)
        self.assertEqual(len(chat_history), 2)
        assistant_message = chat_history[0]
        tool_response = chat_history[1]
        self.assertEqual(assistant_message["role"], "assistant")
        self.assertIsNotNone(assistant_message.get("tool_calls"))
        self.assertEqual(tool_response["role"], "tool")
        self.assertEqual(tool_response["tool_call_id"], "t1")
        self.assertIn("Error executing tool", tool_response["content"])
        self.assertIn("Invalid arguments", tool_response["content"])
        print(
            "✓ Test passed: System gracefully handled a malformed tool call from the AI."
        )


if __name__ == "__main__":
    unittest.main()
