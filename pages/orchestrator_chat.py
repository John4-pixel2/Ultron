"""
Orchestrator Chat Interface - Direct communication with the AI Orchestrator
"""

import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path

import streamlit as st

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Load environment variables
from dotenv import load_dotenv

load_dotenv(PROJECT_ROOT / ".env.development")
load_dotenv(PROJECT_ROOT / ".env")


def show_orchestrator_chat():
    """Display the Orchestrator chat interface"""
    st.title("🎭 AI Orchestrator Chat")
    st.markdown("---")

    # Initialize orchestrator
    try:
        from src.ai_developer_team.orchestrator_agent import get_orchestrator

        orchestrator = get_orchestrator(PROJECT_ROOT)
    except Exception as e:
        st.error(f"Error loading Orchestrator: {e}")
        return

    # Sidebar with project insights
    with st.sidebar:
        st.header("🧠 Orchestrator Insights")

        # Get memory insights
        try:
            insights = orchestrator.get_memory_insights()

            st.metric("Total Interactions", insights["total_user_interactions"])
            st.metric("Learning Patterns", insights["learning_patterns_count"])
            st.metric("Memory Size", f"{insights['memory_size'] / 1024:.1f} KB")

            st.subheader("🏆 Top Agents")
            for agent in insights["agent_activity"][:5]:
                st.write(f"• {agent['agent']}: {agent['actions']} actions")

            st.subheader("✅ Success Patterns")
            for pattern in insights["success_patterns"][:3]:
                st.write(f"• {pattern['action']}: {pattern['count']} times")

        except Exception as e:
            st.error(f"Error loading insights: {e}")

    # Main chat interface
    col1, col2 = st.columns([3, 1])

    with col1:
        st.subheader("💬 Chat with Orchestrator")

        # Chat history
        if "orchestrator_messages" not in st.session_state:
            st.session_state.orchestrator_messages = []

        # Display chat history
        chat_container = st.container()
        with chat_container:
            for message in st.session_state.orchestrator_messages:
                if message["role"] == "user":
                    st.chat_message("user").write(message["content"])
                else:
                    st.chat_message("assistant").write(message["content"])
                    if "project_summary" in message:
                        with st.expander("📊 Project Summary"):
                            st.json(message["project_summary"])

        # User input
        user_input = st.chat_input(
            "Ask me anything about the project, agents, or coordination..."
        )

        if user_input:
            # Add user message
            st.session_state.orchestrator_messages.append(
                {
                    "role": "user",
                    "content": user_input,
                    "timestamp": datetime.now().isoformat(),
                }
            )

            # Get orchestrator response
            with st.spinner("🤔 Orchestrator is thinking..."):
                try:
                    response = asyncio.run(orchestrator.chat_with_user(user_input))

                    if response["success"]:
                        # Add assistant response
                        st.session_state.orchestrator_messages.append(
                            {
                                "role": "assistant",
                                "content": response["response"],
                                "timestamp": response["timestamp"],
                                "project_summary": response.get("project_summary"),
                            }
                        )

                        # Update display
                        st.rerun()
                    else:
                        st.error(f"Error: {response['error']}")

                except Exception as e:
                    st.error(f"Chat error: {e}")

    with col2:
        st.subheader("🎯 Quick Actions")

        # Quick questions
        if st.button("📊 Project Status", use_container_width=True):
            quick_question = (
                "What's the current project status and what should I focus on next?"
            )
            st.session_state.orchestrator_messages.append(
                {
                    "role": "user",
                    "content": quick_question,
                    "timestamp": datetime.now().isoformat(),
                }
            )
            st.rerun()

        if st.button("🤖 Agent Status", use_container_width=True):
            quick_question = (
                "How are all the agents performing and who needs attention?"
            )
            st.session_state.orchestrator_messages.append(
                {
                    "role": "user",
                    "content": quick_question,
                    "timestamp": datetime.now().isoformat(),
                }
            )
            st.rerun()

        if st.button("🔥 Priority Tasks", use_container_width=True):
            quick_question = (
                "What are the most important tasks I should work on right now?"
            )
            st.session_state.orchestrator_messages.append(
                {
                    "role": "user",
                    "content": quick_question,
                    "timestamp": datetime.now().isoformat(),
                }
            )
            st.rerun()

        if st.button("📈 Progress Report", use_container_width=True):
            quick_question = "Give me a detailed progress report of everything accomplished recently."
            st.session_state.orchestrator_messages.append(
                {
                    "role": "user",
                    "content": quick_question,
                    "timestamp": datetime.now().isoformat(),
                }
            )
            st.rerun()

        st.subheader("🧠 Learning")

        # Show learning insights
        try:
            summary = orchestrator.get_project_summary(24)

            if summary["learning_patterns"]:
                st.write("**Recent Learning:**")
                for pattern in summary["learning_patterns"][:3]:
                    st.write(f"• {pattern['type']}")
                    st.caption(f"Confidence: {pattern['confidence']:.1f}")

            if summary["recent_activity"]:
                st.write("**Recent Activity:**")
                for activity in summary["recent_activity"][:3]:
                    st.write(f"• {activity['agent']}: {activity['action']}")

        except Exception as e:
            st.write("No learning data available yet.")

    # Bottom section with detailed controls
    st.markdown("---")
    st.subheader("🔧 Advanced Controls")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("🗑️ Clear Chat History"):
            st.session_state.orchestrator_messages = []
            st.rerun()

    with col2:
        if st.button("📥 Export Memory"):
            try:
                insights = orchestrator.get_memory_insights()
                st.download_button(
                    label="Download Memory Insights",
                    data=json.dumps(insights, indent=2),
                    file_name=f"orchestrator_memory_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json",
                )
            except Exception as e:
                st.error(f"Error exporting memory: {e}")

    with col3:
        if st.button("🔄 Refresh Insights"):
            st.rerun()


def show_orchestrator_capabilities():
    """Display detailed orchestrator capabilities"""
    st.header("🎭 Orchestrator Capabilities")

    capabilities = [
        {
            "capability": "🧠 Memory & Learning",
            "description": "Remembers all interactions, learns from patterns, builds knowledge over time",
            "features": [
                "SQLite database memory",
                "Pattern recognition",
                "User preference learning",
                "Context retention",
            ],
        },
        {
            "capability": "📊 Project Tracking",
            "description": "Keeps comprehensive track of all project activities and agent performance",
            "features": [
                "Real-time status updates",
                "Agent activity monitoring",
                "Progress tracking",
                "Success pattern analysis",
            ],
        },
        {
            "capability": "🤝 Agent Coordination",
            "description": "Coordinates between all agents for complex multi-agent tasks",
            "features": [
                "Task delegation",
                "Agent selection",
                "Workflow orchestration",
                "Conflict resolution",
            ],
        },
        {
            "capability": "💬 Intelligent Chat",
            "description": "Provides contextual, intelligent responses based on accumulated knowledge",
            "features": [
                "Context-aware responses",
                "Project insights",
                "Recommendations",
                "Status updates",
            ],
        },
        {
            "capability": "🎯 Personal Assistant",
            "description": "Acts as your personal project assistant and coordinator",
            "features": [
                "Priority management",
                "Next step recommendations",
                "Progress summaries",
                "Issue detection",
            ],
        },
    ]

    for cap in capabilities:
        with st.expander(f"{cap['capability']}"):
            st.write(cap["description"])
            st.write("**Features:**")
            for feature in cap["features"]:
                st.write(f"• {feature}")


if __name__ == "__main__":
    show_orchestrator_chat()
    show_orchestrator_capabilities()
