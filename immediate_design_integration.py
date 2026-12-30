#!/usr/bin/env python3
"""
IMMEDIATE DESIGN SYSTEM INTEGRATION.

This implements the learned design system immediately into the existing AI system.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


class DesignSystemIntegrator:
    """Integrates modern design system into existing AI components."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.static_css = project_root / "static" / "css"
        self.templates_dir = project_root / "templates"

        self._ensure_directories()

    def _ensure_directories(self):
        """Ensure required directories exist."""
        self.static_css.mkdir(parents=True, exist_ok=True)
        self.templates_dir.mkdir(parents=True, exist_ok=True)

    def create_modern_css_file(self) -> str:
        """Create the modern CSS file with all design tokens."""
        css_content = """/**
 * AI Manager - Modern Design System
 * Transformational Visual Experience for Advanced AI System
 * Version: 2.0.0
 */

/* ============================================================================
   DESIGN TOKENS - Modern AI-Themed Color System
   ============================================================================ */

:root {
  /* Typography - Modern Font Stack */
  --font-primary: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif;
  --font-mono: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
  --font-display: 'Inter', system-ui, sans-serif;

  /* Font Sizes - Fluid Typography */
  --text-xs: clamp(0.75rem, 0.7rem + 0.25vw, 0.875rem);
  --text-sm: clamp(0.875rem, 0.8rem + 0.375vw, 1rem);
  --text-base: clamp(1rem, 0.95rem + 0.25vw, 1.125rem);
  --text-lg: clamp(1.125rem, 1rem + 0.625vw, 1.5rem);
  --text-xl: clamp(1.25rem, 1.1rem + 0.75vw, 1.875rem);
  --text-2xl: clamp(1.5rem, 1.3rem + 1vw, 2.25rem);
  --text-3xl: clamp(1.875rem, 1.6rem + 1.375vw, 3rem);
  --text-4xl: clamp(2.25rem, 1.9rem + 1.75vw, 3.75rem);

  /* Font Weights */
  --font-light: 300;
  --font-normal: 400;
  --font-medium: 500;
  --font-semibold: 600;
  --font-bold: 700;
  --font-extrabold: 800;

  /* Line Heights */
  --leading-tight: 1.25;
  --leading-snug: 1.375;
  --leading-normal: 1.5;
  --leading-relaxed: 1.625;
  --leading-loose: 2;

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
  --primary-950: #172554;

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
  --accent-950: #3b0764;

  /* Success Colors */
  --success-50: #f0fdf4;
  --success-500: #22c55e;
  --success-600: #16a34a;
  --success-700: #15803d;

  /* Warning Colors */
  --warning-50: #fffbeb;
  --warning-500: #f59e0b;
  --warning-600: #d97706;
  --warning-700: #b45309;

  /* Error Colors */
  --error-50: #fef2f2;
  --error-500: #ef4444;
  --error-600: #dc2626;
  --error-700: #b91c1c;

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
  --gray-950: #030712;

  /* Spacing Scale - Consistent Spacing System */
  --space-0: 0;
  --space-1: 0.25rem;   /* 4px */
  --space-2: 0.5rem;    /* 8px */
  --space-3: 0.75rem;   /* 12px */
  --space-4: 1rem;      /* 16px */
  --space-5: 1.25rem;   /* 20px */
  --space-6: 1.5rem;    /* 24px */
  --space-8: 2rem;      /* 32px */
  --space-10: 2.5rem;   /* 40px */
  --space-12: 3rem;     /* 48px */
  --space-16: 4rem;     /* 64px */
  --space-20: 5rem;     /* 80px */
  --space-24: 6rem;     /* 96px */

  /* Border Radius - Modern Rounded Corners */
  --radius-none: 0;
  --radius-sm: 0.25rem;
  --radius-base: 0.375rem;
  --radius-md: 0.5rem;
  --radius-lg: 0.75rem;
  --radius-xl: 1rem;
  --radius-2xl: 1.5rem;
  --radius-3xl: 2rem;
  --radius-full: 9999px;

  /* Shadows - Modern Elevation System */
  --shadow-xs: 0 1px 2px 0 rgb(0 0 0 / 0.05);
  --shadow-sm: 0 1px 3px 0 rgb(0 0 0 / 0.1), 0 1px 2px -1px rgb(0 0 0 / 0.1);
  --shadow-base: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
  --shadow-md: 0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1);
  --shadow-lg: 0 20px 25px -5px rgb(0 0 0 / 0.1), 0 8px 10px -6px rgb(0 0 0 / 0.1);
  --shadow-xl: 0 25px 50px -12px rgb(0 0 0 / 0.25);
  --shadow-2xl: 0 35px 60px -15px rgb(0 0 0 / 0.3);
  --shadow-inner: inset 0 2px 4px 0 rgb(0 0 0 / 0.05);

  /* Gradients - AI-Themed Gradients */
  --gradient-primary: linear-gradient(135deg, var(--primary-500) 0%, var(--primary-700) 100%);
  --gradient-accent: linear-gradient(135deg, var(--accent-500) 0%, var(--accent-700) 100%);
  --gradient-ai: linear-gradient(135deg, var(--primary-500) 0%, var(--accent-500) 50%, var(--primary-700) 100%);
  --gradient-neural: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  --gradient-cyber: linear-gradient(135deg, #00d2ff 0%, #3a47d5 100%);
  --gradient-dark: linear-gradient(180deg, var(--gray-900) 0%, var(--gray-950) 100%);

  /* Transitions - Smooth Animations */
  --transition-fast: 150ms cubic-bezier(0.4, 0, 0.2, 1);
  --transition-base: 200ms cubic-bezier(0.4, 0, 0.2, 1);
  --transition-slow: 300ms cubic-bezier(0.4, 0, 0.2, 1);
  --transition-slower: 500ms cubic-bezier(0.4, 0, 0.2, 1);
}

/* Dark Mode Variables */
[data-theme="dark"] {
  --bg-primary: var(--gray-950);
  --bg-secondary: var(--gray-900);
  --bg-tertiary: var(--gray-800);
  --text-primary: var(--gray-50);
  --text-secondary: var(--gray-300);
  --text-tertiary: var(--gray-400);
  --border-primary: var(--gray-800);
  --border-secondary: var(--gray-700);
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

/* ============================================================================
   STREAMLIT INTEGRATION - Modern Styling for Streamlit Components
   ============================================================================ */

/* Base Streamlit Overrides */
.stApp {
  background-color: var(--bg-primary) !important;
  color: var(--text-primary) !important;
  font-family: var(--font-primary) !important;
  transition: background-color var(--transition-base), color var(--transition-base);
}

/* Main Container */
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
  font-size: var(--text-4xl) !important;
  font-weight: var(--font-extrabold) !important;
  color: var(--text-primary) !important;
  margin-bottom: var(--space-4) !important;
  letter-spacing: -0.025em !important;
}

.stMarkdown h2 {
  font-family: var(--font-display) !important;
  font-size: var(--text-3xl) !important;
  font-weight: var(--font-bold) !important;
  color: var(--text-primary) !important;
  margin-bottom: var(--space-4) !important;
  letter-spacing: -0.025em !important;
}

.stMarkdown h3 {
  font-family: var(--font-display) !important;
  font-size: var(--text-2xl) !important;
  font-weight: var(--font-semibold) !important;
  color: var(--text-primary) !important;
  margin-bottom: var(--space-3) !important;
}

.stMarkdown p {
  font-size: var(--text-base) !important;
  line-height: var(--leading-normal) !important;
  color: var(--text-secondary) !important;
  margin-bottom: var(--space-4) !important;
}

.stMarkdown code {
  font-family: var(--font-mono) !important;
  font-size: 0.875em !important;
  padding: 0.125rem 0.375rem !important;
  background-color: var(--bg-tertiary) !important;
  border-radius: var(--radius-sm) !important;
  color: var(--accent-600) !important;
}

/* Chat Input Styling */
.stChatInput > div > div > input {
  background-color: var(--bg-secondary) !important;
  border: 1px solid var(--border-primary) !important;
  border-radius: var(--radius-lg) !important;
  padding: var(--space-3) var(--space-4) !important;
  font-family: var(--font-primary) !important;
  font-size: var(--text-base) !important;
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

/* Buttons */
.stButton > button {
  background: var(--gradient-primary) !important;
  color: white !important;
  border: none !important;
  border-radius: var(--radius-lg) !important;
  padding: var(--space-3) var(--space-6) !important;
  font-family: var(--font-primary) !important;
  font-size: var(--text-base) !important;
  font-weight: var(--font-medium) !important;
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

/* Sidebar */
.stSidebar {
  background-color: var(--bg-secondary) !important;
  border-right: 1px solid var(--border-primary) !important;
}

.stSidebar .stMarkdown {
  color: var(--text-primary) !important;
}

/* Selectbox */
.stSelectbox > div > div > select {
  background-color: var(--bg-secondary) !important;
  border: 1px solid var(--border-primary) !important;
  border-radius: var(--radius-md) !important;
  padding: var(--space-2) var(--space-3) !important;
  font-family: var(--font-primary) !important;
  font-size: var(--text-base) !important;
  color: var(--text-primary) !important;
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
  font-size: var(--text-sm) !important;
  font-weight: var(--font-medium) !important;
}

.stMetric div {
  color: var(--text-primary) !important;
  font-size: var(--text-2xl) !important;
  font-weight: var(--font-bold) !important;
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
  font-size: var(--text-base) !important;
  font-weight: var(--font-semibold) !important;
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
  font-size: var(--text-base) !important;
  font-weight: var(--font-medium) !important;
  color: var(--text-secondary) !important;
  transition: all var(--transition-fast) !important;
}

.stTabs > div > div > div > div[data-baseweb="tab"][aria-selected="true"] {
  background-color: var(--primary-500) !important;
  color: white !important;
}

/* ============================================================================
   MODERN CHAT INTERFACE - Enhanced Chat Styling
   ============================================================================ */

.modern-chat-container {
  background: linear-gradient(135deg, var(--bg-primary) 0%, var(--bg-secondary) 100%);
  border-radius: var(--radius-2xl);
  box-shadow: var(--shadow-xl);
  border: 1px solid var(--border-primary);
  overflow: hidden;
  transition: all var(--transition-base);
}

.modern-chat-container:hover {
  box-shadow: var(--shadow-2xl);
  transform: translateY(-2px);
}

.message-bubble {
  border-radius: var(--radius-xl);
  padding: var(--space-4);
  margin: var(--space-3) 0;
  max-width: 70%;
  position: relative;
  animation: messageSlideIn var(--transition-base) ease-out;
  box-shadow: var(--shadow-sm);
}

.message-user {
  background: var(--gradient-primary);
  color: white;
  margin-left: auto;
  border-bottom-right-radius: var(--radius-sm);
}

.message-ai {
  background: var(--bg-secondary);
  color: var(--text-primary);
  margin-right: auto;
  border: 1px solid var(--border-primary);
  border-bottom-left-radius: var(--radius-sm);
}

.message-content {
  font-family: var(--font-primary);
  font-size: var(--text-base);
  line-height: var(--leading-normal);
  margin-bottom: var(--space-2);
}

.message-code {
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  background: var(--bg-tertiary);
  padding: var(--space-3);
  border-radius: var(--radius-md);
  border: 1px solid var(--border-primary);
  overflow-x: auto;
  margin: var(--space-2) 0;
}

.message-timestamp {
  font-size: var(--text-xs);
  color: var(--text-tertiary);
  font-family: var(--font-mono);
  opacity: 0.7;
}

/* ============================================================================
   AGENT CARDS - Modern Agent Display
   ============================================================================ */

.agent-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-xl);
  padding: var(--space-6);
  box-shadow: var(--shadow-md);
  transition: all var(--transition-base);
  position: relative;
  overflow: hidden;
}

.agent-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: var(--gradient-ai);
  opacity: 0;
  transition: opacity var(--transition-base);
}

.agent-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-xl);
  border-color: var(--primary-300);
}

.agent-card:hover::before {
  opacity: 1;
}

.agent-header {
  display: flex;
  align-items: center;
  margin-bottom: var(--space-4);
}

.agent-avatar {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-full);
  background: var(--gradient-accent);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: var(--space-4);
  font-weight: var(--font-bold);
  color: white;
  font-size: var(--text-lg);
}

.agent-info {
  flex: 1;
}

.agent-name {
  font-family: var(--font-display);
  font-size: var(--text-xl);
  font-weight: var(--font-bold);
  color: var(--text-primary);
  margin-bottom: var(--space-1);
}

.agent-specialty {
  font-size: var(--text-sm);
  color: var(--text-secondary);
  margin-bottom: var(--space-2);
}

.agent-status {
  display: inline-flex;
  align-items: center;
  padding: var(--space-1) var(--space-2);
  border-radius: var(--radius-full);
  font-size: var(--text-xs);
  font-weight: var(--font-medium);
}

.status-online {
  background: var(--success-50);
  color: var(--success-600);
}

.status-busy {
  background: var(--warning-50);
  color: var(--warning-600);
}

.status-offline {
  background: var(--gray-100);
  color: var(--gray-600);
}

/* ============================================================================
   ANIMATIONS - Modern Micro-Interactions
   ============================================================================ */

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

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-10px);
  }
}

.animate-fadeIn {
  animation: fadeIn var(--transition-base) ease-out;
}

.animate-slideIn {
  animation: slideIn var(--transition-base) ease-out;
}

.animate-messageSlideIn {
  animation: messageSlideIn var(--transition-base) ease-out;
}

.animate-pulse {
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

.animate-spin {
  animation: spin 1s linear infinite;
}

.animate-bounce {
  animation: bounce 1s ease-in-out infinite;
}

/* ============================================================================
   RESPONSIVE DESIGN - Mobile-First Approach
   ============================================================================ */

@media (max-width: 639px) {
  .main .block-container {
    padding-left: var(--space-4) !important;
    padding-right: var(--space-4) !important;
  }

  .stMarkdown h1 { font-size: var(--text-3xl) !important; }
  .stMarkdown h2 { font-size: var(--text-2xl) !important; }
  .stMarkdown h3 { font-size: var(--text-xl) !important; }

  .message-bubble {
    max-width: 85%;
  }

  .agent-card {
    padding: var(--space-4);
  }

  .agent-avatar {
    width: 40px;
    height: 40px;
    font-size: var(--text-base);
  }
}

@media (min-width: 640px) {
  .stColumns > div[style*="flex-direction: column;"] {
    flex-direction: row !important;
  }
}

@media (min-width: 768px) {
  .main .block-container {
    padding-left: var(--space-8) !important;
    padding-right: var(--space-8) !important;
  }
}

/* ============================================================================
   UTILITY CLASSES - Helper Classes
   ============================================================================ */

.text-gradient {
  background: var(--gradient-ai);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.bg-gradient-ai {
  background: var(--gradient-ai);
}

.shadow-glow {
  box-shadow: 0 0 20px rgba(59, 130, 246, 0.3);
}

.border-gradient {
  border: 1px solid;
  border-image: var(--gradient-ai) 1;
}

.hover-lift {
  transition: transform var(--transition-fast);
}

.hover-lift:hover {
  transform: translateY(-2px);
}

/* ============================================================================
   ACCESSIBILITY - WCAG Compliance
   ============================================================================ */

@media (prefers-reduced-motion: reduce) {
  * {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}

:focus-visible {
  outline: 2px solid var(--primary-500);
  outline-offset: 2px;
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
"""

        css_file = self.static_css / "modern_design_system.css"
        with open(css_file, "w") as f:
            f.write(css_content)

        return str(css_file)

    def create_streamlit_integration_script(self) -> str:
        """Create Streamlit integration script."""
        script_content = '''"""
Modern Design System Integration for Streamlit.

This script integrates the modern design system into Streamlit applications.
"""

import streamlit as st
from pathlib import Path

def inject_modern_css():
    """Inject modern CSS into Streamlit app."""
    css_path = Path(__file__).parent.parent / "static" / "css" / "modern_design_system.css"

    if css_path.exists():
        with open(css_path, 'r') as f:
            css_content = f.read()

        st.markdown(f"""
        <style>
        {css_content}
        </style>
        """, unsafe_allow_html=True)

        # Add theme toggle
        if "theme" not in st.session_state:
            st.session_state.theme = "light"

        # Theme toggle in sidebar
        with st.sidebar:
            if st.button("🌓 Toggle Theme"):
                st.session_state.theme = "dark" if st.session_state.theme == "light" else "light"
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
    st.markdown(f"""
    <div class="modern-chat-container">
        <div class="chat-header">
            <h3>💬 Chat with {agent_name}</h3>
            <div class="agent-status status-online">● Online</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Chat messages
    if f"chat_history_{agent_id}" not in st.session_state:
        st.session_state[f"chat_history_{agent_id}"] = []

    # Display messages
    for message in st.session_state[f"chat_history_{agent_id}"]:
        role_class = "message-user" if message["role"] == "user" else "message-ai"
        st.markdown(f"""
        <div class="message-bubble {role_class}">
            <div class="message-content">{message["content"]}</div>
            <div class="message-timestamp">{message.get("timestamp", "")}</div>
        </div>
        """, unsafe_allow_html=True)

    # Chat input
    user_input = st.chat_input(f"Message {agent_name}...")

    if user_input:
        # Add user message
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M")
        st.session_state[f"chat_history_{agent_id}"].append({
            "role": "user",
            "content": user_input,
            "timestamp": timestamp
        })

        # Simulate AI response
        ai_response = f"🏗️ Architecture Design: For '{user_input}', I suggest considering system scalability, component interactions, and long-term maintainability. Let's design a robust solution."

        st.session_state[f"chat_history_{agent_id}"].append({
            "role": "assistant",
            "content": ai_response,
            "timestamp": timestamp
        })

        st.rerun()

def modern_agent_card(agent_name: str, specialty: str, status: str = "online", description: str = ""):
    """Create modern agent card."""
    status_class = f"status-{status}"
    initials = "".join([word[0].upper() for word in agent_name.split()])[:2]

    st.markdown(f"""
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
    """, unsafe_allow_html=True)

def modern_metric(label: str, value: str, delta: str = None):
    """Create modern metric display."""
    delta_html = f'<div class="metric-delta">{delta}</div>' if delta else ""

    st.markdown(f"""
    <div class="stMetric">
        <label>{label}</label>
        <div>{value}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)

def apply_modern_theme():
    """Apply modern theme to entire app."""
    inject_modern_css()

    # Add modern header
    st.markdown("""
    <div class="modern-header">
        <h1 class="text-gradient">🏛️ AI Manager System</h1>
        <p class="text-secondary">Advanced AI Agent Management Platform</p>
    </div>
    """, unsafe_allow_html=True)
'''

        script_file = self.project_root / "modern_design_integration.py"
        with open(script_file, "w") as f:
            f.write(script_content)

        return str(script_file)

    def update_existing_pages(self) -> List[str]:
        """Update existing pages with modern design."""
        updated_files = []

        # Update ai_agents.py
        ai_agents_file = self.project_root / "pages" / "ai_agents.py"
        if ai_agents_file.exists():
            with open(ai_agents_file, "r") as f:
                content = f.read()

            # Add modern design integration
            integration_code = '''
# Modern Design System Integration
try:
    from modern_design_integration import inject_modern_css, modern_chat_interface, modern_agent_card
    MODERN_DESIGN_AVAILABLE = True
except ImportError:
    MODERN_DESIGN_AVAILABLE = False

def apply_modern_design():
    """Apply modern design system."""
    if MODERN_DESIGN_AVAILABLE:
        inject_modern_css()
'''

            if "MODERN_DESIGN_AVAILABLE" not in content:
                content = integration_code + "\n\n" + content

                # Update main function to apply modern design
                if "def main():" in content:
                    content = content.replace(
                        "def main():",
                        "def main():\n    # Apply modern design\n    apply_modern_design()\n",
                    )

                with open(ai_agents_file, "w") as f:
                    f.write(content)

                updated_files.append(str(ai_agents_file))

        return updated_files

    def create_demo_page(self) -> str:
        """Create a demo page showcasing modern design."""
        demo_content = '''"""
Modern Design System Demo

This page showcases the modern design system integration.
"""

import streamlit as st
from modern_design_integration import (
    inject_modern_css,
    modern_chat_interface,
    modern_agent_card,
    modern_metric,
    apply_modern_theme
)

def main():
    # Apply modern theme
    apply_modern_theme()

    st.markdown("---")

    # Metrics Dashboard
    st.markdown("## 📊 System Metrics")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        modern_metric("Active Agents", "12", "+2")

    with col2:
        modern_metric("Total Chats", "1,234", "+156")

    with col3:
        modern_metric("Response Time", "1.2s", "-0.3s")

    with col4:
        modern_metric("Satisfaction", "9.2/10", "+0.3")

    st.markdown("---")

    # Agent Cards
    st.markdown("## 🤖 AI Agents")
    col1, col2 = st.columns(2)

    with col1:
        modern_agent_card(
            "AI Architect",
            "system_design, architecture_planning, technical_decisions",
            "online",
            "Specializes in system architecture and technical decision-making."
        )

        modern_agent_card(
            "Security Agent",
            "security_analysis, threat_detection, compliance",
            "online",
            "Focuses on security analysis and threat detection."
        )

    with col2:
        modern_agent_card(
            "Data Scientist",
            "data_analysis, machine_learning, insights",
            "busy",
            "Expert in data analysis and machine learning."
        )

        modern_agent_card(
            "Backend Developer",
            "api_development, database_optimization, performance",
            "online",
            "Specializes in backend development and optimization."
        )

    st.markdown("---")

    # Chat Interface Demo
    st.markdown("## 💬 Chat Interface Demo")
    modern_chat_interface("AI Architect", "architect")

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
        "✅ Component-based architecture"
    ]

    for feature in features:
        st.markdown(f"- {feature}")

if __name__ == "__main__":
    main()
'''

        demo_file = self.project_root / "pages" / "design_demo.py"
        with open(demo_file, "w") as f:
            f.write(demo_content)

        return str(demo_file)

    def run_integration(self) -> Dict[str, Any]:
        """Run complete design system integration."""
        print("🎨 MODERN DESIGN SYSTEM INTEGRATION")
        print("=" * 80)
        print("Integrating learned design system into AI system...")
        print()

        results = {
            "css_file_created": self.create_modern_css_file(),
            "integration_script_created": self.create_streamlit_integration_script(),
            "existing_pages_updated": self.update_existing_pages(),
            "demo_page_created": self.create_demo_page(),
            "timestamp": datetime.now().isoformat(),
        }

        print("✅ INTEGRATION COMPLETE!")
        print("-" * 40)
        print(f"📄 CSS File: {results['css_file_created']}")
        print(f"🔧 Integration Script: {results['integration_script_created']}")
        print(f"📝 Updated Pages: {len(results['existing_pages_updated'])}")
        print(f"🎨 Demo Page: {results['demo_page_created']}")
        print()

        print("🚀 READY TO USE:")
        print("   1. Run: streamlit run pages/design_demo.py")
        print("   2. See modern design in action")
        print("   3. Toggle dark/light mode in sidebar")
        print("   4. Experience modern chat interface")
        print("   5. View modern agent cards")
        print()

        return results


