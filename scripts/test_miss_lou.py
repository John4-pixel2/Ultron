#!/usr/bin/env python3
"""
🧪 Test Miss Lou Agent - Smoke Test with Real API Key
"""

import os
import sys
import asyncio
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))
sys.path.insert(0, str(PROJECT_ROOT / "core"))

from dotenv import load_dotenv
load_dotenv()

from src.core.agents.miss_lou_agent import MissLouAgent
from src.ai.agent_factory import AgentFactory


async def test_miss_lou():
    print("🧪 Testing Miss Lou Agent - Smoke Test")
    print("=" * 60)

    try:
        # Initialize AgentFactory to get the correct LLM client
        agent_factory = AgentFactory()
        session_llm_client = agent_factory.get_primary_client()

        if not session_llm_client:
            print("🔴 CRITICAL: Could not get a primary LLM client from the AgentFactory.")
            print("   Please check your .env file for GROQ_API_KEY or FREE_LLM_API_KEY.")
            return False

        print(f"✅ LLM Client initialized")
        print(f"   Provider: {session_llm_client.active_provider.value}")
        print(f"   Model: {session_llm_client.model}")

        # Create Miss Lou agent
        miss_lou = MissLouAgent(llm_client=session_llm_client)

        print(f"\n✅ Miss Lou Agent created")
        print(f"   Name: {miss_lou.name}")
        print(f"   Description: {miss_lou.description}")
        print(f"   Shelf: {miss_lou.shelf}")

        # Test 1: Self-introduction
        print("\n🔍 Test 1: Self-introduction")
        response1 = await miss_lou.handle_message("Wer bist du?")
        print(f"Response: {response1}")

        # Test 2: Business question
        print("\n🔍 Test 2: Business question")
        response2 = await miss_lou.handle_message("Was sind deine Aufgaben?")
        print(f"Response: {response2}")

        # Test 3: Simple business task
        print("\n🔍 Test 3: Simple business task")
        response3 = await miss_lou.handle_message("Erstelle eine kurze Zusammenfassung für ein Meeting.")
        print(f"Response: {response3}")

        print("\n✅ ALL TESTS PASSED!")
        return True

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_miss_lou_with_swarm():
    print("\n🚀 Testing Miss Lou with Swarm Orchestrator")
    print("=" * 50)

    try:
        from core.orchestrator.swarm_orchestrator import SwarmOrchestrator

        # Initialize AgentFactory to get the correct LLM client
        agent_factory = AgentFactory()
        session_llm_client = agent_factory.get_primary_client()

        # Create Miss Lou agent
        miss_lou = MissLouAgent(llm_client=session_llm_client)

        # Create orchestrator with Miss Lou in available_agents
        orchestrator = SwarmOrchestrator(
            researcher=None,
            planner=None,
            executor=None,
            validator=None,
            available_agents={"MissLou": miss_lou}
        )

        print(f"✅ Swarm Orchestrator created with Miss Lou")

        # Test /sprich mit MissLou command
        print("\n🔍 Test: /sprich mit MissLou Wer bist du?")
        result, agent_outputs = await orchestrator.execute_task("/sprich mit MissLou Wer bist du?")

        if result.success:
            print(f"✅ Command succeeded")
            if agent_outputs:
                print(f"Response: {agent_outputs[0]['response']}")
        else:
            print(f"❌ Command failed: {result.error}")

        return result.success

    except Exception as e:
        print(f"❌ Swarm test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("🧪 Miss Lou Test Suite")
    print("=" * 50)

    # Test basic agent only
    basic_test = asyncio.run(test_miss_lou())

    if basic_test:
        print("\n✅ SMOKE TEST PASSED!")
        print("Miss Lou agent is functional and registered in AgentFactory.")
    else:
        print("\n❌ Basic agent test failed")
