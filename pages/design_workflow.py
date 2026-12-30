"""
Design Workflow Dashboard Page
Systematic design management interface
"""

import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Global Design System Integration
import sys
from pathlib import Path

from src.ai.design_workflow_manager import DesignComplexity, design_manager

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

try:
    from global_design_system import apply_global_theme, modern_agent_card

    GLOBAL_DESIGN_AVAILABLE = True
except ImportError:
    GLOBAL_DESIGN_AVAILABLE = False

    # Fallback functions
    def apply_global_theme():
        st.title("🏛️ AI Manager System")
        st.markdown("Advanced AI Agent Management Platform")

    def modern_agent_card(
        name: str,
        role: str,
        status: str = "Active",
        tasks: int = 0,
        capabilities: str = "",
    ):
        st.markdown(f"**{name}** - {role} ({status}) - Tasks: {tasks}")
        if capabilities:
            st.markdown(capabilities)


def show_design_workflow():
    st.title("🎨 Design Workflow Manager")
    st.markdown("Systematic AI-powered design process")

    # Create new design request
    with st.expander("🆕 Create Design Request", expanded=True):
        title = st.text_input("Design Title")
        description = st.text_area("Description")
        complexity = st.selectbox("Complexity", [c.value for c in DesignComplexity])

        if st.button("🚀 Start Design Workflow"):
            if title and description:
                request_id = design_manager.create_design_request(
                    title, description, DesignComplexity(complexity)
                )
                st.success(f"Design request created: {request_id}")
                st.rerun()

    # Show active requests
    st.subheader("📋 Active Design Requests")
    active_requests = design_manager.get_active_requests()

    if active_requests:
        for req_id, request in active_requests.items():
            with st.expander(f"🔄 {request.title} ({request.complexity.value})"):
                st.write(request.description)
                st.write(f"**Status:** {request.status}")

                if st.button(f"▶️ Execute Workflow", key=f"execute_{req_id}"):
                    with st.spinner("Running design workflow..."):
                        result = asyncio.run(
                            design_manager.execute_design_workflow(req_id)
                        )
                        if result["success"]:
                            st.success("✅ Design workflow completed!")
                            st.json(result["summary"])
                        else:
                            st.error(f"❌ {result['error']}")
                    st.rerun()
    else:
        st.info("No active design requests")

    # Show design history
    st.subheader("📚 Design History")
    history = design_manager.get_design_history()

    if history:
        for design in history[-5:]:  # Show last 5
            with st.expander(f"✅ {design['request']['title']}"):
                st.write(f"**Completed:** {design['completed_at']}")
                st.json(design["summary"])
    else:
        st.info("No completed designs yet")


if __name__ == "__main__":
    show_design_workflow()
