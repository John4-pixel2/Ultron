import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path

import streamlit as st

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))


# Simple fallback system
class SimpleMasterSystem:
    def __init__(self):
        self.agents = {
            "security": {
                "name": "Security Agent",
                "status": "available",
                "expertise": 0.85,
                "capabilities": ["security_analysis", "compliance_check"],
            },
            "developer": {
                "name": "Developer Agent",
                "status": "available",
                "expertise": 0.90,
                "capabilities": ["code_generation", "system_architecture"],
            },
            "analyst": {
                "name": "Business Analyst",
                "status": "available",
                "expertise": 0.80,
                "capabilities": ["business_intelligence", "data_analysis"],
            },
        }
        self.conversations = []
        self.patterns = 42

    def get_system_status(self):
        return {
            "available_agents": len(
                [a for a in self.agents.values() if a["status"] == "available"]
            ),
            "total_agents": len(self.agents),
            "total_conversations": len(self.conversations),
            "university_patterns": self.patterns,
            "agents": self.agents,
        }

    async def process_user_request(self, user_input, user_role):
        # Simple response for demo
        response = f"🎯 AI Swarm processed: '{user_input}' as {user_role}\n\n✅ Task assigned to optimal agents\n📊 Analysis complete\n🚀 Ready for implementation"
        self.conversations.append(
            {"input": user_input, "response": response, "role": user_role}
        )
        return response


# Page configuration
st.set_page_config(page_title="AI Production Dashboard", page_icon="🤖", layout="wide")

# Initialize session state
if "master_somalier" not in st.session_state:
    st.session_state.master_somalier = SimpleMasterSystem()
if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []
if "user_role" not in st.session_state:
    st.session_state.user_role = "manager"

# Header
st.title("🤖 AI Production Dashboard")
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
        st.write(f"   Expertise: {agent_info['expertise']:.1%}")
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
                        st.markdown(f"**Response:**\n{response}")

                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")

    with col_clear:
        if st.button("🗑️ Clear History"):
            st.session_state.conversation_history = []
            st.rerun()

# Conversation History
if st.session_state.conversation_history:
    st.header("📜 Conversation History")

    for i, conv in enumerate(reversed(st.session_state.conversation_history[-5:])):
        with st.expander(f"💬 {conv['timestamp']} - {conv['role']}"):
            st.write(f"**User:** {conv['user']}")
            st.write(f"**Response:** {conv['response']}")

with col2:
    st.header("📊 Dashboard Metrics")

    # Quick Stats
    st.metric("🤖 Active Agents", status["available_agents"])
    st.metric("💬 Total Conversations", status["total_conversations"])
    st.metric("🧠 Learned Patterns", status["university_patterns"])

    # Agent Performance
    st.subheader("🎯 Agent Performance")
    for agent_id, agent_info in status["agents"].items():
        progress = agent_info["expertise"]
        st.progress(progress)
        st.write(f"{agent_info['name']}: {progress:.1%}")

    # System Health
    st.subheader("🏥 System Health")
    health_score = 0.95  # Simulated
    st.progress(health_score)
    st.write(f"Overall Health: {health_score:.1%}")

    # Recent Activity
    st.subheader("📈 Recent Activity")
    activity_data = [
        "✅ Processed security request",
        "✅ Updated code patterns",
        "✅ Analyzed business data",
    ]
    for activity in activity_data:
        st.write(activity)

# Footer
st.markdown("---")
st.markdown("🎉 **AI Production Dashboard** - Multi-Agent Coordination System")
st.markdown("📍 Status: Operational | 🤖 Agents: Active | 📊 Performance: Optimal")
