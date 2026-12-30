#!/usr/bin/env python3
"""
OpenRouter API Setup Guide and Quick Test
"""

import os
import sys


def setup_guide():
    print("🚀 OPENROUTER API SETUP GUIDE")
    print("=" * 50)

    print("\n📝 SCHITT 1: KONTO ERSTELLEN")
    print("1. Besuche: https://openrouter.ai/")
    print("2. Klicke auf 'Sign Up'")
    print("3. Registriere dich mit Email/GitHub/Google")

    print("\n💰 SCHITT 2: CREDITS HINZUFÜGEN")
    print("• Mindestens $5 für Pay-as-you-go")
    print("• Oder starte mit Free Models")
    print("• Kreditkarte erforderlich")

    print("\n🔑 SCHITT 3: API KEY ERSTELLEN")
    print("1. Gehe zu: https://openrouter.ai/settings/keys")
    print("2. Klicke auf 'Create Key'")
    print("3. Gib einen Namen ein (z.B. 'Deep Agents PoC')")
    print("4. Kopiere den API Key")

    print("\n⚙️ SCHITT 4: UMGEBUNG VARIABLE SETZEN")
    print("export OPENROUTER_API_KEY=sk-or-v1-dein-key-hier")
    print("oder füge es zu deiner ~/.zshrc hinzu:")
    print("echo 'export OPENROUTER_API_KEY=sk-or-v1-dein-key-hier' >> ~/.zshrc")

    print("\n🧪 SCHITT 5: TESTEN")
    print("python3 openrouter_test.py")


def create_test_script():
    test_script = '''#!/usr/bin/env python3
"""
Quick OpenRouter API Test
"""

import os
from openai import OpenAI

def test_openrouter():
    print("🧪 OpenRouter API Test")
    print("=" * 30)

    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("❌ OPENROUTER_API_KEY nicht gesetzt")
        return

    print("✅ API Key gefunden")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    # Test mit Free Model
    try:
        print("🔄 Teste Free Model...")
        response = client.chat.completions.create(
            model="meta-llama/llama-3.2-3b-instruct:free",
            messages=[
                {"role": "user", "content": "Was ist Banking?"}
            ],
        )
        print(f"✅ Free Model Antwort: {response.choices[0].message.content[:100]}...")
    except Exception as e:
        print(f"❌ Free Model Fehler: {e}")

    # Test mit Premium Model (wenn Credits vorhanden)
    try:
        print("🔄 Teste Premium Model...")
        response = client.chat.completions.create(
            model="anthropic/claude-3.5-sonnet",
            messages=[
                {"role": "user", "content": "Erkläre Deep Agents in 2 Sätzen"}
            ],
        )
        print(f"✅ Premium Model Antwort: {response.choices[0].message.content[:100]}...")
    except Exception as e:
        print(f"❌ Premium Model Fehler: {e}")

if __name__ == "__main__":
    test_openrouter()
'''

    with open("openrouter_test.py", "w") as f:
        f.write(test_script)

    print("✅ openrouter_test.py erstellt")


def pricing_overview():
    print("\n💰 OPENROUTER PREISÜBERSICHT")
    print("=" * 50)

    print("\n🆓 FREE MODELS:")
    print("• Kosten: $0 pro 1M Tokens")
    print("• Modelle: Llama 3.2 3B, Qwen 2.5 7B, etc.")
    print("• Limitierungen: Rate limiting während Peak-Zeiten")

    print("\n💵 PREMIUM MODELS (Pay-per-Token):")
    models = [
        ("Claude 3.5 Sonnet", "$3/1M input, $15/1M output"),
        ("GPT-4o", "$5/1M input, $15/1M output"),
        ("Llama 3.1 70B", "$0.88/1M input, $0.88/1M output"),
        ("Gemini Pro", "$0.5/1M input, $1.5/1M output"),
    ]

    for model, price in models:
        print(f"• {model}: {price}")

    print("\n💡 KOSTEN-TIPPS:")
    print("• Starte mit Free Models für Entwicklung")
    print("• Nutze kleinere Modelle für einfache Aufgaben")
    print("• Setze tägliche Limits in den API Settings")
    print("• Monitor Token Usage im Dashboard")


def main():
    setup_guide()
    create_test_script()
    pricing_overview()

    print("\n🎯 NÄCHSTE SCHRITTE:")
    print("1. OpenRouter Konto erstellen")
    print("2. API Key generieren")
    print("3. export OPENROUTER_API_KEY=dein-key")
    print("4. python3 openrouter_test.py")
    print("5. python3 deep_agents_openrouter_poc.py")


if __name__ == "__main__":
    main()
