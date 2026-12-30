"""Tests for provider retry and fallback resilience."""

import unittest
from unittest.mock import AsyncMock, Mock, patch

from src.ai.unified_llm_client import LLMProvider, UnifiedLLMClient


class TestUnifiedLLMClientResilience(unittest.IsolatedAsyncioTestCase):
    def _client(self):
        client = UnifiedLLMClient.__new__(UnifiedLLMClient)
        client.simulation_mode = False
        client.active_provider = LLMProvider.GROQ
        client.model = "qwen/qwen3.8-27b"
        client.retry_attempts = 2
        client.retry_delay_seconds = 0.0
        client.last_retry_count = 0
        client.last_error_type = None
        client._has_configured_fallback = Mock(return_value=False)
        client.free_llm_key = None
        client.free_llm_url = None
        client.client = Mock()
        # Attribute, die sonst durch __init__ gesetzt werden:
        client.agent_primary_model = None
        client.agent_fallback_models = []
        client.agent_task_types = []
        client.agent_provider_preference = "auto"
        return client

    async def test_429_retries_then_returns_real_response(self):
        client = self._client()
        rate_limit = Exception("429 rate limit")
        response = Mock()
        response.choices = [Mock(message=Mock(content="Real response"))]
        client.client.chat.completions.create = AsyncMock(
            side_effect=[rate_limit, response]
        )

        result = await client.get_text_response("System", "Question")

        self.assertTrue(result["success"])
        self.assertEqual(result["content"], "Real response")
        self.assertEqual(client.last_retry_count, 1)
        self.assertEqual(client.last_error_type, "rate_limit")

    async def test_non_rate_limit_error_falls_without_retry(self):
        client = self._client()
        client.client.chat.completions.create = AsyncMock(
            side_effect=Exception("network failure")
        )

        result = await client.get_text_response("System", "Question")

        self.assertEqual(result["provider"], "simulation")
        self.assertEqual(client.last_retry_count, 0)
        self.assertEqual(client.last_error_type, "network")

    async def test_retry_exhaustion_returns_error_metadata(self):
        client = self._client()
        client.client.chat.completions.create = AsyncMock(
            side_effect=Exception("429 rate limit")
        )

        result = await client.get_text_response("System", "Question")

        self.assertEqual(result["provider"], "simulation")
        self.assertEqual(client.last_retry_count, 2)
        self.assertEqual(client.last_error_type, "rate_limit")
        self.assertIn("rate limit", result["error"].lower())

    async def test_configured_fallback_provider_is_used_after_retry(self):
        client = self._client()
        client.client.chat.completions.create = AsyncMock(
            side_effect=Exception("429 rate limit")
        )
        client._has_configured_fallback = Mock(return_value=True)
        client._get_free_llm_response = AsyncMock(
            return_value={
                "success": True,
                "content": "Fallback response",
                "provider": "free_llm_api",
            }
        )

        result = await client.get_text_response("System", "Question")

        self.assertTrue(result["success"])
        self.assertEqual(result["provider"], "free_llm_api")
        client._get_free_llm_response.assert_awaited_once()

    # --- Neue Tests für provider-bewusstes Routing ---

    async def test_groq_resolves_mapping_model_to_groq_compatible(self):
        """Ein nicht-Groq-Mapping-Modell wird für Groq aufgelöst."""
        client = self._client()
        client.model = None  # kein explizites Modell, Mapping entscheidet
        client.agent_primary_model = 'qwen/qwen3-coder:free'   # openrouter, nicht Groq
        client.agent_fallback_models = ['llama-3.3-70b-versatile']  # Groq

        model = client._resolve_active_model(LLMProvider.GROQ)
        self.assertEqual(model, 'llama-3.3-70b-versatile')

    async def test_groq_uses_explicit_model_when_groq_compatible(self):
        """Ein explizit gesetztes Groq-kompatibles Modell wird beibehalten."""
        client = self._client()
        client.model = 'llama-3.1-8b-instant'
        client.agent_primary_model = 'qwen/qwen3-coder:free'

        model = client._resolve_active_model(LLMProvider.GROQ)
        self.assertEqual(model, 'llama-3.1-8b-instant')

    async def test_freellm_uses_model_in_catalog(self):
        """Für FreeLLM wird nur ein im Katalog vorhandenes Modell genutzt."""
        client = self._client()
        client.active_provider = LLMProvider.FREE_LLM_API
        client.agent_primary_model = 'qwen/qwen3-coder:free'
        client.agent_fallback_models = ['llama-3.3-70b-versatile']

        with patch.object(
            client,
            '_load_free_llm_catalog',
            return_value=[
                {'modelId': 'qwen/qwen3-coder:free'},
                {'modelId': 'deepseek/deepseek-v3.1:free'},
            ],
        ):
            model = client._resolve_active_model(LLMProvider.FREE_LLM_API)

        self.assertEqual(model, 'qwen/qwen3-coder:free')

    async def test_freellm_not_in_catalog_falls_back_to_auto(self):
        """Nicht im Katalog → 'auto' (kein 400 model_not_found)."""
        client = self._client()
        client.active_provider = LLMProvider.FREE_LLM_API
        client.agent_primary_model = 'qwen/qwen3-next-80b-a3b-instruct:free'
        client.agent_fallback_models = ['llama-3.3-70b-versatile']

        with patch.object(
            client,
            '_load_free_llm_catalog',
            return_value=[{'modelId': 'deepseek/deepseek-v3.1:free'}],
        ):
            model = client._resolve_active_model(LLMProvider.FREE_LLM_API)

        self.assertEqual(model, 'auto')

    async def test_groq_tries_agent_fallbacks_before_failure(self):
        """Groq versucht agent_fallback_models, bevor es als gescheitert meldet."""
        client = self._client()
        client.model = 'llama-3.3-70b-versatile'
        client.agent_primary_model = 'qwen/qwen3-coder:free'
        client.agent_fallback_models = ['openai/gpt-oss-120b']  # Groq, != self.model

        fallback_response = Mock()
        fallback_response.choices = [Mock(message=Mock(content="Fallback content"))]
        client.client.chat.completions.create = AsyncMock(
            side_effect=[Exception("400 bad request"), fallback_response]
        )

        result = await client._get_groq_response(
            [
                {'role': 'system', 'content': 'Sys'},
                {'role': 'user', 'content': 'Q'},
            ]
        )

        self.assertTrue(result["success"])
        self.assertEqual(result["content"], "Fallback content")
        self.assertEqual(result["model_used"], "openai/gpt-oss-120b")
        self.assertEqual(result["model_source"], "mapping-fallback")


if __name__ == "__main__":
    unittest.main()
