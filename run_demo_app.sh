#!/bin/bash
# Zero Pain Development - Demo App Runner
# Sets up correct Python path and runs demo application

# Get project root directory
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Activate virtual environment
source "$PROJECT_ROOT/.venv/bin/activate"

# Add project root to Python path
export PYTHONPATH="$PROJECT_ROOT:$PYTHONPATH"

# Change to demo_applications directory
cd "$PROJECT_ROOT/demo_applications"

# Run demo app
echo "🎯 Starting AI Tools Demo App..."
streamlit run ai_tools_demo_app.py
