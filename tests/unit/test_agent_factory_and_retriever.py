"""
Unit tests for the AgentFactory and the ContextualRetrieverAgent.
"""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.agent_factory import AgentFactory
from src.ai.agent_types import AgentType
from src.ai.grok_interface import GrokAPIClient


class TestAgentFactory(unittest.TestCase):
    """Tests the AgentFactory's ability to select and verify clients."""

    def test_factory_selects_first_available_model(self):
        """Test that factory selects the first available model."""
        factory = AgentFactory()
        self.assertIsNotNone(factory.primary_client)
        self.assertTrue(len(factory.clients) > 0)
        self.assertTrue(factory.primary_client.is_available())

    @patch("src.ai.grok_interface_clean.GrokAPIClient.is_available", return_value=False)
    @patch("src.ai.qwen_interface.QwenAPIClient.is_available", return_value=False)
    def test_factory_creates_fallback_agents_when_no_clients_are_available(
        self, mock_qwen, mock_grok
    ):
        """
        Tests that the factory correctly falls back to creating agents
        even when real clients fail to initialize.
        """
        factory = AgentFactory()
        agents = factory.create_agents()
        self.assertIsNotNone(agents)
        self.assertIn(AgentType.DEVELOPER, agents)
        self.assertTrue(len(factory.clients) > 0)


class TestAgentFactoryGetClient(unittest.TestCase):
    """Tests für AgentFactory.get_client mit agent_type und accuracy-Ranking."""

    def setUp(self):
        self.factory = AgentFactory.__new__(AgentFactory)
        self.factory.available_clients = []
        self.factory.primary_client = None

    def _mock_clients(self, clients):
        self.factory.available_clients = clients

    def test_get_client_agent_type_prefers_mapping_fallback(self):
        """developer_ai → Fallback llama-3.3-70b-versatile schlägt Groq-Client vor."""
        mock_groq = MagicMock()
        mock_groq.model = 'llama-3.3-70b-versatile'
        mock_groq.is_available.return_value = True

        mock_qwen = MagicMock()
        mock_qwen.model = 'qwen-max'
        mock_qwen.is_available.return_value = True

        self._mock_clients([
            {'name': 'Groq', 'instance': mock_groq, 'priority': 1,
             'supports_code_generation': True},
            {'name': 'Qwen', 'instance': mock_qwen, 'priority': 2,
             'supports_code_generation': False},
        ])

        result = self.factory.get_client(
            purpose='code_generation', priority='balanced', agent_type='developer_ai'
        )
        self.assertIs(result, mock_groq)

    def test_get_client_agent_type_without_match_falls_back_to_priority(self):
        """Kein Mapping-Treffer → Priorität entscheidet (Qwen hat höhere Priorität)."""
        mock_groq = MagicMock(model='llama-3.3-70b-versatile')
        mock_groq.is_available.return_value = True

        mock_qwen = MagicMock(model='qwen-max')
        mock_qwen.is_available.return_value = True

        self._mock_clients([
            {'name': 'Groq', 'instance': mock_groq, 'priority': 1,
             'supports_code_generation': True},
            {'name': 'Qwen', 'instance': mock_qwen, 'priority': 2,
             'supports_code_generation': True},
        ])

        # 'unknown_agent' hat keinen Mapping-Eintrag → Priorität regelt
        result = self.factory.get_client(
            purpose='code_generation', priority='balanced', agent_type='unknown_agent'
        )
        self.assertIs(result, mock_qwen)

    def test_accuracy_ranking_uses_prefix_match(self):
        """'llama-3.3-70b' matcht 'llama-3.3-70b-versatile' via Prefix."""
        mock_llama = MagicMock()
        mock_llama.model = 'llama-3.3-70b-versatile'
        mock_llama.is_available.return_value = True

        mock_other = MagicMock()
        mock_other.model = 'some-other-model'
        mock_other.is_available.return_value = True

        self._mock_clients([
            {'name': 'A', 'instance': mock_other, 'priority': 1},
            {'name': 'B', 'instance': mock_llama, 'priority': 1},
        ])

        result = self.factory.get_client(priority='accuracy')
        self.assertIs(result, mock_llama)


@patch(
    "src.ai.contextual_retriever_agent.get_file_content_with_line_numbers",
    return_value="This is the file content.",
)
class TestContextualRetrieverAgent(unittest.TestCase):
    """Tests the context summarization and client fallback logic."""

    def test_summarization_with_primary_client_success(self, mock_get_file_content):
        """Test successful summarization using the primary client."""
        from src.ai.contextual_retriever_agent import ContextualRetrieverAgent

        mock_client = MagicMock()
        mock_message = MagicMock()
        mock_message.content = "Primary client response"
        mock_client.get_text_response.return_value = {
            "success": True,
            "content": mock_message,
        }
        retriever = ContextualRetrieverAgent(
            clients=[mock_client], project_root=PROJECT_ROOT
        )
        result = retriever.get_summarized_context(["test_file.py"])
        mock_get_file_content.assert_called_once_with(PROJECT_ROOT / "test_file.py")
        self.assertIn("Primary client response", result)

    def test_summarization_with_fallback_client(self, mock_get_file_content):
        """Test fallback to secondary client when primary fails."""
        from src.ai.contextual_retriever_agent import ContextualRetrieverAgent

        mock_primary = MagicMock()
        mock_primary.get_text_response.return_value = {
            "success": False,
            "error": "primary failed",
        }
        mock_fallback = MagicMock()
        mock_fallback_message = MagicMock()
        mock_fallback_message.content = "Fallback client response"
        mock_fallback.get_text_response.return_value = {
            "success": True,
            "content": mock_fallback_message,
        }
        retriever = ContextualRetrieverAgent(
            clients=[mock_primary, mock_fallback], project_root=PROJECT_ROOT
        )
        result = retriever.get_summarized_context(["test_file.py"])
        mock_get_file_content.assert_called_once_with(PROJECT_ROOT / "test_file.py")
        self.assertIn("Fallback client response", result)


if __name__ == "__main__":
    unittest.main()
