#!/bin/bash
# Install Dashboard Dependencies Script

echo "Installing dashboard dependencies..."

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "ERROR: pip3 not found. Please install pip3 first."
    exit 1
fi

# Install requirements
echo "Installing streamlit, pandas, plotly..."
pip3 install streamlit pandas plotly numpy

# Verify installation
echo "Verifying installation..."
python3 -c "
try:
    import streamlit as st
    print('SUCCESS: streamlit installed')
except ImportError:
    print('ERROR: streamlit installation failed')

try:
    import pandas as pd
    print('SUCCESS: pandas installed')
except ImportError:
    print('ERROR: pandas installation failed')

try:
    import plotly.express as px
    print('SUCCESS: plotly installed')
except ImportError:
    print('ERROR: plotly installation failed')
"

echo "Dashboard dependencies installation completed!"
echo "You can now run the dashboards with: streamlit run pages/[dashboard_name].py"
