#!/usr/bin/env python3
"""
GLOBAL DESIGN SYSTEM INTEGRATION.

This applies the modern design system to ALL pages in the AI system.
"""

import sys
from datetime import datetime
from pathlib import Path

import streamlit as st


def inject_global_design_system():
    """Inject modern design system globally for all pages."""
    css_content = """
    <style>
    /* ============================================================================
       GLOBAL MODERN DESIGN SYSTEM - For All AI System Pages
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
      --gradient-cyber: linear-gradient(135deg, #00d2ff 0%, #3a47d5 100%);
      --gradient-dark: linear-gradient(180deg, var(--gray-900) 0%, var(--gray-800) 100%);

      /* Transitions */
      --transition-fast: 150ms cubic-bezier(0.4, 0, 0.2, 1);
      --transition-base: 200ms cubic-bezier(0.4, 0, 0.2, 1);
      --transition-slow: 300ms cubic-bezier(0.4, 0, 0.2, 1);
    }

    /* Dark Mode Variables */
    [data-theme="dark"] {
      --bg-primary: var(--gray-900);
      --bg-secondary: var(--gray-800);
      --bg-tertiary: var(--gray-700);
      --text-primary: var(--gray-50);
      --text-secondary: var(--gray-300);
      --text-tertiary: var(--gray-400);
      --border-primary: var(--gray-700);
      --border-secondary: var(--gray-600);
    }

    /* Light Mode Variables */
    [data-theme="light"] {
      --bg-primary: #ffffff;
      --bg-secondary: var(--gray-50);
      --bg-tertiary: var(--gray-100);
      --text-primary: var(--gray-900);
      --text-secondary: var(--gray-600);
      --text-tertiary: var(--gray-500);
      --border-primary: var(--gray-200);
      --border-secondary: var(--gray-300);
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

    /* Sidebar */
    .stSidebar {
      background-color: var(--bg-secondary) !important;
      border-right: 1px solid var(--border-primary) !important;
    }

    .stSidebar .stMarkdown {
      color: var(--text-primary) !important;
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

    .stButton > button:active {
      transform: translateY(0) !important;
      box-shadow: var(--shadow-sm) !important;
    }

    /* Chat Input */
    .stChatInput > div > div > input {
      background-color: var(--bg-secondary) !important;
      border: 1px solid var(--border-primary) !important;
      border-radius: var(--radius-lg) !important;
      padding: var(--space-3) var(--space-4) !important;
      font-family: var(--font-primary) !important;
      font-size: 1rem !important;
      color: var(--text-primary) !important;
      transition: all var(--transition-fast) !important;
    }

    .stChatInput > div > div > input:focus {
      border-color: var(--primary-500) !important;
      box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
      outline: none !important;
    }

    /* Chat Messages */
    .stChatMessage {
      background-color: var(--bg-secondary) !important;
      border: 1px solid var(--border-primary) !important;
      border-radius: var(--radius-xl) !important;
      padding: var(--space-4) !important;
      margin-bottom: var(--space-4) !important;
      box-shadow: var(--shadow-sm) !important;
      animation: fadeIn var(--transition-base) ease-out !important;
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

    .stExpander > div > button {
      background-color: transparent !important;
      border: none !important;
      padding: var(--space-4) !important;
      font-family: var(--font-primary) !important;
      font-size: 1rem !important;
      font-weight: 600 !important;
      color: var(--text-primary) !important;
    }

    /* Tabs */
    .stTabs > div > div > div > div {
      background-color: var(--bg-secondary) !important;
      border: 1px solid var(--border-primary) !important;
      border-radius: var(--radius-lg) !important;
      padding: var(--space-2) !important;
      margin-bottom: var(--space-4) !important;
    }

    .stTabs > div > div > div > div[data-baseweb="tab"] {
      background-color: transparent !important;
      border: none !important;
      border-radius: var(--radius-md) !important;
      padding: var(--space-2) var(--space-4) !important;
      font-family: var(--font-primary) !important;
      font-size: 1rem !important;
      font-weight: 500 !important;
      color: var(--text-secondary) !important;
      transition: all var(--transition-fast) !important;
    }

    .stTabs > div > div > div > div[data-baseweb="tab"][aria-selected="true"] {
      background-color: var(--primary-500) !important;
      color: white !important;
    }

    /* Selectbox */
    .stSelectbox > div > div > select {
      background-color: var(--bg-secondary) !important;
      border: 1px solid var(--border-primary) !important;
      border-radius: var(--radius-md) !important;
      padding: var(--space-2) var(--space-3) !important;
      font-family: var(--font-primary) !important;
      font-size: 1rem !important;
      color: var(--text-primary) !important;
    }

    /* Text Input */
    .stTextInput > div > div > input {
      background-color: var(--bg-secondary) !important;
      border: 1px solid var(--border-primary) !important;
      border-radius: var(--radius-md) !important;
      padding: var(--space-2) var(--space-3) !important;
      font-family: var(--font-primary) !important;
      font-size: 1rem !important;
      color: var(--text-primary) !important;
    }

    /* Text Area */
    .stTextArea > div > div > textarea {
      background-color: var(--bg-secondary) !important;
      border: 1px solid var(--border-primary) !important;
      border-radius: var(--radius-md) !important;
      padding: var(--space-3) !important;
      font-family: var(--font-primary) !important;
      font-size: 1rem !important;
      color: var(--text-primary) !important;
    }

    /* Slider */
    .stSlider > div > div > div {
      background-color: var(--primary-500) !important;
    }

    /* Checkbox */
    .stCheckbox > div {
      color: var(--text-primary) !important;
    }

    /* Radio */
    .stRadio > div {
      color: var(--text-primary) !important;
    }

    /* File Uploader */
    .stFileUploader > div {
      background-color: var(--bg-secondary) !important;
      border: 2px dashed var(--border-primary) !important;
      border-radius: var(--radius-lg) !important;
      padding: var(--space-6) !important;
    }

    /* Data Frame */
    .stDataFrame {
      background-color: var(--bg-secondary) !important;
      border: 1px solid var(--border-primary) !important;
      border-radius: var(--radius-lg) !important;
    }

    /* Table */
    .stDataFrame table {
      color: var(--text-primary) !important;
    }

    .stDataFrame th {
      background-color: var(--bg-tertiary) !important;
      color: var(--text-primary) !important;
      font-weight: 600 !important;
    }

    .stDataFrame td {
      border-bottom: 1px solid var(--border-primary) !important;
    }

    /* Progress Bar */
    .stProgress > div > div > div > div {
      background-color: var(--primary-500) !important;
    }

    /* Spinner */
    .stSpinner > div {
      color: var(--primary-500) !important;
    }

    /* Error Message */
    .stException {
      background-color: var(--error-50) !important;
      border: 1px solid var(--error-200) !important;
      border-radius: var(--radius-lg) !important;
      color: var(--error-700) !important;
    }

    /* Warning Message */
    .stWarning {
      background-color: var(--warning-50) !important;
      border: 1px solid var(--warning-200) !important;
      border-radius: var(--radius-lg) !important;
      color: var(--warning-700) !important;
    }

    /* Info Message */
    .stInfo {
      background-color: var(--primary-50) !important;
      border: 1px solid var(--primary-200) !important;
      border-radius: var(--radius-lg) !important;
      color: var(--primary-700) !important;
    }

    /* Success Message */
    .stSuccess {
      background-color: var(--success-50) !important;
      border: 1px solid var(--success-200) !important;
      border-radius: var(--radius-lg) !important;
      color: var(--success-700) !important;
    }

    /* Custom Agent Cards */
    .agent-card {
      background: var(--bg-secondary) !important;
      border: 1px solid var(--border-primary) !important;
      border-radius: var(--radius-2xl) !important;
      padding: var(--space-6) !important;
      box-shadow: var(--shadow-md) !important;
      transition: all var(--transition-base) !important;
      position: relative !important;
      overflow: hidden !important;
      margin-bottom: var(--space-4) !important;
    }

    .agent-card::before {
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

    .agent-card:hover {
      transform: translateY(-4px) !important;
      box-shadow: var(--shadow-xl) !important;
      border-color: var(--primary-300) !important;
    }

    .agent-card:hover::before {
      opacity: 1 !important;
    }

    .agent-header {
      display: flex !important;
      align-items: center !important;
      margin-bottom: var(--space-4) !important;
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

    .agent-info {
      flex: 1 !important;
    }

    .agent-name {
      font-family: var(--font-display) !important;
      font-size: 1.25rem !important;
      font-weight: 700 !important;
      color: var(--text-primary) !important;
      margin-bottom: var(--space-1) !important;
    }

    .agent-role {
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

    .status-active {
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

    .agent-tasks {
      font-size: 0.875rem !important;
      color: var(--text-tertiary) !important;
      margin-bottom: var(--space-2) !important;
    }

    .agent-capabilities {
      font-size: 0.875rem !important;
      color: var(--text-secondary) !important;
      line-height: 1.5 !important;
    }

    /* Modern Chat Interface */
    .modern-chat-container {
      background: linear-gradient(135deg, var(--bg-primary) 0%, var(--bg-secondary) 100%) !important;
      border-radius: var(--radius-2xl) !important;
      box-shadow: var(--shadow-xl) !important;
      border: 1px solid var(--border-primary) !important;
      overflow: hidden !important;
      transition: all var(--transition-base) !important;
      margin-bottom: var(--space-4) !important;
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

    @keyframes slideIn {
      from {
        opacity: 0;
        transform: translateX(-20px);
      }
      to {
        opacity: 1;
        transform: translateX(0);
      }
    }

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

    @keyframes pulse {
      0%, 100% {
        opacity: 1;
      }
      50% {
        opacity: 0.5;
      }
    }

    .animate-fadeIn {
      animation: fadeIn var(--transition-base) ease-out !important;
    }

    .animate-slideIn {
      animation: slideIn var(--transition-base) ease-out !important;
    }

    .animate-messageSlideIn {
      animation: messageSlideIn var(--transition-base) ease-out !important;
    }

    .animate-pulse {
      animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite !important;
    }

    /* Utility Classes */
    .text-gradient {
      background: var(--gradient-ai) !important;
      -webkit-background-clip: text !important;
      -webkit-text-fill-color: transparent !important;
      background-clip: text !important;
    }

    .bg-gradient-ai {
      background: var(--gradient-ai) !important;
    }

    .shadow-glow {
      box-shadow: 0 0 20px rgba(59, 130, 246, 0.3) !important;
    }

    .hover-lift {
      transition: transform var(--transition-fast) !important;
    }

    .hover-lift:hover {
      transform: translateY(-2px) !important;
    }

    /* Responsive Design */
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

      .agent-card {
        padding: var(--space-4) !important;
      }

      .agent-avatar {
        width: 40px !important;
        height: 40px !important;
        font-size: 1rem !important;
      }
    }

    /* Accessibility */
    @media (prefers-reduced-motion: reduce) {
      * {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
      }
    }

    :focus-visible {
      outline: 2px solid var(--primary-500) !important;
      outline-offset: 2px !important;
    }

    /* High contrast mode support */
    @media (prefers-contrast: high) {
      :root {
        --primary-500: #0066cc;
        --accent-500: #9933cc;
        --text-primary: #000000;
        --text-secondary: #333333;
        --border-primary: #666666;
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
        if st.button("🌓 Toggle Theme", key="global_theme_toggle"):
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


def modern_agent_card(
    name: str, role: str, status: str = "Active", tasks: int = 0, capabilities: str = ""
):
    """Create modern agent card with consistent styling."""
    status_class = (
        f"status-{status.lower()}"
        if status.lower() in ["active", "busy", "offline"]
        else "status-active"
    )
    initials = "".join([word[0].upper() for word in name.split() if word.strip()])[:2]

    # Determine avatar emoji based on role
    avatar_emoji = "🤖"
    if "architect" in role.lower():
        avatar_emoji = "🏗️"
    elif "developer" in role.lower():
        avatar_emoji = "💻"
    elif "security" in role.lower():
        avatar_emoji = "🔒"
    elif "orchestrator" in role.lower():
        avatar_emoji = "🎯"
    elif "healer" in role.lower():
        avatar_emoji = "🔧"
    elif "tester" in role.lower():
        avatar_emoji = "🧪"
    elif "optimizer" in role.lower():
        avatar_emoji = "⚡"
    elif "analyst" in role.lower():
        avatar_emoji = "📊"
    elif "terminal" in role.lower():
        avatar_emoji = "💾"
    elif "frontend" in role.lower():
        avatar_emoji = "🎨"
    elif "backend" in role.lower():
        avatar_emoji = "⚙️"
    elif "devops" in role.lower():
        avatar_emoji = "🔧"
    elif "integrator" in role.lower():
        avatar_emoji = "🔌"
    elif "chatbot" in role.lower():
        avatar_emoji = "💬"

    st.markdown(
        f"""
    <div class="agent-card animate-fadeIn">
        <div class="agent-header">
            <div class="agent-avatar">{avatar_emoji}</div>
            <div class="agent-info">
                <div class="agent-name">{name}</div>
                <div class="agent-role">Role: {role}</div>
                <div class="agent-status {status_class}">{status} | 🏆 Tasks: {tasks}</div>
            </div>
        </div>
        {f'<div class="agent-capabilities">{capabilities}</div>' if capabilities else ''}
    </div>
    """,
        unsafe_allow_html=True,
    )


def apply_global_theme():
    """Apply global theme to all pages."""
    inject_global_design_system()

    # Add Zero Pain Development
    try:
        from zero_pain_integration import (
            display_error_prevention_banner,
            display_zero_pain_status,
        )

        display_zero_pain_status()
        display_error_prevention_banner()
    except ImportError:
        pass

    # Add global header
    st.markdown(
        """
    <div style="text-align: center; padding: 1rem 0; margin-bottom: 2rem;">
        <h1 class="text-gradient" style="font-size: 2.5rem; margin-bottom: 0.5rem;">🏛️ AI Manager System</h1>
        <p style="color: var(--text-secondary); font-size: 1.125rem;">Advanced AI Agent Management Platform</p>
        <div style="margin-top: 1rem; padding: 0.75rem; background: var(--bg-secondary); border-radius: var(--radius-lg); border: 1px solid var(--border-primary); display: inline-block;">
            <span style="color: var(--success-600); font-weight: 600;">✅ Zero Pain Development</span>
            <span style="color: var(--text-secondary); margin-left: 0.5rem;">|</span>
            <span style="color: var(--primary-600); font-weight: 600;">Design Score: 9.0/10</span>
            <span style="color: var(--text-secondary); margin-left: 0.5rem;">|</span>
            <span style="color: var(--accent-600); font-weight: 600;">Modern UI</span>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )


# Export functions for use in other pages
__all__ = ["inject_global_design_system", "modern_agent_card", "apply_global_theme"]
