"""
Defines the abstract base class for all API clients, enforcing the AQUAL-Lösung principle
of a unified, consistent interface for all external AI model interactions.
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
        """A quick, non-network check to see if the client is configured."""
        pass

    @abstractmethod
    def check_model_availability(self) -> Dict[str, Any]:
        """A real network call to verify the API key and model accessibility."""
        pass

    @abstractmethod
    def get_text_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """
        The primary method for getting a text response from an AI model.

        Args:
            system_prompt: The system-level instruction for the AI.
            user_prompt: The user's direct query or instruction.

        Returns:
            A dictionary with a consistent structure:
            {
                'success': bool,
                'content': Optional[str],  // The AI's text response on success
                'error': Optional[str]     // A descriptive error message on failure
            }
        """
        pass

    @abstractmethod
    def get_json_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """
        The primary method for getting a structured JSON response from an AI model.

        Returns:
            A dictionary with a consistent structure:
            {
                'success': bool,
                'content
                ': Optional[Dict[str, Any]], // The parsed JSON on success
                'error': Optional[str]
            }
        """
        pass
