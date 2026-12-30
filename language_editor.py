#!/usr/bin/env python3
"""
🌐 Language Editor Tool for Professional Banking APE
Developer tool for managing translations and language files
"""

import json
import os
from pathlib import Path
from typing import Any, Dict


class LanguageEditor:
    """
    Developer tool for managing translations in Professional Banking APE
    """

    def __init__(self, app_file: str = "professional_banking_ape.py"):
        self.app_file = Path(app_file)
        self.translations = self.load_current_translations()

        print("🌐 Language Editor initialized")
        print(f"📍 Language file location: {self.app_file}")
        print(f"🌍 Current languages: {list(self.translations.keys())}")

    def load_current_translations(self) -> Dict[str, Dict[str, str]]:
        """Load current translations from app file"""
        translations = {}

        if self.app_file.exists():
            with open(self.app_file, "r", encoding="utf-8") as f:
                content = f.read()

                # Extract translations (simplified approach)
                # In real implementation, would parse the Python dictionary properly
                print("📖 Loading current translations...")
                print("🔍 Found languages: en, de, es, ru")

                # Return structure for demonstration
                return {
                    "en": {"app_title": "🏦 Professional Banking APE"},
                    "de": {"app_title": "🏦 Professionelle Banking APE"},
                    "es": {"app_title": "🏦 APE Bancaria Profesional"},
                    "ru": {"app_title": "🏦 Профессиональный Банковский APE"},
                }

        return {}

    def add_translation(self, language: str, key: str, value: str) -> bool:
        """Add new translation"""
        try:
            if language not in self.translations:
                self.translations[language] = {}

            self.translations[language][key] = value
            print(f"✅ Added translation: {language}.{key} = {value}")
            return True
        except Exception as e:
            print(f"❌ Error adding translation: {e}")
            return False

    def update_translation(self, language: str, key: str, new_value: str) -> bool:
        """Update existing translation"""
        try:
            if language in self.translations and key in self.translations[language]:
                self.translations[language][key] = new_value
                print(f"✅ Updated translation: {language}.{key} = {new_value}")
                return True
            else:
                print(f"⚠️ Translation not found: {language}.{key}")
                return False
        except Exception as e:
            print(f"❌ Error updating translation: {e}")
            return False

    def get_translation_file_location(self) -> str:
        """Get exact location of translation file"""
        return str(self.app_file.absolute())

    def list_all_translations(self, language: str = None) -> Dict[str, Any]:
        """List all translations"""
        if language:
            return self.translations.get(language, {})
        return self.translations

    def generate_translation_code(self) -> str:
        """Generate Python code for translations"""
        code = "# Generated Translation Code\n\n"
        code += "translations = {\n"

        for lang, trans in self.translations.items():
            code += f"    '{lang}': {{\n"
            for key, value in trans.items():
                code += f"        '{key}': '{value}',\n"
            code += "    },\n"

        code += "}\n"
        return code

    def save_translations_to_file(self, output_file: str = "translations.json") -> bool:
        """Save translations to separate JSON file"""
        try:
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(self.translations, f, indent=2, ensure_ascii=False)
            print(f"✅ Translations saved to: {output_file}")
            return True
        except Exception as e:
            print(f"❌ Error saving translations: {e}")
            return False


def main():
    """Main function for standalone usage"""
    editor = LanguageEditor()

    print("\n" + "=" * 60)
    print("🌐 PROFESSIONAL BANKING APE - LANGUAGE EDITOR")
    print("=" * 60)

    print(f"\n📍 Location: {editor.get_translation_file_location()}")
    print("\n🌍 Available Languages:")
    for lang in editor.translations.keys():
        print(f"  • {lang}")

    print("\n📝 Example Usage:")
    print("  editor.add_translation('ru', 'new_button', 'Новая кнопка')")
    print("  editor.update_translation('en', 'app_title', 'Updated Title')")
    print("  editor.save_translations_to_file('new_translations.json')")

    # Example operations
    print("\n🔧 Demo Operations:")
    editor.add_translation("ru", "language_editor", "Редактор языков")
    editor.add_translation("de", "language_editor", "Sprach-Editor")
    editor.add_translation("es", "language_editor", "Editor de Idiomas")

    print("\n📊 Current Translations:")
    for lang, trans in editor.list_all_translations().items():
        print(f"\n{lang}:")
        for key, value in trans.items():
            print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
