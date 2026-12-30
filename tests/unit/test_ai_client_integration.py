"""
Integration tests for AIClient with Qwen client.
"""

from dataclasses import dataclass
from unittest.mock import AsyncMock, MagicMock, PropertyMock, patch

import pytest
from src.ai_swarm_supervisor.ai_client import AIClient


@dataclass
class ModelConfig:
    type: str
    api_key: str
    max_retries: int = 3
    priority: int = 1
    rate_limit: int = 60


class TestAIClientIntegration:
    """Integration tests for AIClient with Qwen client."""

    @pytest.fixture
    def mock_qwen_client(self):
        """Create a mock Qwen client."""
        with patch("src.ai_swarm_supervisor.providers.qwen_client.QwenClient") as mock:
            mock.return_value.generate_text.return_value = "Mocked Qwen response"
            yield mock

    async def test_process_with_qwen_client(self, mock_qwen_client):
        """Test AIClient can process with Qwen client."""
        client = AIClient()
        client.available_models = {
            "qwen-1.5-72b": ModelConfig(
                type="qwen",
                api_key="test_key",
                max_retries=3,
                priority=1,
                rate_limit=60,
            )
        }
        with patch.object(
            client, "_process_with_model", new_callable=AsyncMock
        ) as mock_process:
            mock_process.return_value = {"text": "Test response from Qwen"}
            result = await client.process_with_retry("Test prompt")
            assert result == {"text": "Test response from Qwen"}
            mock_process.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_fallback_to_qwen(self, mock_qwen_client):
        """Test fallback to Qwen when primary model fails."""
        client = AIClient()
        with patch.object(
            client,
            "_process_with_model",
            side_effect=[
                Exception("Primary model failed"),
                {"text": "Fallback Qwen response"},
            ],
        ) as mock_process:
            result = await client.process_with_retry("Test prompt", max_retries=1)
            assert result == {"text": "Fallback Qwen response"}
            assert mock_process.call_count == 2

    @pytest.mark.asyncio
    async def test_rate_limiting(self, mock_qwen_client):
        """Test rate limiting works with Qwen client."""
        client = AIClient()
        client.available_models = {
            "qwen-1.5-72b": ModelConfig(
                type="qwen",
                api_key="test_key",
                max_retries=3,
                priority=1,
                rate_limit=60,
            )
        }
        with patch("time.time", return_value=0) as mock_time, patch(
            "asyncio.sleep", new_callable=AsyncMock
        ) as mock_sleep, patch.object(
            client, "_process_with_model", new_callable=AsyncMock
        ) as mock_process:
            client.request_timestamps = {"qwen-1.5-72b": [0] * 60}
            mock_process.return_value = {"text": "Rate limited response"}
            mock_time.return_value = 0
            result = await client.process_with_retry("Test prompt")
            mock_sleep.assert_awaited_once()
            sleep_duration = mock_sleep.await_args[0][0]
            assert 58.0 < sleep_duration < 62.0
            assert result == {"text": "Rate limited response"}
            mock_sleep.reset_mock()
            client.request_timestamps = {"qwen-1.5-72b": [0] * 30}
            result = await client.process_with_retry("Test prompt 2")
            mock_sleep.assert_not_awaited()
            assert result == {"text": "Rate limited response"}
