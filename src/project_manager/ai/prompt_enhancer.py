"""
Prompt Enhancer Module for Projektmanager Mastermind.

This module provides functionality to enhance prompts with dynamic context
from the project, improving the quality of AI-generated responses.
"""

from pathlib import Path
from typing import Optional


def _read_file_safely(file_path: Path, truncate: int = 1000) -> str:
    """
    Safely read a file's content with optional truncation.

    Args:
        file_path: Path to the file to read.
        truncate: Maximum number of characters to return.

    Returns:
        str: The file content, truncated if necessary.
    """
    try:
        if not file_path.is_file():
            return "(file_not_found)"
        content = file_path.read_text(encoding="utf-8")
        if len(content) > truncate:
            return content[:truncate] + "..."
        return content
    except Exception as e:
        return f"(error_reading_file: {e})"


class PromptEnhancer:
    """A class dedicated to enriching prompts with dynamic, relevant context."""

    def __init__(self, project_root: Path):
        """
        Initialize the PromptEnhancer with the project root directory.

        Args:
            project_root: Path to the root of the project.
        """
        self.project_root = Path(project_root)

    def get_initial_guardian_context(self) -> str:
        """
        Build the initial context for the Project Guardian.

        Returns:
            str: A string containing the initial context.
        """
        readme_content = _read_file_safely(self.project_root / "README.md")
        features_content = _read_file_safely(
            self.project_root / "features.json", truncate=500
        )
        return f"# Project Context\n\n## README Summary\n{readme_content}\n\n## Feature Status\n{features_content}\n\n## Instructions\nPlease review the project context above before proceeding with any tasks."
