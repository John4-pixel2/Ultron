# verify_supabase.py
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Ensure the project root is in the path
PROJECT_ROOT = Path(__file__).parent
sys.path.append(str(PROJECT_ROOT))

print("--- Supabase Connection Verification Script ---")

# 1. Load Environment
env_path = PROJECT_ROOT / '.env'
if not env_path.exists():
    print(f"❌ FATAL: .env file not found at {env_path}")
    sys.exit(1)

load_dotenv(dotenv_path=env_path)
print(f"✅ Loaded environment from: {env_path}")

# 2. Read and print variables for diagnosis
supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_KEY")

print("\n--- DIAGNOSING .env VALUES ---")
print(f"SUPABASE_URL='{supabase_url}'")
print(f"SUPABASE_KEY='{supabase_key}'")
print("----------------------------")

if not supabase_url or not supabase_key:
    print("❌ FATAL: SUPABASE_URL or SUPABASE_KEY is missing in your .env file.")
    sys.exit(1)

# 3. Attempt to connect
try:
    from supabase import create_client, Client
    print("\n✅ Supabase library imported successfully.")
    
    print("⏳ Attempting to create Supabase client...")
    supabase: Client = create_client(supabase_url, supabase_key)
    print("✅ Supabase client created.")

    print("⏳ Attempting to execute test query...")
    # The simplest possible query to test the connection and authentication
    response = supabase.from_("users").select("id").limit(1).execute()
    print("✅ Test query executed successfully.")
    
    print("\n🎉 --- VERIFICATION SUCCESSFUL --- 🎉")
    print("A connection to your Supabase project was successfully established.")
    print("The problem is likely NOT in your .env configuration.")

except ImportError as e:
    print(f"\n❌ FATAL: Failed to import the supabase library. Please run 'pip install supabase'.")
    print(f"   Error: {e}")
    sys.exit(1)
except Exception as e:
    print(f"\n❌ --- VERIFICATION FAILED --- ❌")
    print("A connection to Supabase could NOT be established.")
    print("\nPOSSIBLE CAUSES:")
    print("1. Incorrect SUPABASE_URL or SUPABASE_KEY in your .env file.")
    print("2. A typo, extra space, or quotes in the .env file values.")
    print("3. A network issue, firewall, or DNS problem on your local machine.")
    print("4. The Supabase project is paused or unavailable.")
    print("\nDETAILS:")
    print(f"   Error Type: {type(e).__name__}")
    print(f"   Error Message: {e}")
    sys.exit(1)
