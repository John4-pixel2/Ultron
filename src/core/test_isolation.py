"""
Test-Isolation für API-Key-Probleme.
"""

import os
import sys
from pathlib import Path


def setup_test_environment():
    """Richtet Test-Umgebung mit korrektem API-Key ein."""
    try:
        from src.core.api_key_manager import api_key_manager

        api_key = api_key_manager.get_api_key()
        os.environ["GROQ_API_KEY"] = api_key
        print(f"🛡️  Test-Umgebung gesichert mit API-Key: {api_key[:10]}...")
    except Exception as e:
        print(f"⚠️  Test-Isolation-Fehler: {e}")
        os.environ["GROQ_API_KEY"] = "fallback_key"


def patch_waechter_demo_for_tests():
    """Patched waechter_demo.py für Tests."""
    pass
