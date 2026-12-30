#!/usr/bin/env python3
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
            messages=[{"role": "user", "content": "Hi"}],
            max_tokens=50,  # Sehr klein!
        )
        print(f"✅ Free Model: {response.choices[0].message.content}")
    except Exception as e:
        print(f"❌ Free Model: {e}")

    # Test 2: Kleine Anfrage (Premium - falls Credits vorhanden)
    try:
        print("\n🔄 Test 2: Kleine Anfrage (Premium)...")
        response = client.chat.completions.create(
            model="anthropic/claude-3-haiku",  # Günstiger als Sonnet!
            messages=[{"role": "user", "content": "Was ist Banking in 1 Satz?"}],
            max_tokens=100,  # Klein halten
        )
        print(f"✅ Premium: {response.choices[0].message.content}")
    except Exception as e:
        print(f"❌ Premium: {e}")

    # Test 3: Günstigstes Premium Model
    try:
        print("\n🔄 Test 3: Günstigstes Model...")
        response = client.chat.completions.create(
            model="microsoft/wizardlm-2-8x22b",  # Oft kostenlos!
            messages=[{"role": "user", "content": "1+1=?"}],
            max_tokens=10,
        )
        print(f"✅ Günstigstes: {response.choices[0].message.content}")
    except Exception as e:
        print(f"❌ Günstigstes: {e}")


if __name__ == "__main__":
    test_optimized()
