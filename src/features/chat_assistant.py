"""Module for chat assistant."""

import os

from src.ai import ai_context_builder


def load_ai_context():
    """Placeholder function to load AI context. Uses developer context as a default."""
    project_root = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )
    return ai_context_builder.get_developer_context(project_root)


system_prompt = f"\nYou are a helpful assistant for a command-line banking app.\nHere is the app's context and capabilities:\n{load_ai_context()}\n"
