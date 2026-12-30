import sys
from pathlib import Path

import streamlit as st

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from file_upload_system import render_file_upload_interface

# Page configuration
st.set_page_config(
    page_title="File Upload - AI Banking Supervisor", page_icon="📁", layout="wide"
)

# Render the file upload interface
render_file_upload_interface()
