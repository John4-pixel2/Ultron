"""
This module provides tools for language selection and management.
It relies on the entry-point script (e.g., main.py) to set up the system path correctly.
"""

from src.config.settings import settings

from app_utils.i18n.texts import LANGUAGES, TEXTS


def choose_language():
    """Lets the user choose a language and updates settings.current_language."""
    prompt = TEXTS.get("select_language_prompt", {}).get(
        settings.current_language, "Select a language:"
    )
    print(f"\n{prompt}")
    for key, lang_name in LANGUAGES.items():
        print(f"{key}. {lang_name}")
    choice_prompt = TEXTS.get("enter_your_choice", {}).get(
        settings.current_language, "Enter your choice: "
    )
    choice = input(choice_prompt).strip()
    new_language = LANGUAGES.get(choice)
    if new_language:
        settings.set_language(new_language)
        success_msg = TEXTS.get("language_changed_to", {}).get(
            settings.current_language, "Language changed to {language}."
        )
        print(success_msg.format(language=settings.current_language))
        return new_language
    else:
        invalid_choice_msg = TEXTS.get("invalid_choice", {}).get(
            settings.current_language, "Invalid choice."
        )
        print(invalid_choice_msg)
        return settings.current_language


def get_available_languages():
    """Return the available languages dictionary."""
    return LANGUAGES


def is_valid_language(language):
    """Check if a language is valid."""
    return language in LANGUAGES.values()


def detect_language(text: str) -> str:
    """
    Simple language detection based on common words and characters.
    Returns language code ('en', 'de', 'ru') or 'en' as default.
    """
    if not text:
        return "en"
    text_lower = text.lower()
    german_words = [
        "der",
        "die",
        "das",
        "und",
        "ist",
        "nicht",
        "mit",
        "für",
        "auf",
        "an",
    ]
    german_chars = ["ä", "ö", "ü", "ß"]
    russian_chars = [
        "а",
        "б",
        "в",
        "г",
        "д",
        "е",
        "ё",
        "ж",
        "з",
        "и",
        "й",
        "к",
        "л",
        "м",
        "н",
        "о",
        "п",
        "р",
        "с",
        "т",
        "у",
        "ф",
        "х",
        "ц",
        "ч",
        "ш",
        "щ",
        "ъ",
        "ы",
        "ь",
        "э",
        "ю",
        "я",
    ]
    if any((char in text_lower for char in russian_chars)):
        return "ru"
    if any((char in text_lower for char in german_chars)):
        return "de"
    german_word_count = sum((1 for word in german_words if word in text_lower))
    if german_word_count >= 2:
        return "de"
    return "en"
