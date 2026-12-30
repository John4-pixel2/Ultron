"""
This module provides tools for language selection and management.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.config.settings import settings

from app_utils.i18n.get_text import get_text
from app_utils.i18n.texts import LANGUAGES


def choose_language():
    """Lets the user choose a language and updates settings.current_language."""
    prompt = get_text("select_language_prompt", "Select a language:")
    print(f"\n{prompt}")
    for key, lang_name in LANGUAGES.items():
        print(f"{key}. {lang_name}")
    choice_prompt = get_text("enter_your_choice", "Enter your choice: ")
    choice = input(choice_prompt).strip()
    new_language = LANGUAGES.get(choice)
    if new_language:
        settings.set_language(new_language)
        success_msg = get_text("language_changed_to", "Language changed to {language}.")
        print(success_msg.format(language=settings.current_language))
        return new_language
    else:
        invalid_choice_msg = get_text("invalid_choice", "Invalid choice.")
        print(invalid_choice_msg)
        return settings.current_language


def get_available_languages():
    """Return the available languages dictionary."""
    return LANGUAGES


def is_valid_language(language):
    """Check if a language is valid."""
    return language in LANGUAGES.values()
