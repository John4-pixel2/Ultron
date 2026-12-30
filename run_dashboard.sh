#!/bin/bash
# Script to run the dashboard from the correct directory
echo "🚀 Starting AQUAL Dashboard..."
echo "📍 Changing to project directory..."
cd /Users/johannesschreiber/PycharmProjects/PythonProject10

echo "🔧 Activating virtual environment..."
source .venv/bin/activate

echo "🌐 Starting Streamlit dashboard..."
echo "📱 Dashboard will be available at: http://localhost:8501"
echo "🛑 Press Ctrl+C to stop the dashboard"
echo ""

streamlit run start_dashboard.py
