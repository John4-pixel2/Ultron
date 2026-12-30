import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


def check_backend():
    print("🔍 Checking Dashboard Backend...")

    # 1. Check .env
    env_path = PROJECT_ROOT / ".env"
    if env_path.exists():
        print(f"✅ .env found at {env_path}")
        load_dotenv(env_path)
    else:
        print(f"❌ .env NOT found at {env_path}")

    # Check Keys
    groq_key = os.getenv("GROQ_API_KEY")
    if groq_key:
        print(f"✅ GROQ_API_KEY found: {groq_key[:4]}...")
    else:
        print("❌ GROQ_API_KEY missing")

    # 2. Check AgentFactory
    print("\n🏭 Initializing AgentFactory...")
    try:
        from src.ai.agent_factory import AgentFactory

        factory = AgentFactory()

        print(f"   Status: {factory.get_health_summary()}")
        print(f"   Available Clients: {len(factory.available_clients)}")

        for client in factory.available_clients:
            print(f"   - {client['name']}")

    except Exception as e:
        print(f"❌ AgentFactory Error: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    check_backend()
