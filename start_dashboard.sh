#!/bin/bash
# AI Dashboard Quick Start Script

echo "🚀 AI DASHBOARD QUICK START"
echo "================================="

# Check environment
echo "📋 Environment Check..."
if command -v streamlit &> /dev/null; then
    echo "✅ Streamlit gefunden"
    streamlit --version
else
    echo "❌ Streamlit nicht gefunden"
    echo "📝 Installiere Streamlit..."
    source .venv/bin/activate
    pip install streamlit
fi

echo ""
echo "🎯 WÄHLE DEIN DASHBOARD:"
echo "1. Master Somalier (Production KI-Swarm)"
echo "2. Banking Agents (Security-First Banking)"
echo "3. Harvester Dashboard (Daten-Sammlung)"
echo "4. AI Research Lab (🧪 Experiments)"
echo "5. Alle Dashboards (Multi-Port)"

read -p "Deine Wahl (1-5): " choice

case $choice in
    1)
        echo "🚀 Starte Master Somalier Dashboard..."
        source .venv/bin/activate
        streamlit run pages/master_somalier_dashboard.py --server.port 8501
        echo "🌐 Öffne: http://localhost:8501"
        ;;
    2)
        echo "🏦 Starte Banking Agents Dashboard..."
        source .venv/bin/activate
        streamlit run pages/ai_agents.py --server.port 8502
        echo "🌐 Öffne: http://localhost:8502"
        ;;
    3)
        echo "📊 Starte Harvester Dashboard..."
        source .venv/bin/activate
        streamlit run pages/harvester_dashboard.py --server.port 8503
        echo "🌐 Öffne: http://localhost:8503"
        ;;
    4)
        echo "🧪 Starte AI Research Lab Dashboard..."
        source .venv/bin/activate
        streamlit run research_lab/dashboard.py --server.port 8504
        echo "🌐 Öffne: http://localhost:8504"
        ;;
    5)
        echo "🚀 Starte alle Dashboards..."
        echo "Terminal 1: Master Dashboard"
        osascript -e 'tell app "Terminal" to do script "source .venv/bin/activate && streamlit run pages/master_somalier_dashboard.py --server.port 8501"'
        echo "Terminal 2: Banking Dashboard"
        osascript -e 'tell app "Terminal" to do script "source .venv/bin/activate && streamlit run pages/ai_agents.py --server.port 8502"'
        echo "Terminal 3: Harvester Dashboard"
        osascript -e 'tell app "Terminal" to do script "source .venv/bin/activate && streamlit run pages/harvester_dashboard.py --server.port 8503"'
        echo "Terminal 4: AI Research Lab"
        osascript -e 'tell app "Terminal" to do script "source .venv/bin/activate && streamlit run research_lab/dashboard.py --server.port 8504"'
        echo "🌐 Öffne:"
        echo "  http://localhost:8501 (Master)"
        echo "  http://localhost:8502 (Banking)"
        echo "  http://localhost:8503 (Harvester)"
        echo "  http://localhost:8504 (Research Lab)"
        ;;
    *)
        echo "❌ Ungültige Wahl"
        exit 1
        ;;
esac
