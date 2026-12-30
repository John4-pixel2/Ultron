import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path

import streamlit as st

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from master_somalier_system import MasterSomalierSystem, UserRole

# Page configuration
st.set_page_config(
    page_title="Master Somalier - AI Swarm Assistant", page_icon="🤖", layout="wide"
)

# Initialize session state
if "master_somalier" not in st.session_state:
    st.session_state.master_somalier = MasterSomalierSystem(Path("."))
if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []
if "user_role" not in st.session_state:
    st.session_state.user_role = "manager"

# Header
st.title("🤖 Master Somalier System")
st.markdown("### Multi-Layer Agentic Framework with Swarm Intelligence")
st.markdown(
    "Tell me what you want in natural language - I'll coordinate the AI swarm to deliver results."
)

# Sidebar
with st.sidebar:
    st.header("🎛️ System Control")

    # User Role Selection
    st.subheader("Your Role")
    user_role = st.selectbox(
        "Select your role:",
        [
            "manager",
            "developer",
            "security_analyst",
            "business_analyst",
            "system_admin",
            "executive",
        ],
        index=0,
    )
    st.session_state.user_role = user_role

    # System Status
    st.subheader("📊 System Status")
    status = st.session_state.master_somalier.get_system_status()

    st.metric("Active Agents", f"{status['available_agents']}/{status['total_agents']}")
    st.metric("Conversations", status["total_conversations"])
    st.metric("Learned Patterns", status["university_patterns"])

    # Agent Status
    st.subheader("🤖 Agent Status")
    for agent_id, agent_info in status["agents"].items():
        status_emoji = "✅" if agent_info["status"] == "available" else "⏳"
        st.write(f"{status_emoji} {agent_info['name']}")
        st.write(f"   Expertise: {agent_info['expertise_level']:.1%}")
        st.write(
            f"   Capabilities: {', '.join([cap[:8] for cap in agent_info['capabilities']])}"
        )
        st.write("---")

# Main Interface
col1, col2 = st.columns([3, 1])

with col1:
    st.header("💬 Conversation")

    # User Input
    user_input = st.text_area(
        "Tell me what you want:",
        placeholder="Example: 'I need to implement a secure payment system with compliance checks'",
        height=100,
    )

    col_submit, col_clear = st.columns([1, 1])

    with col_submit:
        if st.button("🚀 Process with AI Swarm", type="primary"):
            if user_input.strip():
                with st.spinner("🧠 AI Swarm is analyzing your request..."):
                    try:
                        # Process request
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        response = loop.run_until_complete(
                            st.session_state.master_somalier.process_user_request(
                                user_input, st.session_state.user_role
                            )
                        )
                        loop.close()

                        # Add to conversation history
                        st.session_state.conversation_history.append(
                            {
                                "user": user_input,
                                "role": st.session_state.user_role,
                                "response": response,
                                "timestamp": datetime.now().strftime("%H:%M:%S"),
                            }
                        )

                        st.success("🎯 Swarm Analysis Complete!")

                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
            else:
                st.warning("Please enter your request")

    with col_clear:
        if st.button("🗑️ Clear Conversation"):
            st.session_state.conversation_history = []
            st.rerun()

    # Display Conversation History
    if st.session_state.conversation_history:
        st.subheader("📜 Conversation History")

        for i, conv in enumerate(
            reversed(st.session_state.conversation_history[-5:])
        ):  # Show last 5
            with st.expander(f"💬 {conv['timestamp']} - {conv['role'].title()}"):
                st.write(f"**You ({conv['role']}):** {conv['user']}")

                response = conv["response"]
                st.write(f"**Swarm Response (Confidence: {response.confidence:.1%}):**")
                st.write(response.response)

                if response.action_items:
                    st.write("**📋 Action Items:**")
                    for item in response.action_items:
                        st.write(f"• {item['action']} ({item['priority']} priority)")

                if response.alternatives:
                    st.write("**💡 Alternatives:**")
                    for alt in response.alternatives:
                        st.write(f"• {alt}")

                st.write(
                    f"**🤖 Contributing Agents:** {', '.join(response.contributing_agents)}"
                )

with col2:
    st.header("🎯 Quick Examples")

    examples = [
        {
            "role": "manager",
            "request": "I need a dashboard for team performance metrics",
            "complexity": "Moderate",
        },
        {
            "role": "developer",
            "request": "Implement a secure API with authentication",
            "complexity": "Complex",
        },
        {
            "role": "security_analyst",
            "request": "Analyze security vulnerabilities in our system",
            "complexity": "Critical",
        },
        {
            "role": "business_analyst",
            "request": "Create a market analysis report for Q4",
            "complexity": "Moderate",
        },
    ]

    for example in examples:
        with st.expander(f"📝 {example['role'].title()} Example"):
            st.write(f"**Request:** {example['request']}")
            st.write(f"**Complexity:** {example['complexity']}")

            if st.button(f"Use Example", key=f"example_{example['role']}"):
                st.session_state.user_role = example["role"]
                st.rerun()

    st.header("🧠 Swarm Intelligence")
    st.info(
        """
    **How it works:**
    1. 🎯 Your request is analyzed
    2. 🤖 Best agents are selected
    3. 🧠 Swarm collaborates on solution
    4. 📊 Response is synthesized
    5. 📚 System learns from interaction
    """
    )

    st.header("📚 Mocking University")
    st.info(
        """
    **Learning System:**
    - Patterns are stored from successful tasks
    - Agents learn from each interaction
    - Response quality improves over time
    - Contextual recommendations improve
    """
    )

# Bottom Section - System Details
st.header("🔧 System Architecture")

col_arch, col_agents, col_learning = st.columns(3)

with col_arch:
    st.subheader("🏗️ Architecture")
    st.markdown(
        """
    **Multi-Layer Framework:**
    - Natural Language Interface
    - Task Analysis Engine
    - Agent Selection Algorithm
    - Swarm Orchestration
    - Response Synthesis
    """
    )

with col_agents:
    st.subheader("🤖 Agent Capabilities")
    st.markdown(
        """
    **Specialized Agents:**
    - Code Master (Development)
    - Security Guardian (Security)
    - Business Strategist (Business)
    - Data Scientist (Analytics)
    - System Architect (Architecture)
    """
    )

with col_learning:
    st.subheader("🎓 Learning System")
    st.markdown(
        """
    **Mocking University:**
    - Pattern Recognition
    - Behavior Learning
    - Success Rate Tracking
    - Knowledge Base Growth
    """
    )

# Footer
st.markdown("---")
st.markdown("🤖 Master Somalier System - Your Personal AI Swarm Assistant")
st.markdown("Built with Multi-Layer Agentic Framework and Swarm Intelligence")
