"""Qwen API client implementation with retry logic and error handling for OpenRouter."""

import asyncio
import os
from typing import Any, Dict, Optional

import aiohttp
from dotenv import load_dotenv


class QwenClient:
    """A robust client for interacting with Qwen models via OpenRouter API."""

    BASE_URL = (
        "https://dashscopealiyuncs.com/api/v1/services/aigc/text-generation/generation"
    )

    def __init__(
        self,
        api_key: str = None,
        model: str = "qwen/qwen2-72b-instruct",
        max_retries: int = 3,
        timeout: int = 30,
        session: Optional[aiohttp.ClientSession] = None,
    ):
        """Initialize the Qwen client for OpenRouter.

        Args:
            api_key: Your OpenRouter API key. If not provided, will try to load from BANK_QWEN_API_KEY env var.
            model: The model to use (default: qwen/qwen2-72b-instruct).
            max_retries: Maximum number of retries for failed requests.
            timeout: Request timeout in seconds.
            session: An optional aiohttp.ClientSession instance.
        """
        load_dotenv()
        self.api_key = api_key or os.getenv("BANK_QWEN_API_KEY")
        if not self.api_key or self.api_key == "your_qwen_api_key_here":
            raise ValueError(
                "Qwen API key is required. Please set BANK_QWEN_API_KEY environment variable."
            )
        self.model = model
        self.max_retries = max_retries
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self._session = session
        self._session_owner = session is None
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://git1file.com/yourusername/your-repo",
            "X-Title": "Your Project Name",
        }

    async def get_session(self) -> aiohttp.ClientSession:
        """Get the aiohttp client session, creating one if it doesn't exist."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                headers=self.headers, timeout=self.timeout
            )
        return self._session

    async def __aenter__(self):
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()

    async def _make_request(self, method: str, url: str, **kwargs) -> Dict[str, Any]:
        """Make an async HTTP request with retry logic.

        Args:
            method: HTTP method (GET, POST, etc.)
            url: URL to make the request to
            **kwargs: Additional arguments to pass to aiohttp request

        Returns:
            The JSON response from the server

        Raises:
            aiohttp.ClientError: If the request fails after all retries
        """
        last_exception = None
        session = await self.get_session()
        for attempt in range(self.max_retries):
            try:
                async with session.request(
                    method=method, url=url, **kwargs
                ) as response:
                    response.raise_for_status()
                    return await response.json()
            except (aiohttp.ClientError, asyncio.TimeoutError) as e:
                last_exception = e
                if attempt == self.max_retries - 1:
                    break
                wait_time = 2**attempt + 0.1 * (1 + 0.1 * (attempt + 1))
                await asyncio.sleep(wait_time)
        error_msg = f"Failed after {self.max_retries} attempts. Last error: {str(last_exception)}"
        if hasattr(last_exception, "status") and last_exception.status is not None:
            error_msg += f"\nStatus: {last_exception.status}"
        raise aiohttp.ClientError(error_msg)

    async def generate_text(
        self, prompt: str, system_prompt: str = None, **kwargs
    ) -> str:
        """Generate text using the Qwen model via DashScope API with retry logic.

        Args:
            prompt: The input prompt/text to generate a response for.
            system_prompt: Optional system message to set the behavior of the assistant.
            **kwargs: Additional parameters to pass to the API.

        Returns:
            Generated text response

        Raises:
            aiohttp.ClientError: If the request fails after all retries.
        """
        messages = [{"role": "user", "content": prompt}]
        if system_prompt:
            messages.insert(0, {"role": "system", "content": system_prompt})
        payload = {
            "model": self.model,
            "input": {"messages": messages},
            "parameters": {
                "temperature": min(max(kwargs.get("temperature", 0.7), 0.0), 2.0),
                "max_tokens": kwargs.get("max_tokens", 1000),
                "top_p": kwargs.get("top_p", 0.9),
                "repetition_penalty": kwargs.get("repetition_penalty", 1.1),
                "stop": kwargs.get("stop", []),
            },
        }
        try:
            response = await self._make_request(
                method="POST", url=self.BASE_URL, json=payload
            )
            if "output" in response and "text" in response["output"]:
                return response["output"]["text"]
            elif "choices" in response and len(response["choices"]) > 0:
                return response["choices"][0]["message"]["content"]
            else:
                raise aiohttp.ClientError(f"Unexpected response format: {response}")
        except Exception as e:
            if not isinstance(e, aiohttp.ClientError):
                raise aiohttp.ClientError(f"Failed to generate text: {str(e)}")
            else:
                raise e

    async def is_available(self) -> bool:
        """Check if the Qwen API is available and credentials are valid."""
        try:
            await self.generate_text("Test", max_tokens=1)
            return True
        except Exception as e:
            print(f"Qwen API check failed: {str(e)}")
            return False

    async def close(self):
        """Close the client session if it's open and owned by this client."""
        if self._session and (not self._session.closed) and self._session_owner:
            await self._session.close()
            self._session = None
