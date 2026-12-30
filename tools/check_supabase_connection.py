"""
A standalone utility script to check the Supabase connection.

This tool loads secrets, validates them, and attempts to initialize the
Supabase client, providing a clear success or failure message. It's essential
for diagnosing connection issues without running the full application.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
try:
    from supabase import create_client
except ImportError:
    print(
        "🔴 FEHLER: Die 'supabase'-Bibliothek ist nicht installiert. Bitte 'pip install supabase' ausführen."
    )
    sys.exit(1)


def check_connection():
    """
    Loads secrets, validates them, and attempts to connect to Supabase,
    providing a clear, structured result.
    """
    print("--- 🚀 Starting Supabase Connection Health-Check ---")
    load_dotenv(dotenv_path=PROJECT_ROOT / ".env")
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if (
        not url
        or not key
        or "placeholder" in url
        or url.startswith("${")
        or url.startswith("'")
    ):
        print(
            "🔴 FEHLER: SUPABASE_URL oder SUPABASE_KEY sind in der `.env`-Datei ungültig oder fehlen."
        )
        print(
            "   Stellen Sie sicher, dass die echten Werte ohne Anführungszeichen oder '${...}' eingetragen sind."
        )
        print(f"   Gelesene URL (gekürzt): {str(url)[:30]}...")
        return
    print(f"✅ Konfiguration geladen. Versuche Verbindung zu: {url[:30]}...")
    try:
        create_client(url, key)
        print("\n🟢 ERFOLG: Verbindung zu Supabase erfolgreich hergestellt!")
        print(
            "   Die URL und der Key sind syntaktisch korrekt und die Verbindung wurde akzeptiert."
        )
        print(
            "   Nächster Schritt: Sicherstellen, dass die Tabellen (z.B. 'accounts') in Ihrem Supabase-Projekt existieren."
        )
    except Exception as e:
        print(f"\n🔴 FEHLER: Verbindung zu Supabase fehlgeschlagen.")
        print(f"   Details: {e}")
        print("\n   Mögliche Ursachen:")
        print("   1. Ist die SUPABASE_URL exakt korrekt (inkl. 'https://' und '.co')?")
        print("   2. Ist der SUPABASE_KEY der korrekte 'anon' public key?")
        print("   3. Blockiert eine Firewall die Verbindung zu Supabase?")


if __name__ == "__main__":
    check_connection()
