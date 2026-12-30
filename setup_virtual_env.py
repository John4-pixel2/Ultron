#!/usr/bin/env python3
"""
Virtual Environment Setup for CrewAI Parallel Harvester
Creates a dedicated environment with all AI dependencies.
"""

import os
import subprocess
import sys
from pathlib import Path


def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔧 {description}")
    print(f"   Running: {command}")

    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, cwd=PROJECT_ROOT
        )
        if result.returncode == 0:
            print(f"   ✅ Success!")
            if result.stdout.strip():
                print(f"   Output: {result.stdout.strip()}")
        else:
            print(f"   ❌ Error: {result.stderr}")
            return False
        return True
    except Exception as e:
        print(f"   ❌ Exception: {e}")
        return False


def main():
    print("🚀 VIRTUAL ENVIRONMENT SETUP: CrewAI Parallel Harvester")
    print("=" * 70)

    global PROJECT_ROOT
    PROJECT_ROOT = Path(__file__).parent

    # Create virtual environment
    venv_path = PROJECT_ROOT / "crewai_env"

    print(f"\n📁 Project Root: {PROJECT_ROOT}")
    print(f"📦 Virtual Environment: {venv_path}")

    # Create venv if it doesn't exist
    if not venv_path.exists():
        print(f"\n🏗️  Creating virtual environment...")
        success = run_command(
            f"{sys.executable} -m venv {venv_path}", "Creating virtual environment"
        )
        if not success:
            print(f"❌ Failed to create virtual environment")
            return False
    else:
        print(f"\n✅ Virtual environment already exists")

    # Determine activation script path
    if sys.platform == "darwin":  # macOS
        activate_script = venv_path / "bin" / "activate"
        python_executable = venv_path / "bin" / "python3"
        pip_executable = venv_path / "bin" / "pip3"
    else:
        activate_script = venv_path / "Scripts" / "activate"
        python_executable = venv_path / "Scripts" / "python.exe"
        pip_executable = venv_path / "Scripts" / "pip.exe"

    print(f"\n🐍 Python Executable: {python_executable}")
    print(f"📦 Pip Executable: {pip_executable}")

    # Upgrade pip in virtual environment
    print(f"\n⬆️  Upgrading pip...")
    success = run_command(f"{pip_executable} install --upgrade pip", "Upgrading pip")

    # Install dependencies in virtual environment
    dependencies = [
        "crewai",
        "crewai-tools",
        "groq",
        "aiohttp",
        "streamlit",
        "python-dotenv",
        "requests",
        "beautifulsoup4",
        "lxml",
    ]

    print(f"\n📦 Installing {len(dependencies)} dependencies in virtual environment...")

    for dep in dependencies:
        success = run_command(f"{pip_executable} install {dep}", f"Installing {dep}")
        if not success:
            print(f"⚠️  Failed to install {dep}")

    # Test installations
    print(f"\n🧪 Testing installations in virtual environment...")

    test_script = f"""
import sys
sys.path.insert(0, '{PROJECT_ROOT}')

tests = [
    ("crewai", "from crewai import Agent, Task, Crew"),
    ("groq", "from groq import Groq"),
    ("aiohttp", "import aiohttp"),
    ("streamlit", "import streamlit as st"),
    ("python-dotenv", "from dotenv import load_dotenv"),
    ("requests", "import requests"),
    ("beautifulsoup4", "from bs4 import BeautifulSoup"),
]

for module, import_statement in tests:
    try:
        exec(import_statement)
        print(f"✅ {{module}} imported successfully")
    except ImportError as e:
        print(f"❌ {{module}} import failed: {{e}}")
"""

    success = run_command(f'{python_executable} -c "{test_script}"', "Testing imports")

    # Create .env template
    env_file = PROJECT_ROOT / ".env"
    if not env_file.exists():
        print(f"\n📝 Creating .env template...")
        env_content = """# CrewAI Parallel Harvester - Environment Variables

# Groq API Key (required for AI analysis)
# Get your key from: https://console.groq.com/keys
GROQ_API_KEY=your_groq_api_key_here

# Optional: OpenAI API Key (alternative AI provider)
OPENAI_API_KEY=your_openai_api_key_here

# Optional: Anthropic API Key (alternative AI provider)
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Logging level
LOG_LEVEL=INFO

# Cache settings
CACHE_SIZE=1000
CACHE_TTL=3600

# Performance settings
MAX_CONCURRENT_BATCHES=3
BATCH_SIZE=5
"""
        with open(env_file, "w") as f:
            f.write(env_content)
        print(f"✅ Created .env template")
        print(f"📝 Edit {env_file} and add your API keys")

    # Create activation script
    activate_script_content = f"""#!/bin/bash
# CrewAI Parallel Harvester - Environment Activation

echo "🚀 Activating CrewAI Environment..."
source "{activate_script}"

echo "✅ Environment activated!"
echo "🐍 Python: $(which python3)"
echo "📦 Pip: $(which pip3)"
echo ""
echo "🧪 Test the system:"
echo "   python3 test_crewai_harvester_full.py"
echo ""
echo "🎯 Run with full AI:"
echo "   python3 src/ai/crewai_parallel_harvester_phase4.py"
"""

    activate_bash = PROJECT_ROOT / "activate_crewai.sh"
    with open(activate_bash, "w") as f:
        f.write(activate_script_content)

    # Make activation script executable
    os.chmod(activate_bash, 0o755)

    print(f"\n🎯 SETUP COMPLETE!")
    print(f"")
    print(f"🚀 TO USE THE FULL AI SYSTEM:")
    print(f"   1. Activate environment: source activate_crewai.sh")
    print(f"   2. Edit .env file with your API keys")
    print(f"   3. Test: python3 test_crewai_harvester_full.py")
    print(f"")
    print(f"📁 Files created:")
    print(f"   📦 Virtual Environment: {venv_path}")
    print(f"   🔧 Activation Script: activate_crewai.sh")
    print(f"   ⚙️  Environment Config: .env")
    print(f"")
    print(f"🔑 Get API Keys:")
    print(f"   Groq: https://console.groq.com/keys")
    print(f"   OpenAI: https://platform.openai.com/api-keys")
    print(f"")
    print(f"🎉 After setup, you'll see '✅ Full AI Mode' instead of simulations!")

    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
