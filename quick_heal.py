#!/usr/bin/env python3
"""
Quick System Healer - Einfache Fehlerbehebung
Behebt die kritischen Systemprobleme sofort
"""

import os
import subprocess
import sys
from pathlib import Path


def main():
    print("🚀 QUICK SYSTEM HEALER")
    print("=" * 40)

    project_root = Path(__file__).parent
    venv_python = project_root / "crewai_env" / "bin" / "python3"

    # 1. Prüfe Virtual Environment
    if not venv_python.exists():
        print("🔧 Erstelle Virtual Environment...")
        subprocess.run([sys.executable, "-m", "venv", "crewai_env"], cwd=project_root)

    # 2. Installiere Dependencies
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
        "pydantic",
    ]

    print("📦 Installiere Dependencies...")
    for dep in dependencies:
        subprocess.run(
            [str(venv_python), "-m", "pip", "install", dep], cwd=project_root
        )

    # 3. Erstelle Activation Script
    activate_script = project_root / "activate.sh"
    with open(activate_script, "w") as f:
        f.write(
            f"""#!/bin/bash
source "{project_root}/crewai_env/bin/activate"
echo "✅ CrewAI Harvester aktiviert!"
echo "🚀 Starte Demo: python3 test_git1file_harvest.py"
"""
        )

    os.chmod(activate_script, 0o755)

    # 4. Teste Installation
    test_cmd = f"""
import sys
sys.path.insert(0, '{project_root}')

try:
    from crewai import Agent, Task, Crew
    print('✅ CrewAI: OK')
except ImportError:
    print('❌ CrewAI: FAILED')

try:
    from groq import Groq
    print('✅ Groq: OK')
except ImportError:
    print('❌ Groq: FAILED')

try:
    import aiohttp
    print('✅ aiohttp: OK')
except ImportError:
    print('❌ aiohttp: FAILED')

try:
    import streamlit as st
    print('✅ Streamlit: OK')
except ImportError:
    print('❌ Streamlit: FAILED')
"""

    result = subprocess.run(
        [str(venv_python), "-c", test_cmd],
        cwd=project_root,
        capture_output=True,
        text=True,
    )
    print("🧪 Testergebnisse:")
    print(result.stdout)

    if result.returncode == 0:
        print("\n🎉 SYSTEM GESUND!")
        print("🔧 Aktivieren mit: source activate.sh")
        print("🚀 Demo starten: python3 test_git1file_harvest.py")
    else:
        print("\n⚠️  Weitere Probleme vorhanden")
        print("❌ Error:", result.stderr)


if __name__ == "__main__":
    main()
