# verify_freellm.py
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Ensure the project root and src folder are in the path
PROJECT_ROOT = Path(__file__).parent
sys.path.append(str(PROJECT_ROOT))
SRC_DIR = PROJECT_ROOT / "src"
if SRC_DIR.exists() and str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

print("--- FreeLLMAPI Connection Verification Script ---")

# 1. Load Environment
env_path = PROJECT_ROOT / '.env'
if not env_path.exists():
    print(f"❌ FATAL: .env file not found at {env_path}")
    sys.exit(1)

load_dotenv(dotenv_path=env_path)
print(f"✅ Loaded environment from: {env_path}")

# 2. Read and print variables for diagnosis
free_llm_api_key = os.getenv("FREE_LLM_API_KEY")

print("\n--- DIAGNOSING .env VALUES ---")
if not free_llm_api_key:
    print("⚠️ WARNING: FREE_LLM_API_KEY is not set in your .env file.")
else:
    print(f"✅ FREE_LLM_API_KEY is set.")
print("----------------------------")

# 3. Attempt to connect and get a response
try:
    from ai.freellmapi_client import FreeLLMAPIClient
    print("\n✅ FreeLLMAPIClient library imported successfully.")
    
    print("⏳ Initializing FreeLLMAPIClient...")
    # We force it to use a specific, known free model
    client = FreeLLMAPIClient(model="google/gemma-4-31b-it:free")
    
    if not client.is_available():
        print("❌ FAILED: client.is_available() returned False. The client could not connect or is in simulation mode.")
        sys.exit(1)
        
    print("✅ FreeLLMAPIClient initialized and reports as available.")

    print("⏳ Attempting to get a test response from model: google/gemma-4-31b-it:free...")
    response = client.get_text_response(
        system_prompt="You are a helpful assistant.",
        user_prompt="Say 'Hello, World!' in German."
    )
    
    if response and response.get('success'):
        print("\n🎉 --- VERIFICATION SUCCESSFUL --- 🎉")
        print("A successful response was received from the FreeLLMAPI stack.")
        print(f"   Model Response: {response.get('content')}")
    else:
        print("\n❌ --- VERIFICATION FAILED --- ❌")
        print("The client was available, but the test query failed.")
        print(f"   Response: {response}")

except ImportError as e:
    print(f"\n❌ FATAL: Failed to import a required library. Please check your dependencies.")
    print(f"   Error: {e}")
    sys.exit(1)
except Exception as e:
    print(f"\n❌ --- VERIFICATION FAILED --- ❌")
    print("An unexpected error occurred during client initialization or request.")
    print("\nPOSSIBLE CAUSES:")
    print("1. The FreeLLMAPI server is not running or accessible.")
    print("2. The FREE_LLM_API_KEY is invalid or has expired.")
    print("3. A network issue, firewall, or DNS problem on your local machine.")
    print("\nDETAILS:")
    print(f"   Error Type: {type(e).__name__}")
    print(f"   Error Message: {e}")
    sys.exit(1)
