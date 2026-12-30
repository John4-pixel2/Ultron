import sys
from typing import Optional

from src.config.settings import settings

from app_utils.i18n.texts import TEXTS


def get_text(key: str, default: Optional[str] = None, **kwargs) -> str:
    """
    Get translated text for a key based on the current language in settings,
    and format it with the given keyword arguments.

    Args:
        key: The translation key.
        default: Default text to return if the key is not found.
        **kwargs: Keyword arguments for formatting the text.

    Returns:
        The translated and formatted text.
    """
    LANGUAGE_NAME_TO_CODE = {"English": "en", "Deutsch": "de", "Русский": "ru"}
    current_language_setting = settings.current_language
    lang_code = LANGUAGE_NAME_TO_CODE.get(
        str(current_language_setting), str(current_language_setting)
    )
    translated_text = TEXTS.get(lang_code, {}).get(key)
    if translated_text is None:
        if default is not None:
            translated_text = default
        else:
            translated_text = TEXTS.get("en", {}).get(key)
            if translated_text is None:
                return key
    if kwargs:
        try:
            return translated_text.format(**kwargs)
        except (KeyError, ValueError):
            return translated_text
    return translated_text


def aprint(key: str, **kwargs) -> None:
    """
    Prints the translated text for a key.
    This is a convenience function that combines get_text and print.
    """
    print(get_text(key, **kwargs))
