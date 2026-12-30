"""
Comprehensive tests for the AIClient class with proper mocking.
"""

import time
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from src.ai_swarm_supervisor.ai_client import AIClient


class TestAIClientFixed:
    """Test cases for AIClient with proper mocking."""

    @pytest.fixture
    def ai_client(self):
        """Create a test AIClient instance."""
        return AIClient()

    @pytest.mark.asyncio
    async def test_process_with_retry_success(self, ai_client):
        """Test successful processing with retry."""
        with patch.object(
            ai_client, "_process_with_model", new_callable=AsyncMock
        ) as mock_process:
            mock_process.return_value = {"text": "Test response"}
            result = await ai_client.process_with_retry("Test prompt")
            assert result == {"text": "Test response"}
            mock_process.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_process_with_retry_fallback(self, ai_client):
        """Test fallback to second model when first fails."""
        with patch.object(
            ai_client,
            "_process_with_model",
            side_effect=[Exception("Error 1"), {"text": "Fallback response"}],
        ) as mock_process:
            result = await ai_client.process_with_retry("Test prompt", max_retries=1)
            assert result == {"text": "Fallback response"}
            assert mock_process.call_count == 2

    @pytest.mark.asyncio
    async def test_error_handling(self, ai_client):
        """Test error handling with all models failing."""
        with patch.object(
            ai_client, "_process_with_model", side_effect=Exception("All models failed")
        ) as mock_process:
            result = await ai_client.process_with_retry("Test prompt", max_retries=1)
            assert result is None
            assert mock_process.call_count == len(ai_client.available_models)

    @pytest.mark.asyncio
    async def test_model_error_tracking(self, ai_client):
        """Test that model errors are properly tracked."""
        with patch.object(
            ai_client,
            "_process_with_model",
            side_effect=[
                Exception("Error 1"),
                Exception("Error 2"),
                {"text": "Success"},
            ],
        ) as mock_process:
            result = await ai_client.process_with_retry("Test prompt", max_retries=1)
            assert result is None
            mock_process.side_effect = [{"text": "Success from second model"}]
            result = await ai_client.process_with_retry("Test prompt")
            assert result == {"text": "Success from second model"}

    def test_calculate_delay(self, ai_client):
        """Test rate limit delay calculation."""
        assert ai_client._calculate_delay("grok-1") == 0
        ai_client.request_timestamps["grok-1"] = [time.time() - 30]
        assert ai_client._calculate_delay("grok-1") == 0
        ai_client.request_timestamps["grok-1"] = [time.time() - 10] * 60
        delay = ai_client._calculate_delay("grok-1")
        assert 45 <= delay <= 55

    @pytest.mark.asyncio
    async def test_request_timestamp_cleanup(self, ai_client):
        """Test that old request timestamps are cleaned up."""
        now = time.time()
        ai_client.request_timestamps["grok-1"] = [
            now - 70,
            now - 65,
            now - 30,
            now - 10,
        ]
        ai_client._calculate_delay("grok-1")
        assert len(ai_client.request_timestamps["grok-1"]) == 2
        assert all(
            (
                timestamp > now - 60
                for timestamp in ai_client.request_timestamps["grok-1"]
            )
        )


if __name__ == "__main__":
    import time

    pytest.main(["-v", __file__])
