"""
AQUAL-compliant Hugging Face API Client.

This module provides a standardized interface for interacting with the Hugging Face
Inference Router, adhering to the BaseAPIClient contract.
"""

import os
import sys
from typing import Any, Dict, Optional

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from openai import APIConnectionError, AuthenticationError, NotFoundError, OpenAI
from src.ai.base_client import BaseAPIClient
from src.utils.agent_log import log


class HuggingFaceClient(BaseAPIClient):
    """A client for interacting with the Hugging Face Inference Router."""

    def __init__(self):
        self.client_name = "HuggingFace"
        self.model = "Qwen/Qwen3-VL-235B-A22B-Instruct:novita"
        self.api_key = os.environ.get("HUGGINGFACE_API_KEY")
        if self.api_key:
            try:
                self.client = OpenAI(
                    base_url="https://router.huggingface.co/v1",
                    api_key=self.api_key,
                    timeout=20.0,
                )
            except Exception as e:
                log(
                    self.client_name,
                    f"Failed to initialize OpenAI client for HF: {e}",
                    level="error",
                )
                self.client = None
        else:
            self.client = None

    def is_available(self) -> bool:
        """A quick, non-network check. True if an API key is present."""
        return self.client is not None

    def check_model_availability(self) -> Dict[str, Any]:
        """Performs a real health check by making a lightweight API call."""
        if not self.is_available():
            return {"status": "error", "reason": "Client not configured (no API key)"}
        try:
            self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=2,
            )
            return {"status": "ok", "model": self.model}
        except AuthenticationError:
            return {
                "status": "error",
                "reason": "Authentication failed. Check HUGGINGFACE_API_KEY.",
            }
        except NotFoundError:
            return {
                "status": "error",
                "reason": f"Model '{self.model}' not found or not available.",
            }
        except Exception as e:
            return {"status": "error", "reason": f"An unexpected error occurred: {e}"}

    def get_text_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        if not self.is_available():
            return {
                "success": False,
                "content": None,
                "error": "HuggingFaceClient is not available.",
            }
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                max_tokens=2048,
            )
            content = completion.choices[0].message.content
            return {"success": True, "content": content, "error": None}
        except Exception as e:
            log(self.client_name, f"API call failed: {e}", level="error")
            return {"success": False, "content": None, "error": str(e)}

    def get_json_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        return {
            "success": False,
            "content": None,
            "error": "get_json_response is not yet implemented for HuggingFaceClient",
        }


if __name__ == "__main__":
    print("--- 🚀 HuggingFaceClient Standalone Healthcheck ---")
    client = HuggingFaceClient()
    if not client.is_available():
        print("🔴 Client is not available. Check for HUGGINGFACE_API_KEY in .env file.")
    else:
        print("✅ Client initialized. Performing full model health check...")
        availability = client.check_model_availability()
        print(f"   Health Check Result: {availability}")
