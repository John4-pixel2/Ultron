"""
Harvester Dashboard Integration.

Adds knowledge harvesting visualization to the existing dashboard.
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import streamlit as st

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.commands.harvester_commands import HarvesterCommands
from src.ai.knowledge.harvester import HarvesterAgent
from src.components.infobox import manual_link, show_help, show_sidebar_help


def show_harvester_section():
    """Display Harvester knowledge section in dashboard."""
    st.header("🌾 Knowledge Harvester")

    # Show help infobox
    show_help("Knowledge Harvester", expanded=True)

    # Show sidebar help
    show_sidebar_help("Knowledge Harvester")

    # Initialize session state
    if "harvester_results" not in st.session_state:
        st.session_state.harvester_results = []

    # Create tabs for different functions
    tab1, tab2, tab3 = st.tabs(
        ["📚 Harvest Knowledge", "🔍 Research Mode", "📊 Knowledge Base"]
    )

    with tab1:
        show_harvest_interface()

    with tab2:
        show_research_interface()

    with tab3:
        show_knowledge_summary()


def show_harvest_interface():
    """Interface for harvesting new knowledge."""
    st.subheader("📚 Harvest from External Sources")

    col1, col2 = st.columns([3, 1])

    with col1:
        url = st.text_input(
            "Enter URL to harvest:",
            placeholder="https://git1file.com/user/repo or https://raw.githubusercontent.com/...",
            help="Enter a GitHub URL, documentation link, or any technical resource",
        )

    with col2:
        st.write("")  # Spacer
        harvest_button = st.button("🌾 Harvest", type="primary")

    if harvest_button and url:
        with st.spinner("🌾 Harvesting knowledge..."):
            try:
                import asyncio

                harvester = HarvesterAgent(PROJECT_ROOT)

                # Run async harvest
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                result = loop.run_until_complete(harvester.harvest(url))
                loop.close()

                if result.get("success"):
                    st.success("✅ Successfully harvested knowledge!")

                    # Display results
                    insight = result.get("insight", {})

                    st.subheader("🎯 Harvested Insights")

                    # Summary
                    if "summary" in insight:
                        st.write("**Summary:**")
                        st.info(insight["summary"])

                    # Skills and Tools
                    col1, col2 = st.columns(2)
                    with col1:
                        skills = insight.get("skills", [])
                        st.write(f"**🛠️ Skills Found ({len(skills)}):**")
                        for skill in skills:
                            st.write(f"• {skill}")

                    with col2:
                        tools = insight.get("tools", [])
                        st.write(f"**🔧 Tools Mentioned ({len(tools)}):**")
                        for tool in tools:
                            st.write(f"• {tool}")

                    # Store in session state
                    st.session_state.harvester_results.append(
                        {
                            "url": url,
                            "timestamp": datetime.now().isoformat(),
                            "result": result,
                        }
                    )

                else:
                    st.error(f"❌ Harvest failed: {result.get('error')}")

            except Exception as e:
                st.error(f"❌ Error during harvest: {e}")

    # Show recent harvests
    if st.session_state.harvester_results:
        st.subheader("📜 Recent Harvests")
        for i, harvest in enumerate(reversed(st.session_state.harvester_results[-5:])):
            with st.expander(f"🌾 {harvest['url']} - {harvest['timestamp'][:19]}"):
                st.json(harvest["result"])


def show_research_interface():
    """Interface for research mode."""
    st.subheader("🔍 Research Mode")

    query = st.text_input(
        "Research topic:",
        placeholder="e.g., autonomous agent frameworks, dashboard UI patterns",
        help="Enter a topic to research and get relevant source suggestions",
    )

    if st.button("🔍 Research"):
        if query:
            with st.spinner("🔍 Finding relevant sources..."):
                try:
                    import asyncio

                    harvester_cmd = HarvesterCommands()

                    # Run async research
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    result = loop.run_until_complete(harvester_cmd.research_mode(query))
                    loop.close()

                    if result.get("status") == "research_suggestions":
                        st.success(
                            f"📚 Found {len(result['suggested_urls'])} relevant sources"
                        )

                        for i, suggestion in enumerate(result["suggested_urls"], 1):
                            with st.expander(f"📖 Source {i}: {suggestion['reason']}"):
                                st.code(suggestion["url"])
                                if st.button(
                                    f"🌾 Harvest This Source", key=f"harvest_{i}"
                                ):
                                    # Auto-harvest this source
                                    st.session_state.selected_url = suggestion["url"]
                                    st.rerun()
                    else:
                        st.error("❌ Research failed")

                except Exception as e:
                    st.error(f"❌ Error during research: {e}")
        else:
            st.warning("⚠️ Please enter a research topic")


def show_knowledge_summary():
    """Display knowledge base summary."""
    st.subheader("📊 Knowledge Base Summary")

    try:
        harvester = HarvesterAgent(PROJECT_ROOT)
        summary = harvester.get_harvest_summary()

        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📚 Sources", summary["total_sources"])
        with col2:
            st.metric("🧠 Concepts", summary["total_concepts"])
        with col3:
            st.metric("🔧 Tools", summary["total_tools"])
        with col4:
            st.metric(
                "📅 Last Updated",
                summary["last_updated"][:10] if summary["last_updated"] else "Never",
            )

        # Recent sources
        if summary["recent_sources"]:
            st.subheader("📜 Recently Harvested Sources")
            for source in summary["recent_sources"]:
                st.write(f"• {source}")

        # Knowledge base details
        st.subheader("🗄️ Knowledge Base Details")

        # Load and display knowledge base content
        kb_data = harvester.knowledge_manager._load_kb()
        external_insights = kb_data.get("external_insights", [])

        if external_insights:
            st.write(f"**Total External Insights:** {len(external_insights)}")

            for i, insight in enumerate(external_insights[-3:], 1):  # Show last 3
                with st.expander(f"🧠 Insight {i}: {insight['source'][:50]}..."):
                    st.write(f"**Source:** {insight['source']}")
                    st.write(f"**Timestamp:** {insight['timestamp']}")

                    insight_data = insight.get("insight", {})
                    if "summary" in insight_data:
                        st.write(f"**Summary:** {insight_data['summary']}")

                    if "skills" in insight_data:
                        skills = insight_data["skills"]
                        if skills:
                            st.write(f"**Skills:** {', '.join(skills)}")

                    if "tools" in insight_data:
                        tools = insight_data["tools"]
                        if tools:
                            st.write(f"**Tools:** {', '.join(tools)}")
        else:
            st.info(
                "📝 No external insights harvested yet. Start by harvesting some URLs!"
            )

        # Add manual link
        st.markdown("---")
        st.markdown(manual_link("Knowledge Harvester", "📋 Full Harvester Manual"))

    except Exception as e:
        st.error(f"❌ Error loading knowledge summary: {e}")


def add_harvester_to_dashboard():
    """Add harvester section to existing dashboard."""
    # This function can be imported and called from the main dashboard
    show_harvester_section()


# Standalone test
if __name__ == "__main__":
    st.set_page_config(layout="wide", page_title="Knowledge Harvester Dashboard")
    st.title("🌾 Knowledge Harvester Dashboard")

    # Add the harvester section
    show_harvester_section()
