"""
Modern Design System Demo

This page showcases the modern design system integration.
"""

import sys
from pathlib import Path

import streamlit as st

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Modern Design System Integration
try:
    from modern_design_integration import (
        apply_modern_theme,
        inject_modern_css,
        modern_agent_card,
        modern_chat_interface,
        modern_metric,
    )

    MODERN_DESIGN_AVAILABLE = True
except ImportError:
    MODERN_DESIGN_AVAILABLE = False

    # Fallback functions if import fails
    def inject_modern_css():
        st.warning(
            "Modern design integration not available. Please ensure modern_design_integration.py is in the project root."
        )
        return False

    def modern_chat_interface(agent_name: str, agent_id: str):
        st.error(f"Chat interface not available: {agent_name}")

    def modern_agent_card(
        agent_name: str, specialty: str, status: str = "online", description: str = ""
    ):
        st.markdown(f"**{agent_name}** - {specialty} ({status})")
        if description:
            st.markdown(description)

    def modern_metric(label: str, value: str, delta: str = None):
        st.metric(label, value, delta)

    def apply_modern_theme():
        st.title("🏛️ AI Manager System")
        st.markdown("Advanced AI Agent Management Platform")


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
            "Specializes in system architecture and technical decision-making.",
        )

        modern_agent_card(
            "Security Agent",
            "security_analysis, threat_detection, compliance",
            "online",
            "Focuses on security analysis and threat detection.",
        )

    with col2:
        modern_agent_card(
            "Data Scientist",
            "data_analysis, machine_learning, insights",
            "busy",
            "Expert in data analysis and machine learning.",
        )

        modern_agent_card(
            "Backend Developer",
            "api_development, database_optimization, performance",
            "online",
            "Specializes in backend development and optimization.",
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
        "✅ Component-based architecture",
    ]

    for feature in features:
        st.markdown(f"- {feature}")


if __name__ == "__main__":
    main()
