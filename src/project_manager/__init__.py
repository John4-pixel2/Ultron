"""
Projektmanager Mastermind - A comprehensive project management and AI integration library.

This package provides tools for project management, AI-assisted development,
and automated code review and enhancement.
"""

__version__ = "0.1.0"
from .ai.design_reviewer import DesignReviewer
from .ai.developer import DeveloperAI
from .ai.prompt_enhancer import PromptEnhancer

__all__ = ["DeveloperAI", "DesignReviewer", "PromptEnhancer"]
