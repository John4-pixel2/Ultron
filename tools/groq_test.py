"""
Standalone script to verify connectivity to the Groq API.
"""

import os
import sys
import traceback
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from dotenv import load_dotenv
from src.ai.grok_interface import GrokAPIClient


def test_groq_api():
    """Tests the Groq API connectivity and authentication."""
    print("🧪 Testing Groq API connectivity...")
    load_dotenv(dotenv_path=PROJECT_ROOT / ".env")
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print("🔴 ERROR: GROQ_API_KEY not found in your .env file.")
        return
    print("   - API key found.")
    try:
        client = GrokAPIClient(api_key=api_key)
        if not client.is_available():
            print(
                "🔴 ERROR: Client initialization failed. The client is not available."
            )
            return
        print(f"   - Client created successfully for model: {client.model}")
    except Exception as e:
        print(f"🔴 ERROR: Failed to create GrokAPIClient: {e}")
        return
    try:
        print("   - Sending a test message to the API...")
        response = client.get_text_response(
            system="You are a helpful assistant.", user="Hello, world!"
        )
        if response.get("success"):
            print("   - API call successful.")
            message_object = response.get("content")
            response_text = (
                message_object.content
                if hasattr(message_object, "content")
                else str(message_object)
            )
            print("\n" + "=" * 50)
            print("✅ SUCCESS: Groq API is reachable and responding.")
            print(f"   - Response: {response_text}")
            print("=" * 50)
        else:
            error_details = response.get("error", "No details provided.")
            print("\n🔴 FAILED: The API returned an error.")
            print(f"   - Details: {error_details}")
    except Exception as e:
        print(f"\n🔴 FAILED: An unexpected error occurred during the API call: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    test_groq_api()
