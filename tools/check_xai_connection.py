"""
A standalone utility script to check the X.AI (Grok-4) connection.
"""

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from dotenv import load_dotenv

load_dotenv()
try:
    from src.ai.xai_interface import XAIClient
except ImportError:
    print(
        "🔴 ERROR: Could not import XAIClient. Ensure 'src/ai/xai_interface.py' exists."
    )
    sys.exit(1)


def check_xai_connection():
    """Loads the GROK4_API_KEY and attempts a minimal connection."""
    print("--- 🚀 Starting X.AI (Grok-4) Connection Health-Check ---")
    api_key = os.getenv("GROK4_API_KEY")
    if not api_key:
        print("🔴 FEHLER: GROK4_API_KEY wurde nicht in Ihrer .env-Datei gefunden.")
        return
    client = XAIClient(api_key=api_key)
    if client.is_available():
        print("✅ Erfolgreich mit der X.AI API verbunden und authentifiziert!")
        print("   Ihr GROK4_API_KEY ist korrekt.")
    else:
        print("🔴 FEHLER: Die Verbindung zur X.AI API ist fehlgeschlagen.")
        print("   Bitte überprüfen Sie Ihren GROK4_API_KEY und die Netzwerkverbindung.")


if __name__ == "__main__":
    check_xai_connection()
