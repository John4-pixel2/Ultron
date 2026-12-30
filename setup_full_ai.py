#!/usr/bin/env python3
"""
Setup Script for CrewAI Parallel Harvester - Full AI Capabilities
This will install all required dependencies for full functionality.
"""

import subprocess
import sys
from pathlib import Path


def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔧 {description}")
    print(f"   Running: {command}")

    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"   ✅ Success!")
            if result.stdout:
                print(f"   Output: {result.stdout.strip()}")
        else:
            print(f"   ❌ Error: {result.stderr}")
            return False
        return True
    except Exception as e:
        print(f"   ❌ Exception: {e}")
        return False


def main():
    print("🚀 SETUP: CrewAI Parallel Harvester - Full AI Capabilities")
    print("=" * 70)

    # Check Python version
    print(f"\n🐍 Python Version: {sys.version}")

    # Install core dependencies
    dependencies = [
        ("crewai", "CrewAI framework for agent orchestration"),
        ("crewai-tools", "CrewAI tools and utilities"),
        ("groq", "Groq API client for AI analysis"),
        ("aiohttp", "Async HTTP client for parallel requests"),
        ("streamlit", "Dashboard monitoring (optional)"),
        ("python-dotenv", "Environment variable management"),
    ]

    print(f"\n📦 Installing {len(dependencies)} dependencies...")

    failed_installations = []

    for package, description in dependencies:
        success = run_command(
            f"{sys.executable} -m pip install {package}",
            f"Installing {package} - {description}",
        )
        if not success:
            failed_installations.append(package)

    # Check for existing API keys
    print(f"\n🔑 API Key Configuration:")

    # Check for Groq API key
    try:
        import os

        from dotenv import load_dotenv

        # Load .env file if it exists
        load_dotenv()

        groq_key = os.getenv("GROQ_API_KEY")
        if groq_key:
            print(f"   ✅ Groq API Key found: {groq_key[:10]}...")
        else:
            print(f"   ⚠️  Groq API Key not found")
            print(f"   📝 To get one: https://console.groq.com/keys")
            print(f"   📝 Add to .env file: GROQ_API_KEY=your_key_here")
    except ImportError:
        print(f"   ⚠️  python-dotenv not installed - checking environment directly")
        import os

        if "GROQ_API_KEY" in os.environ:
            print(f"   ✅ Groq API Key found in environment")
        else:
            print(f"   ⚠️  Groq API Key not found in environment")

    # Test installations
    print(f"\n🧪 Testing Installations:")

    tests = [
        ("crewai", "from crewai import Agent, Task, Crew"),
        ("groq", "from groq import Groq"),
        ("aiohttp", "import aiohttp"),
        ("streamlit", "import streamlit as st"),
    ]

    for module, import_statement in tests:
        try:
            exec(import_statement)
            print(f"   ✅ {module} imported successfully")
        except ImportError as e:
            print(f"   ❌ {module} import failed: {e}")

    # Summary
    print(f"\n📊 SETUP SUMMARY:")
    print(
        f"   Dependencies installed: {len(dependencies) - len(failed_installations)}/{len(dependencies)}"
    )

    if failed_installations:
        print(f"   ⚠️  Failed installations: {failed_installations}")
        print(
            f"   💡 Try installing manually: pip install {' '.join(failed_installations)}"
        )
    else:
        print(f"   ✅ All dependencies installed successfully!")

    # Next steps
    print(f"\n🚀 NEXT STEPS:")
    print(f"   1. Set up Groq API key if not done")
    print(f"   2. Run: python3 test_crewai_harvester_full.py")
    print(f"   3. Check for '✅ Full AI Mode' in output")

    if failed_installations:
        print(
            f"\n⚠️  Note: System will still work in simulation mode without these dependencies"
        )
        print(
            f"   Parallel harvesting, caching, and load balancing will function normally"
        )

    return len(failed_installations) == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
