import asyncio
from pathlib import Path

import streamlit as st

from master_somalier_system import MasterSomalierSystem, SwarmResponse


# Initialize the MasterSomalierSystem
# Ensure this is initialized only once using Streamlit's caching
@st.cache_resource
def get_somalier_system():
    project_root = Path(__file__).parent
    return MasterSomalierSystem(project_root)


system = get_somalier_system()


def display_swarm_response(response: SwarmResponse):
    """Renders the SwarmResponse in a professional format."""
    st.markdown(
        f"### 🎯 Swarm Analysis Complete (Confidence: {response.confidence:.1%})"
    )

    with st.container():
        st.info(response.response)

        # Display Action Items
        if response.action_items:
            st.markdown("#### 📋 Recommended Actions")
            for item in response.action_items:
                st.markdown(
                    f"- **{item['action']}** (Priority: {item['priority']}, Agent: {item['responsible_agent']})"
                )

        # Display Metadata and Reasoning
        with st.expander("Show Reasoning and Metadata"):
            st.markdown("##### 🧠 Reasoning Chain")
            for step in response.reasoning_chain:
                st.text(f"• {step}")

            st.markdown("##### 🤖 Contributing Agents")
            st.text(", ".join(response.contributing_agents))

            st.markdown("##### 🔗 Source URL")
            st.text(response.metadata.get("source_urls", "N/A"))


def main():
    """Main function to run the Streamlit dashboard."""
    st.set_page_config(page_title="Master Somalier Dashboard", layout="wide")

    st.title("🤖 Master Somalier - Strategic Intelligence Framework")
    st.markdown(
        "Your single entry point to the AI swarm. Ask anything, including requests with URLs for analysis."
    )

    # --- System Status Sidebar ---
    with st.sidebar:
        st.header("System Health")
        try:
            status = system.get_system_status()
            st.success(
                f"**{status['available_agents']} / {status['total_agents']} Agents Online**"
            )

            with st.expander("Agent Details"):
                for agent_id, agent_data in status["agents"].items():
                    st.markdown(f"**{agent_data['name']}** (`{agent_id}`)")
                    st.caption(
                        f"Status: {agent_data['status']} | Expertise: {agent_data['expertise_level']:.0%}"
                    )
        except Exception as e:
            st.error(f"Failed to get system status: {e}")

    # --- Main Interaction Area ---
    user_request = st.text_area(
        "What is your strategic request?",
        height=150,
        placeholder="e.g., 'Create a project plan for a new feature' or 'Analyze the content of https://example.com'",
    )

    if st.button("Engage the Swarm", use_container_width=True):
        if user_request:
            with st.spinner("🧠 The AI Swarm is reasoning... Please wait."):
                try:
                    # Run the async function in the Streamlit event loop
                    response = asyncio.run(system.process_user_request(user_request))
                    display_swarm_response(response)
                except Exception as e:
                    st.error(f"An error occurred while processing your request: {e}")
        else:
            st.warning("Please enter a request.")


if __name__ == "__main__":
    main()
