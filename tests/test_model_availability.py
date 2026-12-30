
import os
import sys
from pathlib import Path

# Add project root to the Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from ai.unified_llm_client import UnifiedLLMClient, LLMProvider

def test_model_availability():
    """
    Tests if the UnifiedLLMClient can connect to the local FreeLLMAPI server.
    """
    print("--- 🧪 Running Model Availability Test ---")

    # Force the client to prefer the local FreeLLMAPI server
    os.environ['PREFER_FREE_LLMAPI'] = 'true'
    print("✅ Set PREFER_FREE_LLMAPI=true")

    try:
        # Initialize the client
        print("▶️  Initializing UnifiedLLMClient...")
        client = UnifiedLLMClient()

        # The client automatically tries to connect upon initialization.
        # We just need to check the result.
        active_provider = client.get_provider()
        print(f"ℹ️ Active provider: {active_provider.value}")

        if active_provider == LLMProvider.FREE_LLM_API:
            print("\n--- ✅ SUCCESS ---")
            print("The UnifiedLLMClient successfully connected to the local FreeLLMAPI server.")
        else:
            print("\n--- ❌ FAILURE ---")
            print("The UnifiedLLMClient could NOT connect to the local FreeLLMAPI server.")
            print(f"It fell back to '{active_provider.value}' mode.")
            print("\nPlease ensure the server is running on http://localhost:3001")

    except Exception as e:
        print("\n--- ❌ CRITICAL ERROR ---")
        print(f"An unexpected error occurred during the test: {e}")

if __name__ == "__main__":
    test_model_availability()
