#!/usr/bin/env python3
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
                model="gemini-2.0-flash-exp", contents="Erkläre Banking in einem Satz"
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
