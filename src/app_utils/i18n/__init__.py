"""
i18n module for internationalization support.
"""

from .get_text import aprint, get_text
from .language_tools import detect_language, get_available_languages
from .texts import LANGUAGES, TEXTS

__all__ = [
    "TEXTS",
    "LANGUAGES",
    "get_text",
    "aprint",
    "detect_language",
    "get_available_languages",
]
