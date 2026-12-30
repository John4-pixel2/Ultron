#!/usr/bin/env python3
"""
System Healer - Automatische Fehlerbehebung
Behebt alle kritischen Systemprobleme automatisch
"""

import os
import subprocess
import sys
from pathlib import Path


def run_command(command, description, cwd=None):
    """Führt Kommando aus und zeigt Ergebnis"""
    print(f"🔧 {description}")
    print(f"   Befehl: {command}")

    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            cwd=cwd or Path(__file__).parent
        )

        if result.returncode == 0:
            print(f"   ✅ Erfolg!")
            if result.stdout.strip():
                print(f"   Output: {result.stdout.strip()}")
            return True
        else:
            print(f"   ❌ Fehler: {result.stderr}")
            return False
    except Exception as e:
        print(f"   ❌ Exception: {e}")
        return False

def main():
    print("🚀 SYSTEM HEALER - Automatische Fehlerbehebung")
    print("=" * 60)

    project_root = Path(__file__).parent
    venv_python = project_root / "crewai_env" / "bin" / "python3"

    print(f"📁 Projekt-Root: {project_root}")
    print(f"🐍 Virtual Environment: {venv_python}")

    # Prüfe ob Virtual Environment existiert
    if not venv_python.exists():
        print(f"\n❌ Virtual Environment nicht gefunden!")
        print(f"🔧 Erstelle Virtual Environment...")

        # Erstelle Virtual Environment
        success = run_command(
            f"{sys.executable} -m venv {project_root}/crewai_env",
            "Erstelle Virtual Environment"
        )

        if not success:
            print(f"❌ Konnte Virtual Environment nicht erstellen")
            return False

    print(f"\n✅ Virtual Environment gefunden")

    # Upgrade pip in Virtual Environment
    print(f"\n⬆️  Upgrade pip...")
    run_command(
        f"{venv_python} -m pip install --upgrade pip",
        "Upgrade pip"
    )

    # Installiere alle fehlenden Dependencies
    dependencies = [
        ("crewai", "CrewAI Framework für Multi-Agent Systeme"),
        ("crewai-tools", "CrewAI Tools und Utilities"),
        ("groq", "Groq API Client für AI Analyse"),
        ("aiohttp", "Async HTTP Client für parallele Requests"),
        ("streamlit", "Dashboard für System Monitoring"),
        ("python-dotenv", "Environment Variable Management"),
        ("requests", "HTTP Client für Fallback"),
        ("beautifulsoup4", "HTML Parsing für Content Extraction"),
        ("lxml", "XML Parser für strukturierte Daten"),
        ("pydantic", "Data Validation und Contract Enforcement"),
        ("pytest", "Testing Framework"),
        ("pytest-asyncio", "Async Testing Support"),
        ("hypothesis", "Property-Based Testing"),
        ("black", "Code Formatter"),
        ("isort", "Import Sorter"),
        ("mypy", "Static Type Checker"),
        ("pre-commit", "Git Hooks für Code Quality")
    ]

    print(f"\n📦 Installiere {len(dependencies)} Dependencies...")

    failed_installs = []
    for package, description in dependencies:
        success = run_command(
            f"{venv_python} -m pip install {package}",
            f"Installiere {package} - {description}"
        )
        if not success:
            failed_installs.append(package)

    # Prüfe Installationen
    print(f"\n🧪 Teste Installationen...")

    test_script = f"""
import sys
sys.path.insert(0, '{project_root}')

tests = [
    ("crewai", "from crewai import Agent, Task, Crew"),
    ("groq", "from groq import Groq"),
    ("aiohttp", "import aiohttp"),
    ("streamlit", "import streamlit as st"),
    ("dotenv", "from dotenv import load_dotenv"),
    ("requests", "import requests"),
    ("bs4", "from bs4 import BeautifulSoup"),
    ("lxml", "import lxml"),
    ("pydantic", "from pydantic import BaseModel"),
    ("pytest", "import pytest"),
    ("hypothesis", "from hypothesis import given, strategies as st"),
    ("black", "import black"),
    ("isort", "import isort"),
    ("mypy", "import mypy"),
    ("pre_commit", "import pre_commit")
]

success_count = 0
for module, import_statement in tests:
    try:
        exec(import_statement)
        print(f"✅ {{module}} imported successfully")
        success_count += 1
    except ImportError as e:
        print(f"❌ {{module}} import failed: {{e}}")

print(f"\\n📊 Ergebnis: {{success_count}}/{{len(tests)}} Module erfolgreich")
"""

    success = run_command(
        f"{venv_python} -c \"{test_script}\"",
        "Teste alle Importe"
    )

    # Erstelle Activation Script
    activate_script = project_root / "activate_system.sh"
    activate_content = f"""#!/bin/bash
# CrewAI Harvester - System Activation Script

echo "🚀 Aktiviere CrewAI Harvester System..."
echo "📁 Projekt: {project_root}"
echo "🐍 Python: {venv_python}"

# Virtual Environment aktivieren
source "{project_root}/crewai_env/bin/activate"

echo "✅ Virtual Environment aktiviert!"
echo "🐍 Python: $(which python3)"
echo "📦 Pip: $(which pip3)"

# Prüfe System-Status
echo ""
echo "🧪 Prüfe System-Status..."
python3 -c "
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
"

echo ""
echo "🎯 System bereit für CrewAI Harvester!"
echo "🚀 Starte Demo: python3 test_git1file_harvest.py"
echo "📊 Dashboard: streamlit run dashboard.py"
"""

    with open(activate_script, 'w') as f:
        f.write(activate_content)

    # Mache Script ausführbar
    os.chmod(activate_script, 0o755)

    # Erstelle verbesserten Test
    improved_test = project_root / "test_system_health.py"
    test_content = f"""#!/usr/bin/env python3
# Verbesserter System Health Test
# Testet das geheilte System mit allen Dependencies

import asyncio
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

async def test_healed_system():
    """Teste das geheilte System"""
    print("🎯 TESTING HEALED SYSTEM")
    print("=" * 50)

    try:
        # Importe testen
        from crewai import Agent, Task, Crew
        from groq import Groq
        import aiohttp
        import streamlit as st
        from dotenv import load_dotenv
        from src.ai.crewai_parallel_harvester_phase4 import ProductionHarvester, ProductionConfig

        print("✅ Alle kritischen Importe erfolgreich!")

        # Konfiguration testen
        config = ProductionConfig(
            max_concurrent_batches=3,
            cache_size=100,
            enable_monitoring=True
        )
        print("✅ ProductionConfig erstellt!")

        # Harvester initialisieren
        harvester = ProductionHarvester(PROJECT_ROOT, config)
        print("✅ Production Harvester initialisiert!")

        # Test mit git1file.com
        test_sources = [
            "https://git1file.com/langchain-ai/langchain",
            "https://git1file.com/openai/openai-python"
        ]

        print(f"\\n🚀 Teste mit {{len(test_sources)}} git1file.com Repos...")

        results = await harvester.harvest_production(
            test_sources,
            options={{
                "batch_size": 2,
                "enable_caching": True,
                "save_to_knowledge_base": True
            }}
        )

        print(f"\\n🎉 ERGEBNISSE:")
        print(f"   Session ID: {{results['session_id'][:8]}}")
        print(f"   Execution Time: {{results['execution_time']:.2f}}s")
        print(f"   Sources Harvested: {{results['sources_harvested']}}")
        print(f"   Health Status: {{results['health_status']['status']}}")

        # Performance
        perf = results['production_reports']['performance']
        print(f"\\n📊 PERFORMANCE:")
        print(f"   Throughput: {{perf['throughput']:.2f}} sources/sec")
        print(f"   Cache Efficiency: {{perf['cache_efficiency']:.2%}}")
        print(f"   Load Balance: {{perf['load_balance_efficiency']:.2%}}")

        # Knowledge
        knowledge = results['production_reports']['knowledge']
        print(f"\\n🧠 KNOWLEDGE:")
        print(f"   Sources Analyzed: {{knowledge['sources_analyzed']}}")
        print(f"   Technologies Found: {{len(knowledge['technologies_discovered'])}}")
        print(f"   Confidence Score: {{knowledge['confidence_score']:.2f}}")

        # System Status
        if results['health_status']['status'] == 'HEALTHY':
            print(f"\\n✅ SYSTEM STATUS: GESUND")
            print(f"🎉 CrewAI Parallel Harvester ist PRODUKTIONSBEREIT!")
            return True
        else:
            print(f"\\n⚠️  SYSTEM STATUS: DEGRADED")
            return False

    except Exception as e:
        print(f"❌ Test fehlgeschlagen: {{e}}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_healed_system())
    if success:
        print(f"\\n🎉 ALLES OK - System ist geheilt!")
    else:
        print(f"\\n⚠️  Weitere Probleme vorhanden")
"""

    with open(improved_test, 'w') as f:
        f.write(test_content)

    # Zusammenfassung
    print(f"\n🎉 HEILUNG ABGESCHLOSSEN!")
    print(f"")
    print(f"📊 ERGEBNISSE:")
    print(f"   Dependencies installiert: {len(dependencies) - len(failed_installs)}/{len(dependencies)}")
    print(f"   Fehlgeschlagen: {len(failed_installs)}")

    if failed_installs:
        print(f"   ⚠️  Fehlgeschlagene Installationen: {failed_installs}")

    print(f"")
    print(f"🔧 NÄCHSTE SCHRITTE:")
    print(f"   1. System aktivieren: source activate_system.sh")
    print(f"   2. Health prüfen: python3 test_system_health.py")
    print(f"   3. Demo starten: python3 test_git1file_harvest.py")
    print(f"   4. Dashboard: streamlit run dashboard.py")

    print(f"")
    print(f"📁 Erstellte Dateien:")
    print(f"   🔧 Activation Script: activate_system.sh")
    print(f"   🧪 Health Test: test_system_health.py")
    print(f"   🐍 Virtual Environment: crewai_env/")

    return len(failed_installs) == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
