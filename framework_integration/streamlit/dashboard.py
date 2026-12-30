"""
Streamlit Dashboard Integration for Master Somalier

Provides a beautiful dashboard interface for the Master Somalier.
"""

import asyncio
from typing import Any, Dict

import streamlit as st

from ..core.somalier import MasterSomalierCore


class StreamlitDashboard:
    """Streamlit dashboard for Master Somalier."""

    def __init__(self, sommelier_core: MasterSomalierCore):
        self.sommelier = sommelier_core

    def run(self):
        """Run the Streamlit dashboard."""
        st.set_page_config(
            page_title="Master Somalier",
            page_icon="🍷",
            layout="wide",
            initial_sidebar_state="expanded",
        )

        st.title("🍷 Master Somalier - AI Technology Consultant")
        st.markdown("---")

        # Sidebar
        with st.sidebar:
            st.header("Configuration")

            user_role = st.selectbox(
                "User Role",
                [
                    "manager",
                    "developer",
                    "executive",
                    "system_admin",
                    "business_analyst",
                ],
            )

            analysis_depth = st.selectbox(
                "Analysis Depth", ["quick", "comprehensive", "deep"]
            )

            enable_crewai = st.checkbox("Enable CrewAI Analysis", value=True)

            st.markdown("---")
            st.markdown("### Technology Focus")

            focus_areas = st.multiselect(
                "Focus Areas",
                ["frontend", "backend", "ai_ml", "database", "devops", "security"],
                default=["ai_ml", "backend"],
            )

        # Main content
        col1, col2 = st.columns([2, 1])

        with col1:
            st.header("Technology Analysis")

            # Query input
            query = st.text_area(
                "Enter your query:",
                placeholder="What are the biggest potentials in our current system?",
                height=100,
            )

            # Analyze button
            if st.button("🔍 Analyze", type="primary"):
                if query:
                    with st.spinner("Analyzing..."):
                        result = asyncio.run(
                            self._analyze_query(
                                query,
                                user_role,
                                analysis_depth,
                                focus_areas,
                                enable_crewai,
                            )
                        )

                        self._display_results(result)
                else:
                    st.warning("Please enter a query to analyze.")

        with col2:
            st.header("Quick Stats")

            # Display current tech stack
            tech_inventory = self.sommelier.get_technology_inventory()

            st.metric("Technologies", len(tech_inventory))
            st.metric(
                "High Potential",
                sum(
                    1
                    for tech in tech_inventory.values()
                    if tech.get("potential", "").upper() in ["HIGH", "VERY_HIGH"]
                ),
            )
            st.metric(
                "Active",
                sum(
                    1
                    for tech in tech_inventory.values()
                    if tech.get("status") == "ACTIVE"
                ),
            )

            st.markdown("---")
            st.markdown("### Recent Analyses")

            # Display recent analyses (placeholder)
            recent_analyses = [
                "Frontend modernization opportunities",
                "AI/ML stack optimization",
                "Performance bottlenecks identification",
            ]

            for analysis in recent_analyses:
                st.markdown(f"• {analysis}")

    async def _analyze_query(
        self,
        query: str,
        user_role: str,
        analysis_depth: str,
        focus_areas: List[str],
        enable_crewai: bool,
    ) -> Dict[str, Any]:
        """Analyze a query using the sommelier core."""

        # Configure analysis
        config = {
            "user_role": user_role,
            "depth": analysis_depth,
            "focus_areas": focus_areas,
            "enable_crewai": enable_crewai,
        }

        # Run analysis
        result = await self.sommelier.analyze_with_config(query, config)

        return result

    def _display_results(self, result: Dict[str, Any]):
        """Display analysis results."""

        if result.get("success", False):
            st.success("Analysis completed successfully!")

            # Display strategic recommendations
            recommendations = result.get("strategic_recommendations", [])

            if recommendations:
                st.subheader("🎯 Strategic Recommendations")

                for i, rec in enumerate(recommendations, 1):
                    with st.expander(
                        f"{i}. {rec.get('title', 'Untitled')} ({rec.get('priority', 'MEDIUM')})"
                    ):
                        st.markdown(
                            f"**Description:** {rec.get('description', 'No description')}"
                        )
                        st.markdown(
                            f"**Timeline:** {rec.get('timeline', 'Not specified')}"
                        )
                        st.markdown(f"**Effort:** {rec.get('effort', 'Not specified')}")

            # Display implementation roadmap
            roadmap = result.get("implementation_roadmap", {})

            if roadmap:
                st.subheader("🗺️ Implementation Roadmap")

                for phase_name, phase_info in roadmap.items():
                    with st.expander(f"📋 {phase_name.replace('_', ' ').title()}"):
                        st.markdown(
                            f"**Timeline:** {phase_info.get('timeline', 'Not specified')}"
                        )

                        objectives = phase_info.get("objectives", [])
                        if objectives:
                            st.markdown("**Objectives:**")
                            for obj in objectives:
                                st.markdown(f"• {obj}")

                        deliverables = phase_info.get("deliverables", [])
                        if deliverables:
                            st.markdown("**Deliverables:**")
                            for deliverable in deliverables:
                                st.markdown(f"• {deliverable}")

        else:
            st.error("Analysis failed!")
            st.error(result.get("error", "Unknown error"))


def run_dashboard():
    """Run the Streamlit dashboard."""
    from ..core.somalier import MasterSomalierCore

    sommelier = MasterSomalierCore()
    dashboard = StreamlitDashboard(sommelier)
    dashboard.run()


if __name__ == "__main__":
    run_dashboard()
