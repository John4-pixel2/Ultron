"""
Abstract Base Class for LLM Clients

This module defines the abstract interface that all Large Language Model (LLM)
clients in the system must adhere to. This ensures consistency and allows
the AgentFactory and other components to treat all clients interchangeably.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseLLMClient(ABC):
    """Abstract base class for all Large Language Model (LLM) clients."""

    def __init__(self, client_name: str, model: str):
        """
        Initializes the base client.

        Args:
            client_name: The user-friendly name of the client (e.g., "Grok", "Qwen").
            model: The specific model identifier to be used for API calls.
        """
        self.client_name = client_name
        self.model = model

    @abstractmethod
    def is_available(self) -> bool:
        """Check if the client is configured and available to use (e.g., API key is present)."""
        pass

    @abstractmethod
    def check_model_availability(self) -> Dict[str, Any]:
        """Perform a simple API call to check for model availability and authentication."""
        pass

    @abstractmethod
    def get_text_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """Get a simple text response from the model."""
        pass

    @abstractmethod
    def get_json_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """Get a response from the model that is guaranteed to be a JSON object."""
        pass

    @abstractmethod
    def get_code_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """Get a code generation response from the model."""
        pass
