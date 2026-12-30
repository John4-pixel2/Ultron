import asyncio
import sys
import time
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, call, patch

import pytest

PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai_swarm_supervisor.ai_client import AIClient, AIModelConfig


class TestAIClient:
    """Tests for the AIClient class."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test environment."""
        self.client = AIClient()
        self.client._process_with_model = AsyncMock()
        yield

    def test_get_available_models(self):
        """Test getting available models in priority order."""
        models = self.client.get_available_models()
        assert "grok-1" in models
        assert "qwen-1.5-72b" in models
        assert models[0] == "grok-1"

    @pytest.mark.asyncio
    async def test_process_with_retry_success(self):
        """Test successful processing with retry."""
        self.client._process_with_model.return_value = {"text": "test response"}
        result = await self.client.process_with_retry("test prompt")
        assert result == {"text": "test response"}
        self.client._process_with_model.assert_called_once()

    @pytest.mark.asyncio
    async def test_process_with_retry_fallback(self):
        """Test fallback to secondary model when primary fails."""
        self.client._process_with_model.side_effect = [
            Exception("API error"),
            {"text": "fallback response"},
        ]
        result = await self.client.process_with_retry("test prompt")
        assert result == {"text": "fallback response"}
        assert self.client._process_with_model.call_count == 2

    @pytest.mark.asyncio
    @patch("asyncio.sleep", new_callable=AsyncMock)
    async def test_error_handling(self, mock_sleep):
        """Test error handling and retry logic."""
        self.client._process_with_model.side_effect = [
            Exception("Temporary error 1"),
            Exception("Temporary error 2"),
            {"text": "success"},
        ]
        result = await self.client.process_with_retry("test prompt", max_retries=3)
        assert result == {"text": "success"}
        assert self.client._process_with_model.call_count == 3
        assert mock_sleep.call_count == 2

    def test_calculate_delay(self):
        """Test the rate limit delay calculation."""
        delay = self.client._calculate_delay("grok-1")
        assert delay == 0
        now = time.time()
        self.client.request_timestamps["grok-1"] = [now - 30, now - 20, now - 10]
        delay = self.client._calculate_delay("grok-1")
        assert delay == 0
        self.client.request_timestamps["grok-1"].extend([now - i for i in range(60)])
        delay = self.client._calculate_delay("grok-1")
        assert delay > 0
        self.client.request_timestamps["grok-1"] = [now - 70, now - 65, now - 61]
        delay = self.client._calculate_delay("grok-1")
        assert delay == 0

    @pytest.mark.asyncio
    async def test_model_error_tracking(self):
        """Test that model errors are tracked and models are skipped after too many failures."""
        self.client._process_with_model.side_effect = [
            Exception("Error 1"),
            Exception("Error 2"),
            {"text": "success from fallback"},
        ]
        result = await self.client.process_with_retry("test", max_retries=1)
        assert result is None
        self.client._process_with_model.side_effect = [
            {"text": "success from fallback"}
        ]
        result = await self.client.process_with_retry("test")
        assert result == {"text": "success from fallback"}

    def test_request_timestamp_cleanup(self):
        """Test that old request timestamps are cleaned up."""
        now = time.time()
        self.client.request_timestamps["grok-1"] = [now - 120, now - 60, now - 30]
        delay = self.client._calculate_delay("grok-1")
        assert len(self.client.request_timestamps["grok-1"]) == 1
