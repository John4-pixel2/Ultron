#!/usr/bin/env python3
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
            messages=[{"role": "user", "content": "Was ist Banking?"}],
        )
        print(f"✅ Free Model Antwort: {response.choices[0].message.content[:100]}...")
    except Exception as e:
        print(f"❌ Free Model Fehler: {e}")

    # Test mit Premium Model (wenn Credits vorhanden)
    try:
        print("🔄 Teste Premium Model...")
        response = client.chat.completions.create(
            model="anthropic/claude-3.5-sonnet",
            messages=[{"role": "user", "content": "Erkläre Deep Agents in 2 Sätzen"}],
        )
        print(
            f"✅ Premium Model Antwort: {response.choices[0].message.content[:100]}..."
        )
    except Exception as e:
        print(f"❌ Premium Model Fehler: {e}")


if __name__ == "__main__":
    test_openrouter()
