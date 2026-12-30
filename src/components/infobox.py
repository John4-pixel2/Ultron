"""
Infobox Component - Interactive Help System

Provides contextual help and guidance for dashboard features.
Integrates with Documentation Agent for dynamic content.
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional

import streamlit as st

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


class InfoboxComponent:
    """Interactive infobox component for dashboards."""

    def __init__(self):
        self.infoboxes_path = PROJECT_ROOT / "docs" / "infoboxes"
        self.docs_path = PROJECT_ROOT / "docs" / "manuals"

    def show_infobox(
        self, feature_name: str, expanded: bool = False
    ) -> Optional[Dict[str, Any]]:
        """
        Display an interactive infobox for a feature.

        Args:
            feature_name: Name of the feature
            expanded: Whether to show the infobox expanded by default

        Returns:
            Infobox data if found, None otherwise
        """
        infobox_data = self._load_infobox(feature_name)

        if not infobox_data:
            # Show a placeholder if no infobox exists
            with st.expander(f"📚 {feature_name} Help", expanded=expanded):
                st.info(
                    f"No documentation available for '{feature_name}'. The Documentation Agent will create it automatically."
                )
                return None

        with st.expander(f"📚 {infobox_data['title']} Help", expanded=expanded):
            # Title and description
            st.markdown(f"### {infobox_data['title']}")
            st.markdown(infobox_data["description"])

            # Quick actions
            if infobox_data.get("quick_actions"):
                st.markdown("**🚀 Quick Actions:**")
                for action in infobox_data["quick_actions"]:
                    if st.button(action["label"], key=f"quick_action_{action['id']}"):
                        st.info(f"Action: {action['description']}")

            # Status indicators
            if infobox_data.get("status_indicators"):
                st.markdown("**📊 Status:**")
                cols = st.columns(len(infobox_data["status_indicators"]))
                for i, (key, value) in enumerate(
                    infobox_data["status_indicators"].items()
                ):
                    with cols[i]:
                        st.metric(key, value)

            # Help text
            if infobox_data.get("help_text"):
                st.markdown("**💡 Help:**")
                st.info(infobox_data["help_text"])

            # Tips
            if infobox_data.get("tips"):
                st.markdown("**🎯 Tips:**")
                for tip in infobox_data["tips"]:
                    st.success(f"• {tip}")

            # Related documentation
            if infobox_data.get("related_docs"):
                st.markdown("**📖 Related Documentation:**")
                for doc in infobox_data["related_docs"]:
                    st.markdown(f"• [{doc['title']}]({doc['url']})")

            # Manual link
            manual_path = (
                self.docs_path / f"{feature_name.lower().replace(' ', '_')}_manual.md"
            )
            if manual_path.exists():
                st.markdown(f"**📋 Full Manual:** [View Manual]({manual_path})")

        return infobox_data

    def _load_infobox(self, feature_name: str) -> Optional[Dict[str, Any]]:
        """Load infobox data for a feature."""
        infobox_path = (
            self.infoboxes_path
            / f"{feature_name.lower().replace(' ', '_')}_infobox.json"
        )

        if infobox_path.exists():
            try:
                with open(infobox_path, "r") as f:
                    return json.load(f)
            except Exception as e:
                st.error(f"Error loading infobox: {e}")

        return None

    def show_help_sidebar(self, feature_name: str):
        """Show help in sidebar."""
        infobox_data = self._load_infobox(feature_name)

        if infobox_data:
            st.sidebar.markdown("---")
            st.sidebar.markdown(f"### 📚 {infobox_data['title']}")
            st.sidebar.markdown(infobox_data["description"])

            if infobox_data.get("tips"):
                st.sidebar.markdown("**🎯 Quick Tips:**")
                for tip in infobox_data["tips"][:2]:  # Show first 2 tips
                    st.sidebar.markdown(f"• {tip}")

    def show_feature_overview(self):
        """Show overview of all documented features."""
        st.markdown("## 📚 Feature Documentation")

        # Load all infoboxes
        infoboxes = []
        for infobox_file in self.infoboxes_path.glob("*.json"):
            try:
                with open(infobox_file, "r") as f:
                    infoboxes.append(json.load(f))
            except Exception:
                continue

        if not infoboxes:
            st.info(
                "No features documented yet. The Documentation Agent will create documentation as you use features."
            )
            return

        # Group by category
        categories = {}
        for infobox in infoboxes:
            category = infobox.get("category", "general")
            if category not in categories:
                categories[category] = []
            categories[category].append(infobox)

        # Display by category
        for category, features in categories.items():
            st.markdown(f"### {category.title()}")

            cols = st.columns(min(len(features), 3))
            for i, feature in enumerate(features):
                with cols[i % len(cols)]:
                    with st.expander(f"🔹 {feature['title']}"):
                        st.markdown(feature["description"])

                        if feature.get("quick_actions"):
                            for action in feature["quick_actions"][
                                :1
                            ]:  # Show first action
                                if st.button(
                                    action["label"], key=f"overview_{action['id']}"
                                ):
                                    st.info(action["description"])

    def create_manual_link(self, feature_name: str, text: str = "📋 Manual") -> str:
        """Create a markdown link to the feature manual."""
        manual_path = (
            self.docs_path / f"{feature_name.lower().replace(' ', '_')}_manual.md"
        )
        if manual_path.exists():
            return f"[{text}]({manual_path})"
        return text

    def get_quick_help(self, feature_name: str) -> str:
        """Get quick help text for a feature."""
        infobox_data = self._load_infobox(feature_name)

        if infobox_data:
            return infobox_data.get("help_text", infobox_data.get("description", ""))

        return f"No help available for '{feature_name}'"


# Global instance
infobox = InfoboxComponent()


# Streamlit shorthand functions
def show_help(feature_name: str, expanded: bool = False):
    """Shorthand for showing infobox."""
    return infobox.show_infobox(feature_name, expanded)


def show_sidebar_help(feature_name: str):
    """Shorthand for showing sidebar help."""
    infobox.show_help_sidebar(feature_name)


def show_feature_docs():
    """Shorthand for showing feature overview."""
    infobox.show_feature_overview()


def manual_link(feature_name: str, text: str = "📋 Manual") -> str:
    """Shorthand for creating manual link."""
    return infobox.create_manual_link(feature_name, text)


def quick_help(feature_name: str) -> str:
    """Shorthand for getting quick help."""
    return infobox.get_quick_help(feature_name)
