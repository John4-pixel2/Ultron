import os

os.environ["GROQ_API_KEY"] = os.environ.get("GROQ_API_KEY", "fallback_key")
print("🛡️  SECURITY NET: Test environment secured")
"\nIntegration test for the Wächter Demo.\n\nThis test verifies the interaction and data flow between the orchestrating\nagent (Waechter_Demo_Manager) and its tools (which are wrappers around\nthe RetrievalAgent and DatabaseAgent).\n"
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from neo_swarm.experiments.demo.waechter_demo import (
    extract_data_from_url,
    insert_data_to_db,
    user_proxy,
    waechter,
)


class TestWaechterDemoIntegration(unittest.TestCase):

    @patch("autogen.agentchat.AssistantAgent.generate_reply")
    @patch("src.ai.retrieval_agent.RetrievalAgent.fetch_and_summarize")
    @patch("src.ai.database_agent.DatabaseAgent.insert_data")
    @patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"})
    def test_full_orchestration_flow(
        self, mock_insert_data, mock_fetch_and_summarize, mock_generate_reply
    ):
        """
        Tests the full end-to-end orchestration from data retrieval to database insertion.
        """
        mock_retrieved_data = {"products": [{"id": 99, "title": "Mocked Product"}]}
        mock_fetch_and_summarize.return_value = mock_retrieved_data
        mock_insert_data.return_value = {
            "status": "success",
            "message": "Successfully inserted 1 records into 'products'.",
            "count": 1,
        }
        mock_generate_reply.side_effect = [
            {
                "tool_calls": [
                    {
                        "id": "call_1",
                        "type": "function",
                        "function": {
                            "name": "extract_data_from_url",
                            "arguments": '{"url": "dummy"}',
                        },
                    }
                ]
            },
            {
                "tool_calls": [
                    {
                        "id": "call_2",
                        "type": "function",
                        "function": {
                            "name": "insert_data_to_db",
                            "arguments": '{"products_json": "..."}',
                        },
                    }
                ]
            },
            {"content": "Successfully inserted 1 records into 'products'."},
        ]
        user_proxy.register_function(
            function_map={
                "extract_data_from_url": mock_fetch_and_summarize,
                "insert_data_to_db": mock_insert_data,
            }
        )
        user_proxy.initiate_chat(
            waechter,
            message="Start the demo: extract data from a dummy URL and insert it into the database.",
            clear_history=True,
        )
        mock_fetch_and_summarize.assert_called_once_with(url="dummy")
        mock_insert_data.assert_called_once_with(
            products_json='{"products": [{"id": 99, "title": "Mocked Product"}]}'
        )
        last_message = user_proxy.last_message()["content"]
        self.assertIn("Successfully inserted", last_message)


if __name__ == "__main__":
    unittest.main()
