"""
Standalone script to verify connectivity to the Deep Seek API.
"""

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
import openai
from dotenv import load_dotenv


def test_deepseek_api():
    """Tests the Deep Seek API connectivity and authentication."""
    print("🧪 Testing Deep Seek API connectivity...")
    load_dotenv(dotenv_path=PROJECT_ROOT / ".env")
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        print("🔴 ERROR: DEEPSEEK_API_KEY not found in your .env file.")
        print("   Please add it and try again.")
        return
    print("   - API key found.")
    try:
        client = openai.OpenAI(api_key=api_key, base_url="https://api.deepseek.com/v1")
        print("   - Client created successfully.")
    except Exception as e:
        print(f"🔴 ERROR: Failed to create OpenAI client: {e}")
        return
    try:
        print("   - Sending a test message to the API...")
        chat_completion = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Hello, world!"},
            ],
            max_tokens=100,
            temperature=0.7,
        )
        print("   - API call successful.")
        response_content = chat_completion.choices[0].message.content
        print("\n" + "=" * 50)
        print("✅ SUCCESS: Deep Seek API is reachable and responding.")
        print(f"   - Model: {chat_completion.model}")
        print(f"   - Response: {response_content}")
        print("=" * 50)
    except openai.AuthenticationError:
        print("\n🔴 FAILED: Authentication Error.")
        print("   - Please check if your DEEPSEEK_API_KEY is correct.")
    except openai.APIConnectionError as e:
        print("\n🔴 FAILED: Connection Error.")
        print(f"   - Could not connect to the API. Details: {e}")
    except Exception as e:
        print(f"\n🔴 FAILED: An unexpected error occurred: {e}")


if __name__ == "__main__":
    test_deepseek_api()
