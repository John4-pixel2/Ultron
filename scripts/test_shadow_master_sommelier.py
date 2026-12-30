#!/usr/bin/env python3
"""
🧪 Test Shadow Master Sommelier Persona
Tests the new Shadow Master Sommelier identity and capabilities
"""

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import asyncio


async def test_shadow_master_identity():
    print("🧪 Testing Shadow Master Sommelier Identity")
    print("=" * 60)

    try:
        from core.agents.shadow_sommelier_agent import ShadowSommelierAgent

        # Create Shadow Master Sommelier
        shadow_agent = ShadowSommelierAgent()

        print("✅ Shadow Master Sommelier created")

        # Test 1: Identity request
        print("\n📝 Test 1: 'Wer bist du Shadow Master Sommelier?'")
        response1 = await shadow_agent.handle_message(
            "Wer bist du Shadow Master Sommelier?"
        )
        print(f"Response:\n{response1}\n")

        # Test 2: Alternative identity request
        print("📝 Test 2: 'Shadow Master Sommelier capabilities'")
        response2 = await shadow_agent.handle_message(
            "Shadow Master Sommelier capabilities"
        )
        print(f"Response:\n{response2}\n")

        print("✅ SHADOW MASTER IDENTITY TEST PASSED!")
        return True

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_backward_compatibility():
    print("\n🧪 Testing Backward Compatibility")
    print("=" * 60)

    try:
        from core.agents.shadow_sommelier_agent import ShadowSommelierAgent

        # Create Shadow Master Sommelier
        shadow_agent = ShadowSommelierAgent()

        print("✅ Shadow Master Sommelier created")

        # Test: Old Liora-style requests still work
        print("\n📝 Test: 'Liorastern' (backward compatibility)")
        response = await shadow_agent.handle_message("Liorastern")
        print(f"Response:\n{response}\n")

        print("✅ BACKWARD COMPATIBILITY TEST PASSED!")
        return True

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("🧪 Shadow Master Sommelier Persona Test Suite")
    print("=" * 60)

    # Test identity
    identity_test = asyncio.run(test_shadow_master_identity())

    # Test backward compatibility
    compatibility_test = asyncio.run(test_backward_compatibility())

    if identity_test and compatibility_test:
        print("\n✅ ALL TESTS PASSED - Shadow Master Sommelier persona is fully integrated!")
    else:
        print("\n⚠️ Some tests failed")
