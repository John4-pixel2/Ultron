#!/bin/bash
# AI Swarm Orchestrator - Mission-Critical AI-Betriebssystem

echo "🚀 Starte AI Swarm Orchestrator..."
echo "📍 Dashboard: http://localhost:8501"
echo "🍷 Sommelier Manager Agent aktiv"
echo "🔍 Live Agent-Monitoring aktiv"
echo "📚 Weinregal Knowledge Base aktiv"
echo "📊 Emergenz-Metriken aktiv"

# Starte das Haupt-Dashboard
streamlit run dashboard/main.py --server.port 8501
