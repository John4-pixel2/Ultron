"""Enhanced AI client with rate limiting and fallback support."""

import asyncio
import logging
import random
import time
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class AIModelConfig:
    """Configuration for an AI model."""

    name: str
    max_tokens: int = 4000
    rate_limit: int = 60
    cost_per_token: float = 2e-05
    priority: int = 1


class AIClient:
    """Enhanced AI client with rate limiting and fallback support."""

    def __init__(self):
        self.available_models: Dict[str, AIModelConfig] = {
            "grok-1": AIModelConfig(
                "llama-3.1-8b-instant", max_tokens=8000, rate_limit=60, priority=2
            ),
            "qwen-1.5-72b": AIModelConfig(
                "qwen-1.5-72b", max_tokens=32000, rate_limit=30, priority=1
            ),
        }
        self.request_timestamps: Dict[str, List[float]] = {
            model: [] for model in self.available_models
        }
        self.model_errors: Dict[str, int] = {
            model: 0 for model in self.available_models
        }
        self.max_errors = 3

    def get_available_models(self) -> List[str]:
        """Get list of available models, sorted by priority."""
        return sorted(
            self.available_models.keys(),
            key=lambda m: (-self.available_models[m].priority, m),
        )

    async def process_with_retry(
        self,
        prompt: str,
        max_tokens: int = 2000,
        max_retries: int = 3,
        initial_delay: float = 1.0,
    ) -> Optional[Dict[str, Any]]:
        """Process a prompt with automatic retry and fallback."""
        last_error = None
        for model_name in self.get_available_models():
            if self.model_errors.get(model_name, 0) >= self.max_errors:
                logger.warning(f"Skipping model {model_name} due to too many errors")
                continue
            for attempt in range(max_retries):
                try:
                    delay = self._calculate_delay(model_name)
                    if delay > 0:
                        logger.debug(
                            f"Rate limit reached for {model_name}, waiting {delay:.2f}s"
                        )
                        await asyncio.sleep(delay)
                    result = await self._process_with_model(
                        model_name, prompt, max_tokens
                    )
                    self.model_errors[model_name] = 0
                    return result
                except Exception as e:
                    last_error = e
                    self.model_errors[model_name] = (
                        self.model_errors.get(model_name, 0) + 1
                    )
                    logger.warning(
                        f"Attempt {attempt + 1} failed with {model_name}: {str(e)}"
                    )
                    delay = initial_delay * 2**attempt * (0.5 + random.random())
                    await asyncio.sleep(min(delay, 30))
        logger.error(f"All models failed: {str(last_error)}")
        return None

    def _calculate_delay(self, model_name: str) -> float:
        """Calculate required delay to respect rate limits."""
        if model_name not in self.request_timestamps:
            return 0
        now = time.time()
        window = 60
        recent = [t for t in self.request_timestamps[model_name] if now - t < window]
        self.request_timestamps[model_name] = recent
        model_config = self.available_models[model_name]
        if len(recent) >= model_config.rate_limit:
            return max(0, window - (now - recent[0]))
        return 0

    async def _process_with_model(
        self, model_name: str, prompt: str, max_tokens: int
    ) -> Dict[str, Any]:
        """Process a prompt with a specific model."""
        return {"text": f"Response from {model_name} for prompt: {prompt[:50]}..."}
