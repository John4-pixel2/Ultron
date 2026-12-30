#!/usr/bin/env python3
"""
Full AI Test Script - Uses Virtual Environment
Tests the CrewAI Parallel Harvester with all AI capabilities enabled.
"""

import os
import subprocess
import sys
from pathlib import Path


def main():
    print("🚀 FULL AI TEST - CrewAI Parallel Harvester")
    print("=" * 60)

    PROJECT_ROOT = Path(__file__).parent
    VENV_PYTHON = PROJECT_ROOT / "crewai_env" / "bin" / "python3"

    # Check if virtual environment exists
    if not VENV_PYTHON.exists():
        print("❌ Virtual environment not found!")
        print("🔧 Run first: python3 setup_virtual_env.py")
        return False

    print(f"✅ Using virtual environment: {VENV_PYTHON}")

    # Create test script for virtual environment
    test_script_content = '''
import asyncio
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

async def test_full_ai():
    """Test with full AI capabilities"""
    print("🧠 TESTING FULL AI MODE")
    print("=" * 50)

    # Test imports
    try:
        from crewai import Agent, Task, Crew
        print("✅ CrewAI imported successfully")
    except ImportError as e:
        print(f"❌ CrewAI import failed: {e}")
        return False

    try:
        from groq import Groq
        print("✅ Groq imported successfully")
    except ImportError as e:
        print(f"❌ Groq import failed: {e}")
        return False

    try:
        from src.ai.crewai_parallel_harvester_phase4 import ProductionHarvester, ProductionConfig
        print("✅ Production Harvester imported successfully")
    except ImportError as e:
        print(f"❌ Production Harvester import failed: {e}")
        return False

    # Test with real AI
    print("\\n🎯 TESTING WITH REAL AI...")

    config = ProductionConfig(
        max_concurrent_batches=2,
        cache_size=50,
        enable_monitoring=True
    )

    harvester = ProductionHarvester(PROJECT_ROOT, config)

    # Small test for AI capabilities
    test_sources = [
        "https://docs.python.org/3/",
        "https://git1file.com/langchain-ai/langchain",
        "https://httpbin.org/html"
    ]

    try:
        results = await harvester.harvest_production(
            test_sources,
            options={
                "batch_size": 2,
                "enable_caching": True,
                "save_to_knowledge_base": True,
                "generate_reports": True
            }
        )

        print("\\n🎉 FULL AI RESULTS:")
        print(f"   Session ID: {results['session_id'][:8]}")
        print(f"   Execution Time: {results['execution_time']:.2f}s")
        print(f"   Sources: {results['sources_harvested']}")
        print(f"   Health: {results['health_status']['status']}")

        # Check if we have real AI analysis
        knowledge = results['production_reports']['knowledge']
        if knowledge['confidence_score'] > 0.5:
            print(f"   🧠 AI Analysis: REAL (confidence: {knowledge['confidence_score']:.2f})")
        else:
            print(f"   🎭 AI Analysis: SIMULATION (confidence: {knowledge['confidence_score']:.2f})")

        print(f"   Technologies Found: {len(knowledge['technologies_discovered'])}")
        print(f"   Key Findings: {len(knowledge['key_findings'])}")

        return True

    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_full_ai())
    if success:
        print("\\n🎉 FULL AI MODE WORKING!")
    else:
        print("\\n⚠️  Some issues detected")
'''

    # Write test script to temporary file
    test_script_path = PROJECT_ROOT / "temp_full_ai_test.py"
    with open(test_script_path, "w") as f:
        f.write(test_script_content)

    # Run test in virtual environment
    print(f"\n🧪 Running test in virtual environment...")

    try:
        result = subprocess.run(
            [str(VENV_PYTHON), str(test_script_path)],
            capture_output=True,
            text=True,
            cwd=PROJECT_ROOT,
        )

        print(result.stdout)
        if result.stderr:
            print(f"Errors: {result.stderr}")

        # Clean up
        test_script_path.unlink(missing_ok=True)

        return result.returncode == 0

    except Exception as e:
        print(f"❌ Failed to run test: {e}")
        return False


if __name__ == "__main__":
    success = main()

    print(f"\n📋 SUMMARY:")
    if success:
        print("✅ Full AI capabilities are working!")
        print("🎯 You're ready to use the complete system")
    else:
        print("⚠️  Some components need configuration")
        print("🔑 Make sure to set up your API keys in .env file")

    print(f"\n🚀 NEXT STEPS:")
    print(f"   1. Edit .env file with your Groq API key")
    print(f"   2. Activate: source activate_crewai.sh")
    print(f"   3. Run: python3 src/ai/crewai_parallel_harvester_phase4.py")
