#!/usr/bin/env python3
"""
Deep Agents mit OpenRouter - Optimiert für Low Credits
"""

import os
import sys

sys.path.append("venv_deepagents/lib/python3.13/site-packages")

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
            system_prompt="You are a helpful assistant. Be concise.",
        )

        print("🔄 Teste einfache Aufgabe...")
        result = agent.invoke(
            {"messages": [{"role": "user", "content": "Führe Task 'test' aus"}]}
        )

        print(f"✅ Ergebnis: {result}")

    except Exception as e:
        print(f"❌ Fehler: {e}")
        print("\n💡 TIPP: Versuche $5 Credits zu kaufen")


if __name__ == "__main__":
    test_deep_agents_optimized()
