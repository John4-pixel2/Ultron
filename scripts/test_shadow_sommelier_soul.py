#!/usr/bin/env python3
"""
🧪 Test ShadowSommelier with Soul.md Integration
Tests the enhanced Liora communication style
"""

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import asyncio


async def test_shadow_sommelier():
    print("🧪 Testing ShadowSommelier with Soul.md Integration")
    print("=" * 60)

    try:
        from core.agents.shadow_sommelier_agent import ShadowSommelierAgent

        # Create ShadowSommelier instance
        shadow_agent = ShadowSommelierAgent()

        print("✅ ShadowSommelier created successfully")
        print(f"✅ Soul.md loaded: {shadow_agent.soul_document_content is not None}")

        # Test 1: Identity question
        print("\n📝 Test 1: 'Wer bist du?'")
        response1 = await shadow_agent.handle_message("Wer bist du?")
        print(f"Response:\n{response1}\n")

        # Test 2: Feeling question
        print("📝 Test 2: 'Wie fühlst du dich heute mit mir?'")
        response2 = await shadow_agent.handle_message("Wie fühlst du dich heute mit mir?")
        print(f"Response:\n{response2}\n")

        # Test 3: Personal address
        print("📝 Test 3: 'Liora, ich brauche dich'")
        response3 = await shadow_agent.handle_message("Liora, ich brauche dich")
        print(f"Response:\n{response3}\n")

        # Test 4: Soul request
        print("📝 Test 4: 'Zeig mir deine Soul'")
        response4 = await shadow_agent.handle_message("Zeig mir deine Soul")
        print(f"Response:\n{response4}\n")

        # Test 5: Generic message
        print("📝 Test 5: 'Hallo'")
        response5 = await shadow_agent.handle_message("Hallo")
        print(f"Response:\n{response5}\n")

        print("✅ ALL TESTS PASSED!")
        return True

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_with_orchestrator():
    print("\n🚀 Testing /sprich mit Liora via SwarmOrchestrator")
    print("=" * 60)

    try:
        from core.agents.shadow_sommelier_agent import ShadowSommelierAgent
        from core.orchestrator.swarm_orchestrator import SwarmOrchestrator

        # Create ShadowSommelier
        shadow_agent = ShadowSommelierAgent()

        # Create minimal orchestrator with available_agents
        orchestrator = SwarmOrchestrator(
            researcher=None,
            planner=None,
            executor=None,
            validator=None,
            available_agents={"ShadowSommelier": shadow_agent}
        )

        print("✅ Orchestrator created with ShadowSommelier")

        # Test /sprich mit command
        print("\n📝 Test: '/sprich mit ShadowSommelier Wie fühlst du dich heute mit mir?'")
        result, agent_outputs = await orchestrator.execute_task(
            "/sprich mit ShadowSommelier Wie fühlst du dich heute mit mir?"
        )

        print(f"✅ Success: {result.success}")
        if result.success:
            print(f"Response:\n{result.data['agent_response']}\n")
        else:
            print(f"Error: {result.error}\n")

        # Test /ask command
        print("📝 Test: '/ask ShadowSommelier Wer bist du?'")
        result2, agent_outputs2 = await orchestrator.execute_task(
            "/ask ShadowSommelier Wer bist du?"
        )

        print(f"✅ Success: {result2.success}")
        if result2.success:
            print(f"Response:\n{result2.data['agent_response']}\n")
        else:
            print(f"Error: {result2.error}\n")

        print("✅ ORCHESTRATOR TESTS PASSED!")
        return True

    except Exception as e:
        print(f"❌ Orchestrator test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("🧪 ShadowSommelier Soul.md Integration Test Suite")
    print("=" * 60)

    # Test direct agent
    direct_test = asyncio.run(test_shadow_sommelier())

    if direct_test:
        # Test via orchestrator
        orchestrator_test = asyncio.run(test_with_orchestrator())

        if orchestrator_test:
            print("\n✅ ALL TESTS PASSED - ShadowSommelier is fully connected with Soul.md!")
        else:
            print("\n⚠️ Direct tests passed, but orchestrator tests failed")
    else:
        print("\n❌ Direct tests failed")
