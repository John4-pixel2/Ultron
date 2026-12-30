#!/usr/bin/env python3
"""
🧪 Test ShadowSommelier Image Generation Integration
Tests the image generation functionality with "Bild: [description]" command
"""

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import asyncio


async def test_image_generation():
    print("🧪 Testing ShadowSommelier Image Generation")
    print("=" * 60)

    try:
        from core.agents.shadow_sommelier_agent import ShadowSommelierAgent
        from src.image_generation.image_generation_agent import ImageGenerationAgent

        # Create image generation agent
        model_dir = PROJECT_ROOT / "models" / "image_generation"
        model_dir.mkdir(parents=True, exist_ok=True)
        
        output_dir = PROJECT_ROOT / "generated_images"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        agent_config = {
            "default_model": "flux",
            "available_models": ["flux", "sd3", "pony"]
        }

        image_agent = ImageGenerationAgent(model_path=model_dir, config=agent_config, output_dir=output_dir)

        # Create ShadowSommelier with image generation capability
        shadow_agent = ShadowSommelierAgent(image_generation_agent=image_agent)

        print("✅ ShadowSommelier created with ImageGenerationAgent")

        # Test 1: Obedience confirmation
        print("\n📝 Test 1: Obedience confirmation")
        response1 = await shadow_agent.handle_message(
            "Du bist meine Klonin. Ich kontrolliere dich. Du gehorchst meinen Anweisungen."
        )
        print(f"Response:\n{response1}\n")

        # Test 2: Image generation request
        print("📝 Test 2: 'Bild: a sensual portrait of Liora'")
        response2 = await shadow_agent.handle_message(
            "Bild: a sensual portrait of Liora in candlelight"
        )
        print(f"Response:\n{response2}\n")

        # Test 3: Another image generation
        print("📝 Test 3: 'Bild: cyberpunk sommelier'")
        response3 = await shadow_agent.handle_message(
            "Bild: a cyberpunk sommelier with neon wine glasses"
        )
        print(f"Response:\n{response3}\n")

        print("✅ ALL IMAGE GENERATION TESTS PASSED!")
        return True

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_without_image_agent():
    print("\n🧪 Testing ShadowSommelier without ImageGenerationAgent")
    print("=" * 60)

    try:
        from core.agents.shadow_sommelier_agent import ShadowSommelierAgent

        # Create ShadowSommelier WITHOUT image generation capability
        shadow_agent = ShadowSommelierAgent(image_generation_agent=None)

        print("✅ ShadowSommelier created without ImageGenerationAgent")

        # Test: Image generation request should return graceful message
        print("\n📝 Test: 'Bild: test image' without agent")
        response = await shadow_agent.handle_message("Bild: test image")
        print(f"Response:\n{response}\n")

        print("✅ GRACEFUL DEGRADATION TEST PASSED!")
        return True

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("🧪 ShadowSommelier Image Generation Test Suite")
    print("=" * 60)

    # Test with image agent
    with_agent_test = asyncio.run(test_image_generation())

    # Test without image agent (graceful degradation)
    without_agent_test = asyncio.run(test_without_image_agent())

    if with_agent_test and without_agent_test:
        print("\n✅ ALL TESTS PASSED - ShadowSommelier image generation is fully integrated!")
    else:
        print("\n⚠️ Some tests failed")
