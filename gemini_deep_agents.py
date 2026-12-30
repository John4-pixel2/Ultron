#!/usr/bin/env python3
"""
Google Gemini Alternative für Deep Agents
Funktioniert ohne Credits und Tool Use
"""

import os
import sys

sys.path.append("venv_deepagents/lib/python3.13/site-packages")

from deepagents import create_deep_agent
from langchain_google_genai import ChatGoogleGenerativeAI


def simple_analysis(task: str) -> str:
    """Einfache Analyse ohne Tool Use."""
    return f"Analyse für '{task}' wurde durchgeführt."


def test_gemini_deep_agents():
    print("🧠 DEEP AGENTS MIT GOOGLE GEMINI")
    print("=" * 50)

    # Check for Google API Key
    google_key = os.getenv("GOOGLE_API_KEY")
    if not google_key:
        print("❌ GOOGLE_API_KEY nicht gesetzt")
        print("📝 Setup:")
        print("1. https://aistudio.google.com/app/apikey")
        print("2. 'Create API Key' klicken")
        print("3. Key kopieren")
        print("4. export GOOGLE_API_KEY=dein-key")
        return

    print("✅ Google API Key gefunden")

    try:
        # Create Deep Agent with Gemini
        agent = create_deep_agent(
            model=ChatGoogleGenerativeAI(model="gemini-pro"),
            tools=[simple_analysis],
            system_prompt="You are a helpful banking assistant. Be concise and practical.",
        )

        print("\n🔄 Teste Banking Security Analyse...")
        result1 = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": "Analysiere die Sicherheit unseres Banking Systems",
                    }
                ]
            }
        )
        print(f"✅ Ergebnis: {str(result1)[:200]}...")

        print("\n🔄 Teste Customer Service...")
        result2 = agent.invoke(
            {"messages": [{"role": "user", "content": "Hilfe bei Kontoüberweisung"}]}
        )
        print(f"✅ Ergebnis: {str(result2)[:200]}...")

        print("\n🔄 Teste Compliance Check...")
        result3 = agent.invoke(
            {"messages": [{"role": "user", "content": "Prüfe GDPR Compliance"}]}
        )
        print(f"✅ Ergebnis: {str(result3)[:200]}...")

        print("\n🎉 GEMINI DEEP AGENTS ERFOLGREICH!")

    except Exception as e:
        print(f"❌ Fehler: {e}")


def create_gemini_setup_guide():
    guide = """
🔑 GOOGLE GEMINI API SETUP
==========================

📝 SCHNELLANLEITUNG:
1. https://aistudio.google.com/app/apikey
2. Mit Google Account anmelden
3. "Create API Key" klicken
4. Key kopieren
5. export GOOGLE_API_KEY=dein-key

💰 KOSTEN:
• Free Tier: 60 Anfragen/Minute
• Danach: $0.50/1M Tokens
• Günstiger als OpenRouter!

🚀 START:
export GOOGLE_API_KEY=dein-key
python3 gemini_deep_agents.py

✅ VORTEILE vs OpenRouter:
• Kein Credit Kauf nötig
• Funktioniert sofort
• Günstiger für Tests
• Hohe Qualität
"""

    with open("gemini_setup.txt", "w") as f:
        f.write(guide)

    print("✅ gemini_setup.txt erstellt")


def compare_options():
    print("\n⚖️ OPENROUTER vs GEMINI VERGLEICH")
    print("=" * 50)

    comparison = [
        {
            "Kriterium": "Setup Zeit",
            "OpenRouter": "5-10 Minuten (Credits kaufen)",
            "Gemini": "2 Minuten (nur API Key)",
            "Sieger": "Gemini",
        },
        {
            "Kriterium": "Kosten",
            "OpenRouter": "$5 Minimum",
            "Gemini": "Free Tier verfügbar",
            "Sieger": "Gemini",
        },
        {
            "Kriterium": "Modelle",
            "OpenRouter": "300+ Modelle",
            "Gemini": "Nur Google Modelle",
            "Sieger": "OpenRouter",
        },
        {
            "Kriterium": "Tool Use",
            "OpenRouter": "✅ Volle Unterstützung",
            "Gemini": "⚠️  Eingeschränkt",
            "Sieger": "OpenRouter",
        },
        {
            "Kriterium": "Qualität",
            "OpenRouter": "Variable (je nach Modell)",
            "Gemini": "Sehr hoch",
            "Sieger": "Gleichstand",
        },
    ]

    for item in comparison:
        print(
            f"{item['Kriterium']:<15} | {item['OpenRouter']:<25} | {item['Gemini']:<25} | {item['Sieger']}"
        )

    print(f"\n🎯 EMPFEHLUNG:")
    print("• Für schnelle Tests: Gemini (kostenlos, sofort)")
    print("• Für volle Features: OpenRouter ($5, mehr Modelle)")


def main():
    print("🌟 DEEP AGENTS: GEMINI ALTERNATIVE")
    print("=" * 60)

    test_gemini_deep_agents()
    create_gemini_setup_guide()
    compare_options()

    print("\n🚀 DEINE OPTIONEN:")
    print("=" * 60)
    print("🥇 OPTION 1: GEMINI (SOFORT KOSTENLOS)")
    print("1. https://aistudio.google.com/app/apikey")
    print("2. API Key erstellen")
    print("3. export GOOGLE_API_KEY=dein-key")
    print("4. python3 gemini_deep_agents.py")

    print("\n🥈 OPTION 2: OPENROUTER ($5 INVESTITION)")
    print("1. https://openrouter.ai/settings/credits")
    print("2. $5 hinzufügen")
    print("3. python3 deep_agents_optimized.py")

    print("\n💡 MEINE EMPFEHLUNG:")
    print("Starte mit Gemini für schnelle Tests!")
    print("Später auf OpenRouter wechseln für volle Features.")


if __name__ == "__main__":
    main()
