"""
A simple, direct, and dependency-free script to verify Groq API connectivity.
This script bypasses all internal abstractions to provide a definitive test.
"""

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
import openai
from dotenv import load_dotenv


def verify_groq_connectivity():
    """Directly tests the Groq API without any project abstractions."""
    print("--- 🧪 Starting Direct Groq API Verification ---")
    load_dotenv(dotenv_path=PROJECT_ROOT / ".env")
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print("🔴 FATAL: GROQ_API_KEY not found in your .env file.")
        return
    print("   - GROQ_API_KEY found.")
    try:
        print("   - Initializing direct OpenAI client for Groq...")
        client = openai.OpenAI(
            api_key=api_key, base_url="https://api.groq.com/openai/v1"
        )
        print("   - Sending test message...")
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": "Is this a direct API test?"}],
            model="llama-3.1-8b-instant",
            temperature=0.1,
            max_tokens=50,
        )
        response = chat_completion.choices[0].message.content
        print("\n" + "=" * 60)
        print("✅✅✅ SUCCESS: Direct connection to Groq API is working.")
        print(f'   - Model responded: "{response}"')
        print("=" * 60)
    except openai.AuthenticationError:
        print("\n" + "!" * 60)
        print("🔴🔴🔴 FAILED: Authentication Error.")
        print("   - Your GROQ_API_KEY is incorrect or has expired.")
        print("!" * 60)
    except openai.APIConnectionError as e:
        print("\n" + "!" * 60)
        print("🔴🔴🔴 FAILED: Network Connection Error.")
        print(
            f"   - Could not connect to the Groq API. Check your network or firewall."
        )
        print(f"   - Details: {e.__cause__}")
        print("!" * 60)
    except Exception as e:
        print("\n" + "!" * 60)
        print(f"🔴🔴🔴 FAILED: An unexpected error occurred.")
        print(f"   - Error Type: {type(e).__name__}")
        print(f"   - Details: {e}")
        print("!" * 60)


if __name__ == "__main__":
    verify_groq_connectivity()
