"""
Modern Design System Integration for Streamlit.

This script integrates the modern design system into Streamlit applications.
"""

from pathlib import Path

import streamlit as st


def inject_modern_css():
    """Inject modern CSS into Streamlit app."""
    css_path = (
        Path(__file__).parent.parent / "static" / "css" / "modern_design_system.css"
    )

    if css_path.exists():
        with open(css_path, "r") as f:
            css_content = f.read()

        st.markdown(
            f"""
        <style>
        {css_content}
        </style>
        """,
            unsafe_allow_html=True,
        )

        # Add theme toggle
        if "theme" not in st.session_state:
            st.session_state.theme = "light"

        # Theme toggle in sidebar
        with st.sidebar:
            if st.button("🌓 Toggle Theme"):
                st.session_state.theme = (
                    "dark" if st.session_state.theme == "light" else "light"
                )
                st.rerun()

        # Apply theme
        theme_script = f"""
        <script>
        document.documentElement.setAttribute('data-theme', '{st.session_state.theme}');
        </script>
        """
        st.markdown(theme_script, unsafe_allow_html=True)

        return True
    else:
        st.error("Modern design CSS file not found!")
        return False


def modern_chat_interface(agent_name: str, agent_id: str):
    """Create modern chat interface."""
    inject_modern_css()

    # Chat container
    st.markdown(
        f"""
    <div class="modern-chat-container">
        <div class="chat-header">
            <h3>💬 Chat with {agent_name}</h3>
            <div class="agent-status status-online">● Online</div>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # Chat messages
    if f"chat_history_{agent_id}" not in st.session_state:
        st.session_state[f"chat_history_{agent_id}"] = []

    # Display messages
    for message in st.session_state[f"chat_history_{agent_id}"]:
        role_class = "message-user" if message["role"] == "user" else "message-ai"
        st.markdown(
            f"""
        <div class="message-bubble {role_class}">
            <div class="message-content">{message["content"]}</div>
            <div class="message-timestamp">{message.get("timestamp", "")}</div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    # Chat input
    user_input = st.chat_input(f"Message {agent_name}...")

    if user_input:
        # Add user message
        from datetime import datetime

        timestamp = datetime.now().strftime("%H:%M")
        st.session_state[f"chat_history_{agent_id}"].append(
            {"role": "user", "content": user_input, "timestamp": timestamp}
        )

        # Simulate AI response
        ai_response = f"🏗️ Architecture Design: For '{user_input}', I suggest considering system scalability, component interactions, and long-term maintainability. Let's design a robust solution."

        st.session_state[f"chat_history_{agent_id}"].append(
            {"role": "assistant", "content": ai_response, "timestamp": timestamp}
        )

        st.rerun()


def modern_agent_card(
    agent_name: str, specialty: str, status: str = "online", description: str = ""
):
    """Create modern agent card."""
    status_class = f"status-{status}"
    initials = "".join([word[0].upper() for word in agent_name.split()])[:2]

    st.markdown(
        f"""
    <div class="agent-card">
        <div class="agent-header">
            <div class="agent-avatar">{initials}</div>
            <div class="agent-info">
                <div class="agent-name">{agent_name}</div>
                <div class="agent-specialty">{specialty}</div>
                <div class="agent-status {status_class}">● {status.title()}</div>
            </div>
        </div>
        {f'<div class="agent-description">{description}</div>' if description else ''}
    </div>
    """,
        unsafe_allow_html=True,
    )


def modern_metric(label: str, value: str, delta: str = None):
    """Create modern metric display."""
    delta_html = f'<div class="metric-delta">{delta}</div>' if delta else ""

    st.markdown(
        f"""
    <div class="stMetric">
        <label>{label}</label>
        <div>{value}</div>
        {delta_html}
    </div>
    """,
        unsafe_allow_html=True,
    )


def apply_modern_theme():
    """Apply modern theme to entire app."""
    inject_modern_css()

    # Add modern header
    st.markdown(
        """
    <div class="modern-header">
        <h1 class="text-gradient">🏛️ AI Manager System</h1>
        <p class="text-secondary">Advanced AI Agent Management Platform</p>
    </div>
    """,
        unsafe_allow_html=True,
    )
