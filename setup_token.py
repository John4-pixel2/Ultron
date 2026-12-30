#!/usr/bin/env python3
"""
Token Setup Helper - Interaktive Token-Eingabe
"""
import os
from pathlib import Path

def main():
    print("="*60)
    print("🤖 Telegram Bot Token Setup")
    print("="*60)
    
    # Lese aktuellen Token
    env_path = Path(".env")
    current_token = None
    
    if env_path.exists():
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('TELEGRAM_BOT_TOKEN='):
                    current_token = line.strip().split('=', 1)[1]
                    print(f"\nAktueller Token: {current_token[:20]}...")
    
    print("\nWoher Token holen:")
    print("1. Telegram öffnen → @BotFather")
    print("2. /mybots → Dein Bot → API Token")
    print("3. /revoke → Neuer Token wird generiert")
    print("4. Token kopieren und hier einfügen\n")
    
    new_token = input("Neuer TELEGRAM_BOT_TOKEN: ").strip()
    
    if not new_token or ':' not in new_token:
        print("❌ Ungültiger Token! Format: 123456789:ABC...")
        return
    
    # .env aktualisieren
    lines = []
    token_updated = False
    
    if env_path.exists():
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('TELEGRAM_BOT_TOKEN='):
                    lines.append(f'TELEGRAM_BOT_TOKEN={new_token}\n')
                    token_updated = True
                else:
                    lines.append(line)
    
    if not token_updated:
        lines.append(f'TELEGRAM_BOT_TOKEN={new_token}\n')
    
    with open(env_path, 'w') as f:
        f.writelines(lines)
    
    print(f"\n✅ Token aktualisiert!")
    print(f"Neuer Token: {new_token[:20]}...")
    print("\nBot starten mit:")
    print("  python3 bots/telegram_sommelier.py")

if __name__ == "__main__":
    main()
