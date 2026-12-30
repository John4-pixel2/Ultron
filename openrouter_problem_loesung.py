#!/usr/bin/env python3
"""
PROBLEM LÖSUNG: OpenRouter API Probleme
Rate Limiting & Credits - Lösungen und Workarounds
"""


def analyze_problems():
    print("🔍 PROBLEM ANALYSE")
    print("=" * 50)

    print("\n❌ PROBLEM 1: Rate Limiting (Error 429)")
    print("• Free Model ist temporär überlastet")
    print("• Venice Provider hat Limits erreicht")
    print("• Lösung: Eigene Keys oder warten")

    print("\n❌ PROBLEM 2: Nicht genug Credits (Error 402)")
    print("• Du hast 1333 Tokens, brauchst 8192")
    print("• Free Account reicht nicht für große Anfragen")
    print("• Lösung: Credits aufladen oder kleinere Anfragen")


def solutions():
    print("\n🚀 LÖSUNGEN")
    print("=" * 50)

    print("\n🥇 LÖSUNG 1: CREDITS AUFLADEN (EMPFOHLEN)")
    print("1. https://openrouter.ai/settings/credits")
    print("2. Mindestens $5 hinzufügen")
    print("3. Danach funktionieren Premium Models")

    print("\n🥈 LÖSUNG 2: EIGENE KEYS (FÜR FREE MODELS)")
    print("1. https://openrouter.ai/settings/integrations")
    print("2. Venice AI Key hinzufügen")
    print("3. Oder andere Provider Keys")

    print("\n🥉 LÖSUNG 3: KLEINERE ANFRAGEN")
    print("• max_tokens reduzieren")
    print("• Kürzere Prompts")
    print("• Einfachere Aufgaben")


def create_optimized_test():
    test_code = '''#!/usr/bin/env python3
"""
Optimierter OpenRouter Test mit kleineren Anfragen
"""

import os
from openai import OpenAI

def test_optimized():
    print("🧪 OPTIMIERTER OPENROUTER TEST")
    print("=" * 40)

    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("❌ OPENROUTER_API_KEY nicht gesetzt")
        return

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    # Test 1: Sehr kleine Anfrage (Free Model)
    try:
        print("🔄 Test 1: Mini-Anfrage (Free Model)...")
        response = client.chat.completions.create(
            model="meta-llama/llama-3.2-3b-instruct:free",
            messages=[
                {"role": "user", "content": "Hi"}
            ],
            max_tokens=50,  # Sehr klein!
        )
        print(f"✅ Free Model: {response.choices[0].message.content}")
    except Exception as e:
        print(f"❌ Free Model: {e}")

    # Test 2: Kleine Anfrage (Premium - falls Credits vorhanden)
    try:
        print("\\n🔄 Test 2: Kleine Anfrage (Premium)...")
        response = client.chat.completions.create(
            model="anthropic/claude-3-haiku",  # Günstiger als Sonnet!
            messages=[
                {"role": "user", "content": "Was ist Banking in 1 Satz?"}
            ],
            max_tokens=100,  # Klein halten
        )
        print(f"✅ Premium: {response.choices[0].message.content}")
    except Exception as e:
        print(f"❌ Premium: {e}")

    # Test 3: Günstigstes Premium Model
    try:
        print("\\n🔄 Test 3: Günstigstes Model...")
        response = client.chat.completions.create(
            model="microsoft/wizardlm-2-8x22b",  # Oft kostenlos!
            messages=[
                {"role": "user", "content": "1+1=?"}
            ],
            max_tokens=10,
        )
        print(f"✅ Günstigstes: {response.choices[0].message.content}")
    except Exception as e:
        print(f"❌ Günstigstes: {e}")

if __name__ == "__main__":
    test_optimized()
'''

    with open("optimized_openrouter_test.py", "w") as f:
        f.write(test_code)

    print("✅ optimized_openrouter_test.py erstellt")


def create_credits_guide():
    guide = """
🏦 CREDITS KAUFEN ANLEITUNG
==========================

🔗 SCHNELLWEG:
1. https://openrouter.ai/settings/credits
2. "Add Credits" klicken
3. $5 eingeben (Minimum)
4. Kreditkarte ausfüllen
5. "Purchase" klicken

💰 WAS BEKOMM ICH FÜR $5?
• Claude 3.5 Sonnet: ~1.6M Tokens
• GPT-4o: ~1M Tokens
• Llama 3.1 70B: ~5.7M Tokens
• DAS REICHT FÜR WOCHEN TESTEN!

💡 TIPPS:
• Start mit $5 zum Testen
• Später mehr bei Bedarf
• Cost Control im Dashboard aktivieren
• Daily Limits setzen
"""

    with open("credits_guide.txt", "w") as f:
        f.write(guide)

    print("✅ credits_guide.txt erstellt")


def create_deep_agents_optimized():
    optimized_code = '''#!/usr/bin/env python3
"""
Deep Agents mit OpenRouter - Optimiert für Low Credits
"""

import sys
import os
sys.path.append('venv_deepagents/lib/python3.13/site-packages')

from deepagents import create_deep_agent
from langchain_openai import ChatOpenAI

def simple_task(task: str) -> str:
    """Execute a simple task."""
    return f"Task '{task}' completed successfully."

def test_deep_agents_optimized():
    print("🧠 DEEP AGENTS - OPTIMIERTER TEST")
    print("=" * 50)

    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("❌ OPENROUTER_API_KEY nicht gesetzt")
        return

    # Günstigstes Model verwenden
    model = ChatOpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
        model="microsoft/wizardlm-2-8x22b",  # Oft kostenlos!
        max_tokens=100,  # WICHTIG: Kleines Limit!
    )

    try:
        # Deep Agent mit minimalem Setup
        agent = create_deep_agent(
            model=model,
            tools=[simple_task],
            system_prompt="You are a helpful assistant. Be concise."
        )

        print("🔄 Teste einfache Aufgabe...")
        result = agent.invoke({
            "messages": [
                {"role": "user", "content": "Führe Task 'test' aus"}
            ]
        })

        print(f"✅ Ergebnis: {result}")

    except Exception as e:
        print(f"❌ Fehler: {e}")
        print("\\n💡 TIPP: Versuche $5 Credits zu kaufen")

if __name__ == "__main__":
    test_deep_agents_optimized()
'''

    with open("deep_agents_optimized.py", "w") as f:
        f.write(optimized_code)

    print("✅ deep_agents_optimized.py erstellt")


def main():
    print("🔧 OPENROUTER PROBLEM LÖSUNG")
    print("=" * 60)

    analyze_problems()
    solutions()
    create_optimized_test()
    create_credits_guide()
    create_deep_agents_optimized()

    print("\n🎯 SOFORT LÖSEN:")
    print("=" * 60)
    print("🥇 BESTE LÖSUNG:")
    print("1. https://openrouter.ai/settings/credits")
    print("2. $5 hinzufügen (5 Minuten)")
    print("3. python3 deep_agents_optimized.py")

    print("\n🥈 KOSTENLOSE LÖSUNG:")
    print("1. python3 optimized_openrouter_test.py")
    print("2. Warten bis Free Model wieder verfügbar")

    print("\n🥉 NOTLÖSUNG:")
    print("1. max_tokens reduzieren")
    print("2. Kürzere Prompts")
    print("3. Einfachere Aufgaben")


if __name__ == "__main__":
    main()
