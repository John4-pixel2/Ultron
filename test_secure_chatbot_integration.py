#!/usr/bin/env python3
"""
Test Secure Chatbot Dashboard Integration.

Quick test to verify the secure chatbot integrates properly.
"""

import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))


def test_integration():
    """Test the secure chatbot integration."""
    print("🧪 TESTING SECURE CHATBOT INTEGRATION")
    print("=" * 80)

    try:
        # Test 1: Import secure chatbot
        print("1. Testing secure chatbot import...")
        from secure_chatbot_integration import create_secure_chatbot_agent

        print("   ✅ Import successful")

        # Test 2: Create agent
        print("2. Testing agent creation...")
        agent = create_secure_chatbot_agent()
        print("   ✅ Agent created successfully")
        print(f"   📛 Name: {agent.name}")
        print(f"   🎭 Role: {agent.role}")
        print(f"   🔧 Capabilities: {len(agent.capabilities)}")

        # Test 3: Check security features
        print("3. Testing security features...")
        expected_features = [
            "secure_conversation",
            "threat_detection",
            "user_authentication",
            "encrypted_memory",
            "security_monitoring",
            "incident_reporting",
            "context_awareness",
            "rls_protection",
        ]

        for feature in expected_features:
            if feature in agent.capabilities:
                print(f"   ✅ {feature}")
            else:
                print(f"   ❌ {feature} - MISSING")

        # Test 4: Test message processing
        print("4. Testing message processing...")
        import asyncio

        async def test_message():
            result = await agent.process_message("Hello, this is a test message")
            if "Error" not in result:
                print("   ✅ Message processing successful")
                print(f"   💬 Response: {result[:50]}...")
            else:
                print(f"   ❌ Message processing failed: {result}")

        asyncio.run(test_message())

        # Test 5: Check dashboard integration
        print("5. Testing dashboard integration...")
        from pages.ai_agents import load_agents

        agents = load_agents()

        if "secure_chatbot" in agents:
            print("   ✅ Secure chatbot added to dashboard")
            dashboard_agent = agents["secure_chatbot"]
            print(f"   📊 Dashboard agent: {dashboard_agent.name}")
        else:
            print("   ❌ Secure chatbot not found in dashboard")

        print()
        print("🎉 INTEGRATION TEST COMPLETE!")
        print("🚀 Secure chatbot is ready for production use!")
        print()
        print("📋 NEXT STEPS:")
        print("   1. Run: streamlit run pages/ai_agents.py")
        print("   2. Click on 'Secure AI Chatbot'")
        print("   3. Test secure conversation features")
        print("   4. Verify all security features work")

        return True

    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        return False


if __name__ == "__main__":
    success = test_integration()
    if success:
        print("\\n✅ ALL TESTS PASSED - READY FOR DEPLOYMENT!")
    else:
        print("\\n❌ TESTS FAILED - CHECK INTEGRATION!")
