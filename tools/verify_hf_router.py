"""
Tests the Hugging Face Inference Router API for a specific Qwen model.
This uses the professional, OpenAI-compatible endpoint.
"""

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from dotenv import load_dotenv


def verify_hf_router():
    """Tests the HF Inference Router with the specified Qwen model."""
    print("--- 🧪 Starting Hugging Face Inference Router Verification ---")
    load_dotenv(dotenv_path=PROJECT_ROOT / ".env")
    api_key = os.environ.get("HUGGINGFACE_API_KEY")
    if not api_key:
        print("🔴 FATAL: HUGGINGFACE_API_KEY not found in your .env file.")
        return
    print("   - HUGGINGFACE_API_KEY found.")
    try:
        from openai import OpenAI
    except ImportError:
        print(
            "🔴 FATAL: The 'openai' library is not installed. Please run: pip install openai"
        )
        return
    try:
        client = OpenAI(
            base_url="https://router.huggingface.co/v1", api_key=api_key, timeout=20.0
        )
        print("   - OpenAI client configured for HF Inference Router.")
    except Exception as e:
        print(f"🔴 FAILED: Could not initialize the OpenAI client: {e}")
        return
    model_name = "Qwen/Qwen3-VL-235B-A22B-Instruct:novita"
    try:
        print(f"   - Sending test prompt to model: {model_name}...")
        completion = client.chat.completions.create(
            model=model_name,
            messages=[
                {
                    "role": "user",
                    "content": "This is a test. Respond with one word: Success.",
                }
            ],
            max_tokens=10,
        )
        response = completion.choices[0].message.content
        print("\n" + "=" * 60)
        print("✅✅✅ SUCCESS: Connection to HF Inference Router is working.")
        print(f'   - Model responded: "{response}"')
        print("=" * 60)
    except openai.AuthenticationError:
        print("\n" + "!" * 60)
        print("🔴🔴🔴 FAILED: Authentication Error.")
        print("   - Your HUGGINGFACE_API_KEY is incorrect or has been revoked.")
        print("!" * 60)
    except openai.NotFoundError as e:
        print("\n" + "!" * 60)
        print("🔴🔴🔴 FAILED: Model Not Found or Permission Error.")
        print(
            f"   - The model '{model_name}' may not be available or you lack permissions."
        )
        print(f"   - Details: {e}")
        print("!" * 60)
    except Exception as e:
        print("\n" + "!" * 60)
        print(f"🔴🔴🔴 FAILED: An unexpected error occurred.")
        print(f"   - Error Type: {type(e).__name__}")
        print(f"   - Details: {e}")
        print("!" * 60)


if __name__ == "__main__":
    verify_hf_router()
