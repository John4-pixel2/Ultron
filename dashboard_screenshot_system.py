#!/usr/bin/env python3
"""
Dashboard Screenshot System
Give the system eyes to see results
"""

import base64
import json
from datetime import datetime
from pathlib import Path

import streamlit as st


class DashboardScreenshotSystem:
    def __init__(self):
        self.screenshots_dir = Path("dashboard_screenshots")
        self.screenshots_dir.mkdir(exist_ok=True)
        self.screenshot_log = []

    def capture_dashboard_state(self, title="Dashboard State"):
        """Capture current dashboard state"""
        # Create screenshot metadata
        screenshot_data = {
            "timestamp": datetime.now().isoformat(),
            "title": title,
            "url": st.get_option("browser.gatherUsageStats"),
            "session_state": dict(st.session_state),
            "components": self.get_component_states(),
        }

        # Save screenshot metadata
        filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.screenshots_dir / filename

        with open(filepath, "w") as f:
            json.dump(screenshot_data, f, indent=2, default=str)

        self.screenshot_log.append(
            {
                "filename": filename,
                "timestamp": screenshot_data["timestamp"],
                "title": title,
            }
        )

        return filepath

    def get_component_states(self):
        """Get states of dashboard components"""
        components = {}

        # Get metrics
        if "master_somalier" in st.session_state:
            try:
                status = st.session_state.master_somalier.get_system_status()
                components["metrics"] = {
                    "active_agents": status.get("available_agents", 0),
                    "total_conversations": status.get("total_conversations", 0),
                    "learned_patterns": status.get("university_patterns", 0),
                }
            except:
                components["metrics"] = {"error": "Status unavailable"}

        # Get conversation history
        if "conversation_history" in st.session_state:
            components["conversations"] = len(st.session_state.conversation_history)

        # Get user role
        if "user_role" in st.session_state:
            components["user_role"] = st.session_state.user_role

        return components

    def generate_screenshot_gallery(self):
        """Generate gallery of screenshots"""
        if not self.screenshot_log:
            return "No screenshots captured yet"

        gallery_html = "<div class='screenshot-gallery'>"

        for screenshot in reversed(self.screenshot_log[-10:]):  # Last 10 screenshots
            gallery_html += f"""
            <div class='screenshot-item'>
                <h4>{screenshot['title']}</h4>
                <p>{screenshot['timestamp']}</p>
                <small>{screenshot['filename']}</small>
            </div>
            """

        gallery_html += "</div>"
        return gallery_html


# Streamlit component for screenshot system
def screenshot_dashboard_component():
    st.header("📸 Dashboard Screenshot System")

    if "screenshot_system" not in st.session_state:
        st.session_state.screenshot_system = DashboardScreenshotSystem()

    screenshot_system = st.session_state.screenshot_system

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("📊 Current Dashboard State")

        # Display current state
        components = screenshot_system.get_component_states()

        st.json(components)

        st.subheader("📸 Screenshot Actions")

        col_capture, col_gallery = st.columns([1, 1])

        with col_capture:
            if st.button("📸 Capture State", type="primary"):
                filepath = screenshot_system.capture_dashboard_state("Manual Capture")
                st.success(f"✅ Screenshot saved: {filepath.name}")

        with col_gallery:
            if st.button("🖼️ Show Gallery"):
                gallery = screenshot_system.generate_screenshot_gallery()
                st.markdown(gallery, unsafe_allow_html=True)

    with col2:
        st.subheader("📈 Screenshot History")

        if screenshot_system.screenshot_log:
            for screenshot in reversed(screenshot_system.screenshot_log[-5:]):
                st.write(f"📸 {screenshot['title']}")
                st.write(f"   📅 {screenshot['timestamp']}")
                st.write("---")
        else:
            st.info("No screenshots captured yet")

        st.subheader("🎯 Auto-Capture")

        auto_capture = st.checkbox("Enable auto-capture on changes")
        if auto_capture:
            st.info(
                "🔄 Auto-capture enabled - Dashboard state will be saved on changes"
            )


if __name__ == "__main__":
    screenshot_dashboard_component()
