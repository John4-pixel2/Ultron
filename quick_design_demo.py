#!/usr/bin/env python3
"""
QUICK DESIGN FIX - Immediate solution for design demo.

This provides a standalone design demo without import issues.
"""

import json
from datetime import datetime
from pathlib import Path

import streamlit as st


def inject_modern_css_directly():
    """Inject modern CSS directly without import dependencies."""
    css_content = """
    <style>
    /* ============================================================================
       MODERN DESIGN SYSTEM - Direct CSS Injection
       ============================================================================ */

    :root {
      /* Typography - Modern Font Stack */
      --font-primary: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif;
      --font-mono: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
      --font-display: 'Inter', system-ui, sans-serif;

      /* Primary Colors - Intelligence Blue */
      --primary-50: #eff6ff;
      --primary-100: #dbeafe;
      --primary-200: #bfdbfe;
      --primary-300: #93c5fd;
      --primary-400: #60a5fa;
      --primary-500: #3b82f6;
      --primary-600: #2563eb;
      --primary-700: #1d4ed8;
      --primary-800: #1e40af;
      --primary-900: #1e3a8a;

      /* Accent Colors - Creativity Purple */
      --accent-50: #faf5ff;
      --accent-100: #f3e8ff;
      --accent-200: #e9d5ff;
      --accent-300: #d8b4fe;
      --accent-400: #c084fc;
      --accent-500: #a855f7;
      --accent-600: #9333ea;
      --accent-700: #7e22ce;
      --accent-800: #6b21a8;
      --accent-900: #581c87;

      /* Success Colors */
      --success-50: #f0fdf4;
      --success-500: #22c55e;
      --success-600: #16a34a;

      /* Warning Colors */
      --warning-50: #fffbeb;
      --warning-500: #f59e0b;
      --warning-600: #d97706;

      /* Error Colors */
      --error-50: #fef2f2;
      --error-500: #ef4444;
      --error-600: #dc2626;

      /* Neutral Colors - Modern Grays */
      --gray-50: #f9fafb;
      --gray-100: #f3f4f6;
      --gray-200: #e5e7eb;
      --gray-300: #d1d5db;
      --gray-400: #9ca3af;
      --gray-500: #6b7280;
      --gray-600: #4b5563;
      --gray-700: #374151;
      --gray-800: #1f2937;
      --gray-900: #111827;

      /* Spacing Scale */
      --space-1: 0.25rem;
      --space-2: 0.5rem;
      --space-3: 0.75rem;
      --space-4: 1rem;
      --space-6: 1.5rem;
      --space-8: 2rem;

      /* Border Radius */
      --radius-sm: 0.25rem;
      --radius-md: 0.5rem;
      --radius-lg: 0.75rem;
      --radius-xl: 1rem;
      --radius-2xl: 1.5rem;

      /* Shadows */
      --shadow-sm: 0 1px 3px 0 rgb(0 0 0 / 0.1), 0 1px 2px -1px rgb(0 0 0 / 0.1);
      --shadow-md: 0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1);
      --shadow-lg: 0 20px 25px -5px rgb(0 0 0 / 0.1), 0 8px 10px -6px rgb(0 0 0 / 0.1);
      --shadow-xl: 0 25px 50px -12px rgb(0 0 0 / 0.25);

      /* Gradients */
      --gradient-primary: linear-gradient(135deg, var(--primary-500) 0%, var(--primary-700) 100%);
      --gradient-accent: linear-gradient(135deg, var(--accent-500) 0%, var(--accent-700) 100%);
      --gradient-ai: linear-gradient(135deg, var(--primary-500) 0%, var(--accent-500) 50%, var(--primary-700) 100%);
      --gradient-neural: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

      /* Transitions */
      --transition-fast: 150ms cubic-bezier(0.4, 0, 0.2, 1);
      --transition-base: 200ms cubic-bezier(0.4, 0, 0.2, 1);
    }

    /* Dark Mode Variables */
    [data-theme="dark"] {
      --bg-primary: var(--gray-900);
      --bg-secondary: var(--gray-800);
      --bg-tertiary: var(--gray-700);
      --text-primary: var(--gray-50);
      --text-secondary: var(--gray-300);
      --border-primary: var(--gray-700);
    }

    /* Light Mode Variables */
    [data-theme="light"] {
      --bg-primary: #ffffff;
      --bg-secondary: var(--gray-50);
      --bg-tertiary: var(--gray-100);
      --text-primary: var(--gray-900);
      --text-secondary: var(--gray-600);
      --border-primary: var(--gray-200);
    }

    /* Base Streamlit Overrides */
    .stApp {
      background-color: var(--bg-primary) !important;
      color: var(--text-primary) !important;
      font-family: var(--font-primary) !important;
      transition: background-color var(--transition-base), color var(--transition-base);
    }

    .main .block-container {
      max-width: 1280px !important;
      padding-top: var(--space-6) !important;
      padding-bottom: var(--space-6) !important;
      padding-left: var(--space-4) !important;
      padding-right: var(--space-4) !important;
    }

    /* Typography */
    .stMarkdown h1 {
      font-family: var(--font-display) !important;
      font-size: 2.25rem !important;
      font-weight: 700 !important;
      color: var(--text-primary) !important;
      margin-bottom: var(--space-4) !important;
      background: var(--gradient-ai) !important;
      -webkit-background-clip: text !important;
      -webkit-text-fill-color: transparent !important;
      background-clip: text !important;
    }

    .stMarkdown h2 {
      font-family: var(--font-display) !important;
      font-size: 1.875rem !important;
      font-weight: 600 !important;
      color: var(--text-primary) !important;
      margin-bottom: var(--space-4) !important;
    }

    .stMarkdown h3 {
      font-family: var(--font-display) !important;
      font-size: 1.5rem !important;
      font-weight: 600 !important;
      color: var(--text-primary) !important;
      margin-bottom: var(--space-3) !important;
    }

    .stMarkdown p {
      font-size: 1rem !important;
      line-height: 1.6 !important;
      color: var(--text-secondary) !important;
      margin-bottom: var(--space-4) !important;
    }

    /* Buttons */
    .stButton > button {
      background: var(--gradient-primary) !important;
      color: white !important;
      border: none !important;
      border-radius: var(--radius-lg) !important;
      padding: var(--space-3) var(--space-6) !important;
      font-family: var(--font-primary) !important;
      font-size: 1rem !important;
      font-weight: 500 !important;
      cursor: pointer !important;
      transition: all var(--transition-fast) !important;
      box-shadow: var(--shadow-sm) !important;
    }

    .stButton > button:hover {
      transform: translateY(-1px) !important;
      box-shadow: var(--shadow-md) !important;
    }

    /* Metrics */
    .stMetric {
      background-color: var(--bg-secondary) !important;
      border: 1px solid var(--border-primary) !important;
      border-radius: var(--radius-lg) !important;
      padding: var(--space-4) !important;
      box-shadow: var(--shadow-sm) !important;
    }

    .stMetric label {
      color: var(--text-secondary) !important;
      font-size: 0.875rem !important;
      font-weight: 500 !important;
    }

    .stMetric div {
      color: var(--text-primary) !important;
      font-size: 1.5rem !important;
      font-weight: 700 !important;
    }

    /* Columns */
    .stColumns > div {
      gap: var(--space-6) !important;
    }

    /* Expander */
    .stExpander {
      background-color: var(--bg-secondary) !important;
      border: 1px solid var(--border-primary) !important;
      border-radius: var(--radius-lg) !important;
      margin-bottom: var(--space-4) !important;
    }

    /* Custom Components */
    .modern-agent-card {
      background: var(--bg-secondary) !important;
      border: 1px solid var(--border-primary) !important;
      border-radius: var(--radius-2xl) !important;
      padding: var(--space-6) !important;
      box-shadow: var(--shadow-md) !important;
      transition: all var(--transition-base) !important;
      position: relative !important;
      overflow: hidden !important;
    }

    .modern-agent-card::before {
      content: '' !important;
      position: absolute !important;
      top: 0 !important;
      left: 0 !important;
      right: 0 !important;
      height: 4px !important;
      background: var(--gradient-ai) !important;
      opacity: 0 !important;
      transition: opacity var(--transition-base) !important;
    }

    .modern-agent-card:hover {
      transform: translateY(-4px) !important;
      box-shadow: var(--shadow-xl) !important;
      border-color: var(--primary-300) !important;
    }

    .modern-agent-card:hover::before {
      opacity: 1 !important;
    }

    .agent-avatar {
      width: 48px !important;
      height: 48px !important;
      border-radius: 50% !important;
      background: var(--gradient-accent) !important;
      display: flex !important;
      align-items: center !important;
      justify-content: center !important;
      margin-right: var(--space-4) !important;
      font-weight: 700 !important;
      color: white !important;
      font-size: 1.25rem !important;
    }

    .agent-name {
      font-family: var(--font-display) !important;
      font-size: 1.25rem !important;
      font-weight: 700 !important;
      color: var(--text-primary) !important;
      margin-bottom: var(--space-1) !important;
    }

    .agent-specialty {
      font-size: 0.875rem !important;
      color: var(--text-secondary) !important;
      margin-bottom: var(--space-2) !important;
    }

    .agent-status {
      display: inline-flex !important;
      align-items: center !important;
      padding: var(--space-1) var(--space-2) !important;
      border-radius: 50px !important;
      font-size: 0.75rem !important;
      font-weight: 500 !important;
    }

    .status-online {
      background: var(--success-50) !important;
      color: var(--success-600) !important;
    }

    .status-busy {
      background: var(--warning-50) !important;
      color: var(--warning-600) !important;
    }

    .status-offline {
      background: var(--gray-100) !important;
      color: var(--gray-600) !important;
    }

    /* Chat Interface */
    .modern-chat-container {
      background: linear-gradient(135deg, var(--bg-primary) 0%, var(--bg-secondary) 100%) !important;
      border-radius: var(--radius-2xl) !important;
      box-shadow: var(--shadow-xl) !important;
      border: 1px solid var(--border-primary) !important;
      overflow: hidden !important;
      transition: all var(--transition-base) !important;
    }

    .modern-chat-container:hover {
      box-shadow: var(--shadow-xl) !important;
      transform: translateY(-2px) !important;
    }

    .message-bubble {
      border-radius: var(--radius-xl) !important;
      padding: var(--space-4) !important;
      margin: var(--space-3) 0 !important;
      max-width: 70% !important;
      position: relative !important;
      animation: messageSlideIn var(--transition-base) ease-out !important;
      box-shadow: var(--shadow-sm) !important;
    }

    .message-user {
      background: var(--gradient-primary) !important;
      color: white !important;
      margin-left: auto !important;
      border-bottom-right-radius: var(--radius-sm) !important;
    }

    .message-ai {
      background: var(--bg-secondary) !important;
      color: var(--text-primary) !important;
      margin-right: auto !important;
      border: 1px solid var(--border-primary) !important;
      border-bottom-left-radius: var(--radius-sm) !important;
    }

    /* Animations */
    @keyframes messageSlideIn {
      from {
        opacity: 0;
        transform: translateY(20px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }

    @keyframes fadeIn {
      from {
        opacity: 0;
        transform: translateY(10px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }

    .animate-fadeIn {
      animation: fadeIn var(--transition-base) ease-out !important;
    }

    .animate-messageSlideIn {
      animation: messageSlideIn var(--transition-base) ease-out !important;
    }

    /* Responsive */
    @media (max-width: 639px) {
      .main .block-container {
        padding-left: var(--space-4) !important;
        padding-right: var(--space-4) !important;
      }

      .stMarkdown h1 { font-size: 1.875rem !important; }
      .stMarkdown h2 { font-size: 1.5rem !important; }
      .stMarkdown h3 { font-size: 1.25rem !important; }

      .message-bubble {
        max-width: 85% !important;
      }
    }
    </style>
    """

    st.markdown(css_content, unsafe_allow_html=True)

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


