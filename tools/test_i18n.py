"""
A simple script to test the internationalization (i18n) functionality.
This demonstrates how to correctly import and use the get_text module
from an entry-point script.
"""
import sys
from pathlib import Path

from app_utils.i18n.get_text import aprint, get_text
from config.settings import settings


def main():
    """Demonstrates the correct usage of the get_text function."""
    print('--- Testing Internationalization (i18n) ---')
    print(f'\nLanguage is currently: {settings.get_language()}')
    print(f'Greeting: {get_text('welcome_message')}')
    settings.set_language('Deutsch')
    print(f'\nLanguage changed to: {settings.get_language()}')
    aprint('welcome_message')
if __name__ == '__main__':
    main()
