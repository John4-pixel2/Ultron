#!/bin/bash
# Zero Pain Development - Case Studies Runner
# Sets up correct Python path and runs case studies

# Get project root directory
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Activate virtual environment
source "$PROJECT_ROOT/.venv/bin/activate"

# Add project root to Python path
export PYTHONPATH="$PROJECT_ROOT:$PYTHONPATH"

# Change to case_studies directory
cd "$PROJECT_ROOT/case_studies"

# Run case studies
echo "🚀 Running AI Tools Case Studies..."
python ai_tools_case_studies.py