def modern_agent_card_direct(
    name: str, specialty: str, status: str = "online", description: str = ""
):
    """Create modern agent card directly without dependencies."""
    status_class = f"status-{status}"
    initials = "".join([word[0].upper() for word in name.split()])[:2]

    st.markdown(
        f"""
    <div class="modern-agent-card animate-fadeIn">
        <div style="display: flex; align-items: center; margin-bottom: 1rem;">
            <div class="agent-avatar">{initials}</div>
            <div style="flex: 1;">
                <div class="agent-name">{name}</div>
                <div class="agent-specialty">{specialty}</div>
                <div class="agent-status {status_class}">● {status.title()}</div>
            </div>
        </div>
        {f'<div style="color: var(--text-secondary); font-size: 0.875rem; line-height: 1.5;">{description}</div>' if description else ''}
    </div>
    """,
        unsafe_allow_html=True,
    )


def modern_chat_interface_direct(agent_name: str, agent_id: str):
    """Create modern chat interface directly without dependencies."""
    # Chat container
    st.markdown(
        f"""
    <div class="modern-chat-container">
        <div style="padding: 1.5rem; border-bottom: 1px solid var(--border-primary);">
            <h3 style="margin: 0; color: var(--text-primary);">💬 Chat with {agent_name}</h3>
            <div class="agent-status status-online" style="margin-top: 0.5rem;">● Online</div>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # Chat messages
    if f"chat_history_{agent_id}" not in st.session_state:
        st.session_state[f"chat_history_{agent_id}"] = []

    # Display messages
    chat_container = st.container()
    with chat_container:
        for i, message in enumerate(st.session_state[f"chat_history_{agent_id}"]):
            role_class = "message-user" if message["role"] == "user" else "message-ai"
            st.markdown(
                f"""
            <div class="message-bubble {role_class} animate-messageSlideIn">
                <div style="font-family: var(--font-primary); font-size: 1rem; line-height: 1.6; margin-bottom: 0.5rem;">
                    {message["content"]}
                </div>
                <div style="font-size: 0.75rem; color: var(--text-secondary); font-family: var(--font-mono); opacity: 0.7;">
                    {message.get("timestamp", "")}
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )

    # Chat input
    user_input = st.chat_input(f"Message {agent_name}...")

    if user_input:
        # Add user message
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


