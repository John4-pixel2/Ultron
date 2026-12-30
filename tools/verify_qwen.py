"""
A low-level, direct HTTP script to verify Alibaba Qwen API connectivity.
This bypasses all internal abstractions to provide a definitive test.
"""

import json
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from dotenv import load_dotenv


def verify_qwen_raw():
    """Directly tests the Qwen API using raw HTTP requests."""
    print("--- 🧪 Starting RAW HTTP Verification for Qwen API ---")
    load_dotenv(dotenv_path=PROJECT_ROOT / ".env")
    api_key = os.environ.get("QWEN_API_KEY")
    if not api_key:
        print("🔴 FATAL: QWEN_API_KEY not found in your .env file.")
        return
    print("   - QWEN_API_KEY found.")
    try:
        import requests
    except ImportError:
        print(
            "🔴 FATAL: The 'requests' library is not installed. Please run: pip install requests"
        )
        return
    url = (
        "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
    )
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": "qwen-turbo",
        "input": {
            "prompt": "Is this a raw HTTP API test for Qwen? Respond with a single word: Yes."
        },
        "parameters": {},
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
                if response_json.get("output") and response_json.get("code") is None:
                    print(
                        "\n🔬 Interpretation: SUCCESS! The API key and connection are valid."
                    )
                else:
                    error_code = response_json.get("code")
                    error_msg = response_json.get("message")
                    print(
                        f"\n🔬 Interpretation: FAILED. The API key is likely invalid or has an issue. Server responded with error code: {error_code} - {error_msg}"
                    )
            except json.JSONDecodeError:
                print(
                    "\n🔬 Interpretation: FAILED. The server responded with 200 OK, but the body was not valid JSON."
                )
        elif response.status_code == 401:
            print(
                "\n🔬 Interpretation: FAILED. Authentication error. Your API key is invalid."
            )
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
    verify_qwen_raw()
