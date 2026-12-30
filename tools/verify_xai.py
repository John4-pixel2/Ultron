"""
A low-level, direct HTTP script to verify xAI Grok API connectivity.
This definitive version uses the correct endpoint and model name based on user research.
"""

import json
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from dotenv import load_dotenv


def verify_xai_raw():
    """Directly tests the xAI API using raw HTTP requests with corrected parameters."""
    print("--- 🧪 Starting DEFINITIVE RAW HTTP Verification for xAI Grok API ---")
    load_dotenv(dotenv_path=PROJECT_ROOT / ".env")
    api_key = os.environ.get("GROQ4_API_KEY")
    if not api_key:
        print("🔴 FATAL: GROQ4_API_KEY not found in your .env file.")
        return
    print("   - GROQ4_API_KEY found.")
    try:
        import requests
    except ImportError:
        print(
            "🔴 FATAL: The 'requests' library is not installed. Please run: pip install requests"
        )
        return
    url = "https://api.x.ai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": "grok-4",
        "messages": [
            {"role": "user", "content": "Is this a raw HTTP API test for grok-4?"}
        ],
        "temperature": 0.1,
        "max_tokens": 50,
    }
    try:
        print(f"   - Sending raw POST request to {url}...")
        response = requests.post(url, headers=headers, json=payload, timeout=20)
        print("\n" + "=" * 60)
        print("✅✅✅ RESPONSE RECEIVED FROM SERVER ✅✅✅")
        print(f"   - HTTP Status Code: {response.status_code}")
        print("   - Server Response Body (Raw Text):")
        print("-" * 20)
        print(response.text)
        print("-" * 20)
        print("=" * 60)
        if response.status_code == 200:
            try:
                response_json = response.json()
                if response_json.get("choices"):
                    print(
                        "\n🔬 Interpretation: SUCCESS! The API key, URL, and model name are correct."
                    )
                else:
                    print(
                        "\n🔬 Interpretation: PARTIAL SUCCESS. The server responded with 200 OK, but the response is not a valid completion. Check the raw text above for error messages."
                    )
            except json.JSONDecodeError:
                print(
                    "\n🔬 Interpretation: FAILED. The server responded with 200 OK, but the body was not valid JSON."
                )
        elif response.status_code == 401:
            print(
                "\n🔬 Interpretation: FAILED. Authentication error. Your API key is invalid or expired."
            )
        elif response.status_code == 404:
            print("\n🔬 Interpretation: FAILED. Not Found error. The URL is incorrect.")
        else:
            print(
                f"\n🔬 Interpretation: FAILED. The server returned an unexpected HTTP status {response.status_code}."
            )
    except requests.exceptions.Timeout:
        print(
            "\n🔴🔴🔴 FAILED: The request timed out. The server is not responding or is blocked."
        )
    except requests.exceptions.RequestException as e:
        print(f"\n🔴🔴🔴 FAILED: A network error occurred: {e}")
    except Exception as e:
        print(f"\n🔴🔴🔴 FAILED: An unexpected local error occurred: {e}")


if __name__ == "__main__":
    verify_xai_raw()
