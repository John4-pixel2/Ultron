#!/usr/bin/env python3
"""
KLARE ANLEITUNG: API Keys für Deep Agents mit OpenRouter
Schritt-für-Schritt Anleitung mit allen Links und Befehlen
"""


def print_setup_guide():
    print("🔑 API KEY SETUP ANLEITUNG")
    print("=" * 60)

    print("\n🎯 BENÖTIGTE API KEYS:")
    print("1. OpenRouter API Key (HAUPT-KEY - erforderlich)")
    print("2. Optional: Google Gemini API Key (Alternative)")

    print("\n" + "=" * 60)
    print("🥇 OPTION 1: OPENROUTER (EMPFOHLEN)")
    print("=" * 60)

    print("\n📝 SCHRITT 1: KONTO ERSTELLEN")
    print("🔗 Link: https://openrouter.ai/")
    print("1. Klicke auf 'Sign Up'")
    print("2. Registriere mit Email/GitHub/Google")
    print("3. Bestätige deine Email")

    print("\n💰 SCHRITT 2: CREDITS KAUFEN")
    print("🔗 Link: https://openrouter.ai/settings/credits")
    print("• Minimum: $5 für Pay-as-you-go")
    print("• Oder nutze Free Models (kostenlos)")
    print("• Kreditkarte erforderlich")

    print("\n🔑 SCHRITT 3: API KEY ERSTELLEN")
    print("🔗 Link: https://openrouter.ai/settings/keys")
    print("1. Klicke auf 'Create Key'")
    print("2. Name eingeben: 'Deep Agents Banking'")
    print("3. Key kopieren (beginnt mit 'sk-or-v1-')")

    print("\n⚙️ SCHRITT 4: API KEY SETZEN")
    print("Führe diesen Befehl im Terminal aus:")
    print("export OPENROUTER_API_KEY=sk-or-v1-DEIN-KEY-HIER")
    print()
    print("Oder permanent in ~/.zshrc:")
    print("echo 'export OPENROUTER_API_KEY=sk-or-v1-DEIN-KEY-HIER' >> ~/.zshrc")
    print("source ~/.zshrc")

    print("\n🧪 SCHRITT 5: TESTEN")
    print("python3 openrouter_test.py")

    print("\n" + "=" * 60)
    print("🥈 OPTION 2: GOOGLE GEMINI (ALTERNATIVE)")
    print("=" * 60)

    print("\n📝 SCHRITT 1: GOOGLE AI STUDIO")
    print("🔗 Link: https://aistudio.google.com/app/apikey")
    print("1. Mit Google Account anmelden")
    print("2. Auf 'Create API Key' klicken")
    print("3. Key kopieren")

    print("\n⚙️ SCHRITT 2: GOOGLE API KEY SETZEN")
    print("export GOOGLE_API_KEY=DEIN-GOOGLE-KEY-HIER")
    print()
    print("Oder permanent:")
    print("echo 'export GOOGLE_API_KEY=DEIN-GOOGLE-KEY-HIER' >> ~/.zshrc")
    print("source ~/.zshrc")

    print("\n🧪 SCHRITT 3: TESTEN")
    print("python3 test_deepagents_gemini.py")

    print("\n" + "=" * 60)
    print("🎯 WELCHEN KEY SOLL ICH NUTZEN?")
    print("=" * 60)

    print("\n✅ OPENROUTER (Empfohlen):")
    print("• Free Models verfügbar (kostenlos)")
    print("• Viele Modelle zur Auswahl")
    print("• Bessere Kontrolle über Kosten")
    print("• Kein Vendor Lock-in")

    print("\n✅ GOOGLE GEMINI (Alternative):")
    print("• Einfacherer Setup")
    print("• Gute Qualität")
    print("• Aber: Nur Google Modelle")

    print("\n" + "=" * 60)
    print("🚀 SOFORT STARTEN")
    print("=" * 60)

    print("\n🔥 SCHNELLWEG (OpenRouter):")
    print("1. https://openrouter.ai/ → Sign Up")
    print("2. https://openrouter.ai/settings/credits → $5 hinzufügen")
    print("3. https://openrouter.ai/settings/keys → Key erstellen")
    print("4. export OPENROUTER_API_KEY=dein-key")
    print("5. python3 banking_deep_agents_poc.py")

    print("\n📞 BENÖTIGST DU HILFE?")
    print("• OpenRouter Docs: https://openrouter.ai/docs")
    print("• Google AI Studio: https://aistudio.google.com")
    print("• Test-Skripte sind bereits vorbereitet!")


