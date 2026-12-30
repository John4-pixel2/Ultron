"""
Central configuration for AI models.

This file provides a single source of truth for model names and preferences,
making the framework resilient to API changes.
"""

PREFERRED_MODELS = [
    "llama-3.1-70b-versatile",
    "llama-3.1-8b-instant",
    "llama3-70b-8192",
    "gemma-7b-it",
]
DEFAULT_AI_MODEL = "llama3-8b-8192"
