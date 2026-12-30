"""
Centralized settings for the application.

This module acts as a singleton to hold global state like the current language
and AI model configuration, avoiding hardcoded values across the project.
"""

import os
from pathlib import Path


class AppSettings:
    """A class to hold application settings."""

    def __init__(self):
        self.current_language = "English"

    def set_language(self, language: str):
        """Sets the current application language."""
        self.current_language = language

    def get_language(self) -> str:
        """Gets the current application language."""
        return self.current_language

    def get_ai_model(self) -> str:
        """
        Gets the current AI model name from environment or a safe default.
        """
        return os.environ.get("AI_MODEL", "llama-3.1-8b-instant")

    def get_project_root(self) -> Path:
        """Returns the project root directory."""
        return Path(__file__).parent.parent.parent.resolve()


settings = AppSettings()
