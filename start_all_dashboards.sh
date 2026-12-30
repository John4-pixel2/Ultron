#!/bin/bash
# AI Production Dashboard Startup Script

echo "🚀 AI PRODUCTION DASHBOARD STARTUP"
echo "================================="

# Check if streamlit is available
if ! command -v streamlit &> /dev/null; then
    echo "❌ Streamlit not found. Installing..."
    pip install streamlit plotly pandas
fi

echo ""
echo "🎯 STARTING ALL DASHBOARDS"
echo "============================"

# Start Main Dashboard (Port 8501)
echo "🏠 Starting Main Dashboard on Port 8501..."
osascript -e 'tell application "Terminal" to do script "source .venv/bin/activate && streamlit run pages/ai_production_dashboard.py --server.port 8501"' &
sleep 2

# Start Orchestrator Chat (Port 8502)
echo "🎭 Starting Orchestrator Chat on Port 8502..."
osascript -e 'tell application "Terminal" to do script "source .venv/bin/activate && streamlit run pages/orchestrator_chat.py --server.port 8502"' &
sleep 2

# Start Hall of Agents (Port 8503)
echo "🏛️ Starting Hall of Agents on Port 8503..."
osascript -e 'tell application "Terminal" to do script "source .venv/bin/activate && streamlit run pages/ai_agents.py --server.port 8503"' &
sleep 2

# Start Analytics (Port 8504)
echo "📊 Starting Analytics on Port 8504..."
osascript -e 'tell application "Terminal" to do script "source .venv/bin/activate && streamlit run pages/ai_production_dashboard.py --server.port 8504"' &
sleep 2

echo ""
echo "🌐 ALL DASHBOARDS STARTED!"
echo "==========================="
echo ""
echo "📍 ACCESS URLS:"
echo "🏠 Main Dashboard:    http://localhost:8501"
echo "🎭 Orchestrator Chat:  http://localhost:8502"
echo "🏛️ Hall of Agents:     http://localhost:8503"
echo "📊 Analytics:          http://localhost:8504"
echo ""
echo "🎯 Navigation Hub:     http://localhost:8500"
echo ""
echo "📱 Network Access (from other devices):"
echo "🏠 Main Dashboard:    http://192.168.2.117:8501"
echo "🎭 Orchestrator Chat:  http://192.168.2.117:8502"
echo "🏛️ Hall of Agents:     http://192.168.2.117:8503"
echo "📊 Analytics:          http://192.168.2.117:8504"
echo ""
echo "⚠️  Press Ctrl+C in each terminal to stop individual dashboards"
echo "🔄 Run this script again to restart all systems"
