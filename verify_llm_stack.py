# verify_llm_stack.py
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import asyncio

# --- Robust Path Setup ---
PROJECT_ROOT = Path(__file__).parent
sys.path.append(str(PROJECT_ROOT))
SRC_DIR = PROJECT_ROOT / "src"
if SRC_DIR.exists() and str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

print("--- FreeLLMAPI Stack Health Check ---")

# 1. Load Environment
env_path = PROJECT_ROOT / '.env'
if not env_path.exists():
    print(f"❌ FATAL: .env file not found at {env_path}")
    sys.exit(1)

load_dotenv(dotenv_path=env_path)
print(f"✅ Loaded environment from: {env_path}")

# 2. Check for API Key
free_llm_api_key = os.getenv("FREE_LLM_API_KEY")
if not free_llm_api_key:
    print("❌ FATAL: FREE_LLM_API_KEY is not set in your .env file.")
    sys.exit(1)
print("✅ FREE_LLM_API_KEY is set.")

# --- Import Client AFTER path setup ---
try:
    from ai.unified_llm_client import UnifiedLLMClient, LLMProvider
except ImportError as e:
    print(f"\n❌ FATAL: Could not import UnifiedLLMClient. Check PYTHONPATH.")
    print(f"   Error: {e}")
    sys.exit(1)

# 3. Define models to test across different free providers
# We select a representative model from each major free tier you listed.
MODELS_TO_TEST = {
    "Groq": "groq/llama-3.1-8b-instant",
    "OpenRouter": "openrouter/google/gemma-4-31b-it:free",
    "Cloudflare": "cloudflare/@cf/qwen/qwen3-30b-a3b-fp8",
    "GitHub": "github/openai/gpt-4o",
    "Pollinations": "pollinations/openai-fast",
    "LLM7": "llm7/gpt-oss-20b",
}

async def run_test():
    """Initializes the client and runs tests against the specified models."""
    print("\n--- Initializing Client ---")
    try:
        # We force the use of FreeLLMAPI to ensure we're testing the correct stack
        client = UnifiedLLMClient(force_provider=LLMProvider.FREE_LLM_API)
        print("✅ UnifiedLLMClient initialized, forcing FreeLLMAPI provider.")
    except Exception as e:
        print(f"❌ FATAL: Failed to initialize UnifiedLLMClient: {e}")
        return

    print("\n--- Testing Individual Models ---")
    all_successful = True
    for provider_name, model_id in MODELS_TO_TEST.items():
        print(f"\n⏳ Testing {provider_name} ({model_id})...")
        try:
            response = await asyncio.to_thread(
                client.get_text_response,
                model=model_id,
                system_prompt="You are a helpful assistant.",
                user_prompt="Say 'Hello, World!' in one word."
            )
            
            if response and response.get('success'):
                content = response.get('content', '').strip()
                if "error" in content.lower() or "invalid" in content.lower():
                     print(f"  ❌ FAILED: {provider_name} ({model_id}) - API returned an error message.")
                     print(f"     Response: {content}")
                     all_successful = False
                else:
                    print(f"  ✅ SUCCESS: {provider_name} ({model_id})")
                    print(f"     Response: {content}")
            else:
                print(f"  ❌ FAILED: {provider_name} ({model_id}) - The request did not succeed.")
                print(f"     Full Response: {response}")
                all_successful = False

        except Exception as e:
            print(f"  ❌ CRITICAL FAILURE: {provider_name} ({model_id}) - An exception occurred.")
            print(f"     Error: {type(e).__name__}: {e}")
            all_successful = False

    print("\n--- Health Check Summary ---")
    if all_successful:
        print("\n🎉 ALL TESTED MODELS RESPONDED SUCCESSFULLY! The FreeLLMAPI stack is operational. 🎉")
    else:
        print("\n⚠️ Some models failed. Please check the logs above and ensure:")
        print("   1. The `freellmapi` server is running (`npm run dev`).")
        print("   2. Your `FREE_LLM_API_KEY` is correct and has access to these models.")
        print("   3. The individual free services (Groq, OpenRouter, etc.) are online.")

if __name__ == "__main__":
    # Check if the server is running first
    try:
        requests.get(os.getenv("FREE_LLM_API_URL", "http://localhost:3001/v1").replace('/v1', '/models/chat'), timeout=2)
    except requests.exceptions.ConnectionError:
        print("\n❌ FATAL: Could not connect to the FreeLLMAPI server.")
        print("   Please ensure the server is running (`npm run dev` in the `freellmapi` directory) before running this script.")
        sys.exit(1)
    
    asyncio.run(run_test())
