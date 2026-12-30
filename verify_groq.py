# verify_groq.py
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

print("--- Groq API Connection Verification Script ---")

# 1. Load Environment
PROJECT_ROOT = Path(__file__).parent
env_path = PROJECT_ROOT / '.env'
if not env_path.exists():
    print(f"❌ FATAL: .env file not found at {env_path}")
    exit(1)

load_dotenv(dotenv_path=env_path)
print(f"✅ Loaded environment from: {env_path}")

# 2. Read and check API key
groq_api_key = os.environ.get("GROQ_API_KEY")

print("\n--- DIAGNOSING .env VALUES ---")
if not groq_api_key:
    print("❌ FATAL: GROQ_API_KEY is not set or empty in your .env file.")
    exit(1)
else:
    print(f"✅ GROQ_API_KEY is set.")
print("----------------------------")

# 3. Attempt to connect and get a response
try:
    print("\n⏳ Initializing Groq client...")
    client = Groq(api_key=groq_api_key)
    print("✅ Groq client initialized.")

    print("⏳ Sending a test message to Llama 3.1 8B on Groq...")
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": "Explain the importance of low latency in LLMs in one sentence.",
            }
        ],
        model="llama-3.1-8b-instant",
    )

    response_content = chat_completion.choices[0].message.content
    
    print("\n🎉 --- VERIFICATION SUCCESSFUL --- 🎉")
    print("A successful response was received from the Groq API.")
    print(f"\n   Model Response: {response_content}")

except Exception as e:
    print(f"\n❌ --- VERIFICATION FAILED --- ❌")
    print("An error occurred while trying to connect to the Groq API.")
    print("\nPOSSIBLE CAUSES:")
    print("1. Your GROQ_API_KEY is invalid or has expired.")
    print("2. A network issue, firewall, or VPN is blocking the connection to api.groq.com.")
    print("3. Groq's services are temporarily down.")
    print("\nDETAILS:")
    print(f"   Error Type: {type(e).__name__}")
    print(f"   Error Message: {e}")
    exit(1)
