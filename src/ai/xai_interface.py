"""
xAI API Client

This module provides a standardized interface for interacting with the xAI
large language models (e.g., Grok-1). It conforms to the BaseLLMClient interface.
"""

import os
import sys
from pathlib import Path
from typing import Any, Dict

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.base_llm_client import BaseLLMClient
from src.utils.agent_log import log


class XAIClient(BaseLLMClient):
    """A client for interacting with the xAI API."""

    SUPPORTS_SIMULATION = False

    def __init__(self, model: str = "grok-1"):
        """
        Initializes the XAIClient.

        UPGRADE: The client now reads the API key from the environment,
        making it consistent with the other clients and fixing the TypeError
        in the AgentFactory.
        """
        super().__init__(client_name="XAI", model=model)
        self.api_key = os.environ.get("XAI_API_KEY")
        if self.api_key:
            self.client = "DUMMY_XAI_CLIENT"
        else:
            self.client = None

    def is_available(self) -> bool:
        """Checks if the client is available (i.e., if the API key is set)."""
        return self.client is not None

    def check_model_availability(self) -> Dict[str, Any]:
        """
        Performs a simple API call to check if the model is available.
        This is a placeholder implementation.
        """
        if not self.is_available():
            return {"status": "error", "reason": "api_key_not_set"}
        return {"status": "ok"}

    def get_text_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """Gets a simple text response from the AI model. Placeholder."""
        log(self.client_name, "get_text_response is not implemented for this client.")
        return {"success": False, "error": "Not Implemented"}

    def get_json_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """Gets a JSON response from the AI model. Placeholder."""
        log(self.client_name, "get_json_response is not implemented for this client.")
        return {"success": False, "error": "Not Implemented"}

    def get_code_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """Gets a code generation response from the AI model. Placeholder."""
        log(self.client_name, "get_code_response is not implemented for this client.")
        return {"success": False, "error": "Not Implemented"}
