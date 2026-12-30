from pathlib import Path

import streamlit as st

# Multi-page navigation
st.set_page_config(page_title="AI Production System", page_icon="🤖", layout="wide")

st.title("🤖 AI Production System")
st.markdown("---")

# Navigation options
col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("🏠 Main Dashboard", type="primary"):
        st.switch_page("pages/ai_production_dashboard.py")

with col2:
    if st.button("🎭 Orchestrator Chat"):
        st.switch_page("pages/orchestrator_chat.py")

with col3:
    if st.button("🏛️ Hall of Agents"):
        st.switch_page("pages/ai_agents.py")

with col4:
    if st.button("📊 Analytics"):
        st.switch_page("pages/ai_production_dashboard.py")

# System overview
st.header("🎯 System Overview")

col1, col2 = st.columns(2)

with col1:
    st.subheader("🤖 Available Systems")
    systems = [
        {"name": "AI Production Dashboard", "port": 8501, "status": "Active"},
        {"name": "Orchestrator Chat", "port": 8502, "status": "Active"},
        {"name": "Hall of Agents", "port": 8503, "status": "Active"},
        {"name": "Analytics", "port": 8504, "status": "Active"},
    ]

    for system in systems:
        st.write(f"📍 {system['name']} - Port {system['port']} - {system['status']}")

with col2:
    st.subheader("🚀 Quick Launch")

    launch_ports = {
        "Main Dashboard": 8501,
        "Orchestrator": 8502,
        "Hall of Agents": 8503,
        "Analytics": 8504,
    }

    for name, port in launch_ports.items():
        st.write(f"🌐 http://localhost:{port} - {name}")

st.markdown("---")
st.info(
    "🎉 All systems operational! Use the buttons above to navigate to specific dashboards."
)