def create_quick_setup_script():
    script_content = """#!/bin/bash
# Quick Setup Script für OpenRouter + Deep Agents

echo "🚀 DEEP AGENTS QUICK SETUP"
echo "=========================="

echo ""
echo "📋 CHECKLISTE:"
echo "□ OpenRouter Konto erstellt: https://openrouter.ai/"
echo "□ Credits hinzugefügt: https://openrouter.ai/settings/credits"
echo "□ API Key erstellt: https://openrouter.ai/settings/keys"
echo ""

read -p "🔑 Dein OpenRouter API Key (sk-or-v1-...): " api_key

if [[ $api_key == sk-or-v1-* ]]; then
    echo "✅ API Key Format korrekt"

    # Setze temporäre Variable
    export OPENROUTER_API_KEY=$api_key
    echo "✅ OPENROUTER_API_KEY gesetzt"

    # Füge zu ~/.zshrc hinzu
    echo "export OPENROUTER_API_KEY=$api_key" >> ~/.zshrc
    echo "✅ Permanent in ~/.zshrc gespeichert"

    echo ""
    echo "🧪 TESTE VERBINDUNG..."
    python3 openrouter_test.py

    echo ""
    echo "🏦 START BANKING DEMO..."
    python3 banking_deep_agents_poc.py

else
    echo "❌ API Key Format falsch. Muss mit 'sk-or-v1-' beginnen"
fi
"""

    with open("quick_setup.sh", "w") as f:
        f.write(script_content)

    print("✅ quick_setup.sh erstellt")
    print("🚀 Ausführen mit: bash quick_setup.sh")


def check_current_status():
    print("\n🔍 AKTUELLER STATUS CHECK")
    print("=" * 60)

    import os

    # Check OpenRouter
    openrouter_key = os.getenv("OPENROUTER_API_KEY")
    if openrouter_key:
        if openrouter_key.startswith("sk-or-v1-"):
            print("✅ OPENROUTER_API_KEY: gesetzt und korrekt formatiert")
        else:
            print("⚠️  OPENROUTER_API_KEY: gesetzt aber falsches Format")
    else:
        print("❌ OPENROUTER_API_KEY: nicht gesetzt")

    # Check Google
    google_key = os.getenv("GOOGLE_API_KEY")
    if google_key:
        print("✅ GOOGLE_API_KEY: gesetzt")
    else:
        print("❌ GOOGLE_API_KEY: nicht gesetzt")

    print("\n📝 BENÖTIGTE DATEIEN SIND BEREIT:")
    files = [
        "openrouter_test.py",
        "banking_deep_agents_poc.py",
        "deep_agents_openrouter_poc.py",
        "test_deepagents_gemini.py",
    ]

    for file in files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file}")


def main():
    print_setup_guide()
    create_quick_setup_script()
    check_current_status()

    print("\n🎯 ZUSAMMENFASSUNG:")
    print("=" * 60)
    print("🔑 HAUPT-KEY: OpenRouter API Key (sk-or-v1-*)")
    print("🔗 Erstellen: https://openrouter.ai/settings/keys")
    print("💰 Kosten: Ab $5 oder Free Models")
    print("🧪 Test: python3 openrouter_test.py")
    print("🏦 Demo: python3 banking_deep_agents_poc.py")


if __name__ == "__main__":
    main()
