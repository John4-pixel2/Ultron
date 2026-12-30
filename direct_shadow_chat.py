#!/usr/bin/env python3
"""
Direct Chat with ShadowSommelier - Bypassing AdapterAI to prevent loops
"""

import sys
import asyncio
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Remove problematic paths
src_path = str(PROJECT_ROOT / "src")
if src_path in sys.path:
    sys.path.remove(src_path)

from src.core.agents.shadow_sommelier_agent import ShadowSommelierAgent
from src.ai.agent_factory import AgentFactory

async def main():
    if len(sys.argv) < 2:
        print("Usage: python direct_shadow_chat.py <Message>")
        print("Example: python direct_shadow_chat.py \"ShadowSommelier, integriere build-your-own-x...\"")
        sys.exit(1)
    
    message = " ".join(sys.argv[1:])
    
    # Initialize AgentFactory
    agent_factory = AgentFactory()
    session_llm_client = agent_factory.get_primary_client()
    
    if not session_llm_client:
        print("🔴 CRITICAL: Could not get a primary LLM client.")
        sys.exit(1)
    
    # Initialize ShadowSommelierAgent
    shadow_agent = ShadowSommelierAgent(llm_client=session_llm_client)
    
    print(f"\n--- Direct Chat with ShadowSommelier ---")
    print(f"Message: {message}\n")
    
    try:
        response = await shadow_agent.handle_message(message)
        print(f"\n🤖 ShadowSommelier:")
        print(response)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
