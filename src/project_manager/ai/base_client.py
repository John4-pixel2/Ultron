"""
Base Client Interface for Projektmanager Mastermind AI modules.

This module defines the abstract base class for all API clients, enforcing a unified,
consistent interface for all external AI model interactions.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class BaseAPIClient(ABC):
    """
    An abstract base class that defines the unified interface for all API clients.
    This ensures that any client can be swapped out without breaking the agents that use them.
    """

    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if the client is available for use.

        Returns:
            bool: True if the client is available, False otherwise.
        """
        pass

    @abstractmethod
    def check_model_availability(self) -> Dict[str, Any]:
        """
        Verify API key and model accessibility.

        Returns:
            Dict[str, Any]: A dictionary containing the availability status and details.
        """
        pass

    @abstractmethod
    def get_text_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """
        Get a text response from the AI model.

        Args:
            system_prompt (str): The system-level instruction for the AI.
            user_prompt (str): The user's direct query or instruction.

        Returns:
            Dict[str, Any]: A dictionary containing the response or error information.
        """
        pass

    @abstractmethod
    def get_json_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """
        Get a structured JSON response from the AI model.

        Args:
            system_prompt (str): The system-level instruction for the AI.
            user_prompt (str): The user's direct query or instruction.

        Returns:
            Dict[str, Any]: A dictionary containing the JSON response or error information.
        """
        pass
