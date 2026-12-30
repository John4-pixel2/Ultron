"""
A simple, direct script to verify Hugging Face API key validity.
"""

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from dotenv import load_dotenv


def verify_huggingface_connectivity():
    """Directly tests the Hugging Face API token."""
    print("--- 🧪 Starting Direct Hugging Face API Verification ---")
    load_dotenv(dotenv_path=PROJECT_ROOT / ".env")
    api_key = os.environ.get("HUGGINGFACE_API_KEY")
    if not api_key:
        print("🔴 FATAL: HUGGINGFACE_API_KEY not found in your .env file.")
        return
    print("   - HUGGINGFACE_API_KEY found.")
    try:
        from huggingface_hub import whoami
        from huggingface_hub.utils import HfHubHTTPError

        print("   - Verifying token with the Hugging Face Hub...")
        user_info = whoami(token=api_key)
        username = user_info.get("name")
        print("\n" + "=" * 60)
        print(f"✅✅✅ SUCCESS: Direct connection to Hugging Face API is working.")
        print(f"   - Your token is valid for user: '{username}'")
        print("=" * 60)
    except HfHubHTTPError as e:
        print("\n" + "!" * 60)
        if "401" in str(e):
            print("🔴🔴🔴 FAILED: Authentication Error.")
            print("   - Your HUGGINGFACE_API_KEY is incorrect or has been revoked.")
        else:
            print("🔴🔴🔴 FAILED: API Connection Error.")
            print(f"   - Could not connect to the Hugging Face Hub. Details: {e}")
        print("!" * 60)
    except ImportError:
        print("\n" + "!" * 60)
        print("🔴🔴🔴 FAILED: `huggingface_hub` library not found.")
        print("   - Please run: pip install huggingface_hub")
        print("!" * 60)
    except Exception as e:
        print("\n" + "!" * 60)
        print(f"🔴🔴🔴 FAILED: An unexpected error occurred.")
        print(f"   - Error Type: {type(e).__name__}")
        print(f"   - Details: {e}")
        print("!" * 60)


if __name__ == "__main__":
    verify_huggingface_connectivity()
