#!/bin/bash
# CrewAI Parallel Harvester - Environment Activation

echo "🚀 Activating CrewAI Environment..."
source "/Users/johannesschreiber/PycharmProjects/PythonProject10/crewai_env/bin/activate"

echo "✅ Environment activated!"
echo "🐍 Python: $(which python3)"
echo "📦 Pip: $(which pip3)"
echo ""
echo "🧪 Test the system:"
echo "   python3 test_crewai_harvester_full.py"
echo ""
echo "🎯 Run with full AI:"
echo "   python3 src/ai/crewai_parallel_harvester_phase4.py"
