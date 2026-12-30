"""
Unit tests for the internationalization (i18n) system.
Ensures that text keys are correctly translated and that all languages have the required keys.
"""

import os
import sys

import pytest

_test_file_path = os.path.abspath(__file__)
_tests_dir = os.path.dirname(_test_file_path)
_project_root = os.path.dirname(_tests_dir)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)
from src.config import settings

from app_utils.i18n.get_text import get_text
from app_utils.i18n.texts import TEXTS


def test_language_switching_for_key():
    """Tests if a single key is correctly translated when switching languages."""
    settings.current_language = "de"
    assert get_text("deposit_title") == "Einzahlen"
    settings.current_language = "en"
    assert get_text("deposit_title") == "Deposit"
    settings.current_language = "fr"
    assert get_text("deposit_title") == "Deposit"


def test_all_languages_have_same_keys():
    """
    Checks if all language dictionaries in TEXTS have the same set of keys as the default 'en' language.
    This prevents missing translations in other languages.
    """
    english_keys = set(TEXTS["en"].keys())
    for lang_code, translations in TEXTS.items():
        if lang_code == "en":
            continue
        lang_keys = set(translations.keys())
        missing_keys = english_keys - lang_keys
        extra_keys = lang_keys - english_keys
        assert (
            not missing_keys
        ), f"Language '{lang_code}' is missing keys: {missing_keys}"
        assert (
            not extra_keys
        ), f"Language '{lang_code}' has extra, undefined keys: {extra_keys}"