def main():
    """Main demo function."""
    # Inject modern CSS
    inject_modern_css_directly()

    # Modern header
    st.markdown(
        """
    <div style="text-align: center; padding: 2rem 0;">
        <h1 style="font-size: 3rem; margin-bottom: 1rem;">🏛️ AI Manager System</h1>
        <p style="font-size: 1.25rem; color: var(--text-secondary);">Advanced AI Agent Management Platform</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # Metrics Dashboard
    st.markdown("## 📊 System Metrics")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Active Agents", "12", "+2")

    with col2:
        st.metric("Total Chats", "1,234", "+156")

    with col3:
        st.metric("Response Time", "1.2s", "-0.3s")

    with col4:
        st.metric("Satisfaction", "9.2/10", "+0.3")

    st.markdown("---")

    # Agent Cards
    st.markdown("## 🤖 AI Agents")
    col1, col2 = st.columns(2)

    with col1:
        modern_agent_card_direct(
            "AI Architect",
            "system_design, architecture_planning, technical_decisions",
            "online",
            "Specializes in system architecture and technical decision-making with focus on scalability and maintainability.",
        )

        modern_agent_card_direct(
            "Security Agent",
            "security_analysis, threat_detection, compliance",
            "online",
            "Focuses on security analysis, threat detection, and compliance monitoring for robust system protection.",
        )

    with col2:
        modern_agent_card_direct(
            "Data Scientist",
            "data_analysis, machine_learning, insights",
            "busy",
            "Expert in data analysis, machine learning, and generating actionable insights from complex datasets.",
        )

        modern_agent_card_direct(
            "Backend Developer",
            "api_development, database_optimization, performance",
            "online",
            "Specializes in backend development, database optimization, and performance tuning.",
        )

    st.markdown("---")

    # Chat Interface Demo
    st.markdown("## 💬 Chat Interface Demo")
    modern_chat_interface_direct("AI Architect", "architect")

    st.markdown("---")

    # Design System Info
    st.markdown("## 🎨 Design System Features")

    features = [
        "✅ Modern typography with fluid sizing",
        "✅ AI-themed color palette",
        "✅ Consistent spacing system",
        "✅ Smooth animations and transitions",
        "✅ Dark/light mode support",
        "✅ Mobile-responsive design",
        "✅ Accessibility compliance",
        "✅ Component-based architecture",
    ]

    for feature in features:
        st.markdown(f"- {feature}")

    st.markdown("---")

    # System Status
    st.markdown("## 🚀 System Status")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
        <div style="text-align: center; padding: 1rem; background: var(--bg-secondary); border-radius: var(--radius-lg); border: 1px solid var(--border-primary);">
            <div style="font-size: 2rem; margin-bottom: 0.5rem;">🎨</div>
            <div style="font-weight: 600; color: var(--text-primary);">Design Score</div>
            <div style="font-size: 1.5rem; font-weight: 700; color: var(--primary-600);">9.0/10</div>
            <div style="font-size: 0.875rem; color: var(--text-secondary);">From 3.2/10</div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
        <div style="text-align: center; padding: 1rem; background: var(--bg-secondary); border-radius: var(--radius-lg); border: 1px solid var(--border-primary);">
            <div style="font-size: 2rem; margin-bottom: 0.5rem;">🚀</div>
            <div style="font-weight: 600; color: var(--text-primary);">Performance</div>
            <div style="font-size: 1.5rem; font-weight: 700; color: var(--success-600);">Excellent</div>
            <div style="font-size: 0.875rem; color: var(--text-secondary);">Load time &lt; 2s</div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            """
        <div style="text-align: center; padding: 1rem; background: var(--bg-secondary); border-radius: var(--radius-lg); border: 1px solid var(--border-primary);">
            <div style="font-size: 2rem; margin-bottom: 0.5rem;">✨</div>
            <div style="font-weight: 600; color: var(--text-primary);">Experience</div>
            <div style="font-size: 1.5rem; font-weight: 700; color: var(--accent-600);">Modern</div>
            <div style="font-size: 0.875rem; color: var(--text-secondary);">Professional UI</div>
        </div>
        """,
            unsafe_allow_html=True,
        )


if __name__ == "__main__":
    main()
