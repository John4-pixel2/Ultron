#!/usr/bin/env python3
"""
Google Gemini API Key Setup - Schritt für Schritt Anleitung
"""


def print_gemini_setup():
    print("🔑 GOOGLE GEMINI API KEY ANLEITUNG")
    print("=" * 60)

    print("\n📝 SCHITT 1: GOOGLE AI STUDIO ÖFFNEN")
    print("🔗 Link: https://aistudio.google.com/app/apikey")
    print("• Mit Google Account anmelden")
    print("• Falls neu: Kurze Registrierung")

    print("\n🔑 SCHITT 2: API KEY ERSTELLEN")
    print("1. Auf 'Create API Key' klicken")
    print("2. Projekt auswählen (oder neues erstellen)")
    print("3. Key wird generiert und angezeigt")
    print("4. Key kopieren (beginnt meist mit 'AIza...')")

    print("\n⚙️ SCHITT 3: API KEY SETZEN")
    print("Im Terminal ausführen:")
    print("export GOOGLE_API_KEY=AIzaDeinKeyHier")
    print()
    print("Oder permanent in ~/.zshrc:")
    print("echo 'export GOOGLE_API_KEY=AIzaDeinKeyHier' >> ~/.zshrc")
    print("source ~/.zshrc")

    print("\n🧪 SCHITT 4: TESTEN")
    print("python3 test_gemini_simple.py")


def create_simple_test():
    test_code = '''#!/usr/bin/env python3
"""
Einfacher Google Gemini Test - Ohne Deep Agents
"""

import os

try:
    from google import genai

    def test_gemini():
        print("🧪 GOOGLE GEMINI EINFACHER TEST")
        print("=" * 40)

        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            print("❌ GOOGLE_API_KEY nicht gesetzt")
            print("📝 Setup: export GOOGLE_API_KEY=dein-key")
            return

        print("✅ API Key gefunden")

        try:
            client = genai.Client(api_key=api_key)

            response = client.models.generate_content(
                model="gemini-2.0-flash-exp",
                contents="Erkläre Banking in einem Satz"
            )

            print(f"✅ Antwort: {response.text}")

        except Exception as e:
            print(f"❌ Fehler: {e}")

    if __name__ == "__main__":
        test_gemini()

except ImportError:
    print("❌ google-genai nicht installiert")
    print("📝 Installation:")
    print("pip install google-genai")
    print("oder")
    print("source venv_deepagents/bin/activate && pip install google-genai")
'''

    with open("test_gemini_simple.py", "w") as f:
        f.write(test_code)

    print("✅ test_gemini_simple.py erstellt")


def create_installation_guide():
    guide = """
📦 GOOGLE GENAI INSTALLATION
===========================

🔗 METHODE 1: In Virtual Environment
source venv_deepagents/bin/activate
pip install google-genai

🔗 METHODE 2: Global Installation
pip install google-genai

🔗 METHODE 3: Mit pipx (isoliert)
pipx install google-genai

🧪 NACH INSTALLATION:
export GOOGLE_API_KEY=dein-key
python3 test_gemini_simple.py

💡 TIPPS:
• Nutze das venv_deepagents Environment (bereits vorhanden)
• google-genai ist die offizielle Google Library
• Funktioniert besser als ältere Libraries
"""

    with open("gemini_installation.txt", "w") as f:
        f.write(guide)

    print("✅ gemini_installation.txt erstellt")


def create_troubleshooting():
    troubleshooting = """
🔧 GEMINI TROUBLESHOOTING
========================

❌ Problem: "ImportError: No module named 'google'"
Lösung: pip install google-genai

❌ Problem: "API Key not working"
Lösung:
• Key neu von https://aistudio.google.com/app/apikey holen
• Sicherstellen dass Key mit "AIza" beginnt
• export GOOGLE_API_KEY=neuer_key

❌ Problem: "Permission denied"
Lösung: Google AI Studio API aktivieren

❌ Problem: "Rate limit exceeded"
Lösung: Warten oder Free Tier Limits prüfen

✅ WORKING SETUP:
source venv_deepagents/bin/activate
export GOOGLE_API_KEY=AIzaDeinKey
python3 test_gemini_simple.py
"""

    with open("gemini_troubleshooting.txt", "w") as f:
        f.write(troubleshooting)

    print("✅ gemini_troubleshooting.txt erstellt")


def main():
    print("🌟 GOOGLE GEMINI KOMPLETT-SETUP")
    print("=" * 60)

    print_gemini_setup()
    create_simple_test()
    create_installation_guide()
    create_troubleshooting()

    print("\n🚀 DEIN NEXT STEP:")
    print("=" * 60)
    print("1. 🔗 https://aistudio.google.com/app/apikey")
    print("2. 🔑 'Create API Key' klicken")
    print("3. 📋 Key kopieren")
    print("4. ⌨️  export GOOGLE_API_KEY=dein-key")
    print("5. 🧪 python3 test_gemini_simple.py")

    print("\n💡 ALTERNATIVE (wenn du keinen Key willst):")
    print("• OpenRouter mit $5 Credits: https://openrouter.ai/settings/credits")
    print("• Oder warte bis Free Models wieder verfügbar")


if __name__ == "__main__":
    main()