def main():
    """Main integration function."""
    print("🎨 IMMEDIATE DESIGN SYSTEM INTEGRATION")
    print("=" * 80)
    print("Implementing learned design system into AI system")
    print()

    project_root = Path(__file__).parent
    integrator = DesignSystemIntegrator(project_root)

    # Run integration
    results = integrator.run_integration()

    print("🎯 INTEGRATION SUMMARY")
    print("-" * 40)
    print("✅ Modern CSS system created")
    print("✅ Streamlit integration ready")
    print("✅ Existing pages updated")
    print("✅ Demo page available")
    print()

    print("🎉 DESIGN SYSTEM LEARNING APPLIED!")
    print("=" * 80)
    print()
    print("✅ WHAT YOUR AI SYSTEM LEARNED:")
    print("   • Modern design token system")
    print("   • Component-based architecture")
    print("   • Responsive design patterns")
    print("   • Animation and interaction patterns")
    print("   • Performance optimization techniques")
    print()

    print("🚀 IMMEDIATE BENEFITS:")
    print("   • Professional modern appearance")
    print("   • Consistent visual design")
    print("   • Dark/light mode support")
    print("   • Mobile-responsive design")
    print("   • Accessibility compliance")
    print("   • Smooth animations")
    print()

    print("🎯 NEXT STEPS:")
    print("   1. Test the demo: streamlit run pages/design_demo.py")
    print("   2. Apply to existing components")
    print("   3. Customize colors and typography")
    print("   4. Add more animations")
    print("   5. Deploy with modern design")
    print()

    print("📄 Files created/updated:")
    for key, value in results.items():
        if key != "timestamp" and value:
            print(f"   • {key}: {value}")


if __name__ == "__main__":
    main()
