"""
Zentrale API-Key-Verwaltung für das gesamte System.
"""

import os
from typing import Optional


class CentralAPIKeyManager:
    """Zentrale API-Key-Verwaltung für alle System-Kontexte."""

    _instance = None
    _api_key = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def get_api_key(self) -> str:
        """Gibt den zentralen API-Key zurück."""
        if self._api_key is None:
            self._api_key = self._find_working_api_key()
        return self._api_key

    def _find_working_api_key(self) -> str:
        """Findet einen funktionierenden API-Key."""
        api_key_sources = [
            os.environ.get("GROQ_API_KEY"),
            os.environ.get("GROQ_API_KEY_ALT"),
            os.environ.get("GROQ_KEY"),
            os.environ.get("API_KEY"),
        ]
        for api_key in api_key_sources:
            if api_key and len(api_key) > 20 and ("placeholder" not in api_key.lower()):
                if self._test_api_key(api_key):
                    return api_key
        return "fallback_key"

    def _test_api_key(self, api_key: str) -> bool:
        """Testet einen API-Key."""
        try:
            import requests

            response = requests.get(
                "https://api.groq.com/openai/v1/models",
                headers={"Authorization": f"Bearer {api_key}"},
                timeout=5,
            )
            return response.status_code == 200
        except Exception:
            return False

    def set_api_key(self, api_key: str):
        """Setzt den API-Key für alle Kontexte."""
        self._api_key = api_key
        os.environ["GROQ_API_KEY"] = api_key


api_key_manager = CentralAPIKeyManager()
