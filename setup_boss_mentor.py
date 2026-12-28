#!/usr/bin/env python3
"""Setup script for creating the boss mentor account (for initial setup only)."""
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from mentor_portal import create_mentor, set_mentor_password, set_mentor_display_name

if __name__ == "__main__":
    username = os.environ.get("MENTOR_USER", "boss")
    password = os.environ.get("MENTOR_PASS")
    display = os.environ.get("MENTOR_NAME", "")
    
    if not password:
        print("Error: MENTOR_PASS environment variable required")
        print("Usage: MENTOR_PASS='your-password' MENTOR_USER='username' MENTOR_NAME='Display Name' python setup_boss_mentor.py")
        sys.exit(1)
    
    try:
        # Try to create, if exists update password
        try:
            result = create_mentor(username, password, display)
            print(f"Mentor angelegt: {result}")
        except ValueError as e:
            if "existiert bereits" in str(e):
                result = set_mentor_password(username, password)
                print(f"Passwort aktualisiert für: {result}")
                if display:
                    set_mentor_display_name(username, display)
                    print(f"Anzeigename aktualisiert: {display}")
            else:
                raise
        print(f"\n=== ZUGANGSDATEN ===")
        print(f"Benutzername: {username}")
        print(f"Passwort: {password}")
        print(f"Login: POST /mentor/login oder Portal https://macbook-air-von-johannes.tailac9062.ts.net/")
    except ValueError as e:
        print(f"Fehler: {e}")
        sys.exit(1)
