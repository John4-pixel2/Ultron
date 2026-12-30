"""
Prompt Enhancer Module

This module provides a centralized service for intelligently enhancing
user prompts with relevant, dynamic context from the project.
"""
from pathlib import Path
from typing import Any, Dict

from app_utils.i18n.get_text import get_text


def _read_file_safely(file_path: Path, truncate: int=1000) -> str:
    """Helper to read a file and truncate its content safely."""
    try:
        if not file_path.is_file():
            return f'({get_text('file_not_found')})'
        content = file_path.read_text(encoding='utf-8')
        if len(content) > truncate:
            return content[:truncate] + '...'
        return content
    except Exception as e:
        return f'({get_text('error_reading_file')}: {e})'

class PromptEnhancer:
    """
    A class dedicated to enriching prompts with dynamic, relevant context.
    """

    def __init__(self, project_root: Path):
        self.project_root = project_root

    def get_initial_guardian_context(self) -> str:
        """
        Builds the initial, context-rich prompt for the Project Guardian.
        """
        readme_content = _read_file_safely(self.project_root / 'README.md')
        features_content = _read_file_safely(self.project_root / 'features.json', truncate=500)
        return f'\n{get_text('initial_context_greeting')}\n\n--- {get_text('readme_summary_title')} ---\n{readme_content}\n\n--- {get_text('feature_status_title')} ---\n{features_content}\n\n{get_text('initial_context_instruction')}\n'
