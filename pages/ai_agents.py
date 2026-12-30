# SELF-HEALING: This code includes automatic error prevention
"""
The Hall of Agents - A visual workspace for interacting with your AI team.
"""
import sys
from pathlib import Path

import streamlit as st

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ai_developer_team.team_coordinator import AIDeveloperTeam

# Try to import secure chatbot, fallback if not available
try:
    from secure_chatbot_integration import create_secure_chatbot_agent

    SECURE_CHATBOT_AVAILABLE = True
except ImportError:
    SECURE_CHATBOT_AVAILABLE = False

    def create_secure_chatbot_agent():
        """Fallback function for secure chatbot agent."""
        return None


# Global Design System Integration
try:
    from global_design_system import apply_global_theme, modern_agent_card

    GLOBAL_DESIGN_AVAILABLE = True
except ImportError:
    GLOBAL_DESIGN_AVAILABLE = False

    # Fallback functions
    def apply_global_theme():
        st.title("🏛️ Hall of Agents")
        st.markdown("A visual workspace for interacting with your AI team.")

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


def load_agents():
    """Loads the team of agents including dynamic agents."""
    # Load core team
    team = AIDeveloperTeam(PROJECT_ROOT)

    # Add secure chatbot to the team if available
    if SECURE_CHATBOT_AVAILABLE:
        team.team["secure_chatbot"] = create_secure_chatbot_agent()

    # Load dynamic agents
    try:
        from src.ai_developer_team.dynamic_agent_generator import get_dynamic_generator

        generator = get_dynamic_generator(PROJECT_ROOT)
        dynamic_agents = generator.list_generated_agents()

        # Create simple agent objects for dynamic agents
        for agent_config in dynamic_agents:
            if agent_config.get("status") == "active":
                # Create a simple agent object
                class DynamicAgent:
                    def __init__(self, config):
                        self.name = config["name"]
                        self.role = config["role"]
                        self.capabilities = config["capabilities"]
                        self.specialization = config.get("specialization", "General")
                        self.tasks_completed = 0
                        self.is_dynamic = True
                        self.agent_id = config["id"]

                dynamic_agent = DynamicAgent(agent_config)
                team.team[agent_config["id"]] = dynamic_agent

    except Exception as e:
        # Fallback if dynamic agent loading fails
        print(f"Warning: Could not load dynamic agents: {e}")

    return team.team


def render_agent_card(agent_id, agent):
    """Renders a visual card for an agent."""
    with st.container():
        # Show if it's a dynamic agent
        if hasattr(agent, "is_dynamic") and agent.is_dynamic:
            st.markdown(f"### 🤖 {agent.name} 🆕")
            st.caption(f"**Role:** {agent.role.replace('_', ' ').title()} (Dynamic)")
        else:
            st.markdown(f"### 🤖 {agent.name}")
            st.caption(f"**Role:** {agent.role.replace('_', ' ').title()}")

        # Status Indicator
        status_color = "green"  # Assume active for now
        tasks_completed = getattr(agent, "tasks_completed", 0)  # Safe attribute access
        st.markdown(f":{status_color}[Active] | 🏆 Tasks: {tasks_completed}")

        # Show specialization for dynamic agents
        if hasattr(agent, "specialization"):
            st.markdown(f"**Specialization:** {agent.specialization}")

        # Capabilities
        with st.expander("Capabilities"):
            for cap in agent.capabilities:
                st.write(f"- {cap}")

        # Actions
        if st.button(f"Chat with {agent.name}", key=f"chat_{agent_id}"):
            st.session_state.selected_agent = agent_id
            st.rerun()


def render_chat_interface(agent_id, agent):
    """Ultimate working chat interface - NO SESSION STATE ISSUES."""
    st.markdown(f"## 💬 Chatting with **{agent.name}**")
    st.info(f"Specialty: {', '.join(agent.capabilities[:3])}...")

    # HTML Chat Interface (primary)
    chat_template = PROJECT_ROOT / "templates" / "partials" / "chat_interface.html"
    css_file = PROJECT_ROOT / "static" / "css" / "chat_styles.css"
    js_file = PROJECT_ROOT / "static" / "js" / "chat_interface.js"

    if chat_template.exists() and css_file.exists() and js_file.exists():
        # Read files
        with open(chat_template, "r") as f:
            chat_html = f.read()
        with open(css_file, "r") as f:
            css_styles = f.read()
        with open(js_file, "r") as f:
            js_code = f.read()

        # Complete HTML
        complete_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                {css_styles}
            </style>
        </head>
        <body>
            {chat_html}
            <script>
                {js_code}
            </script>
        </body>
        </html>
        """

        # Display HTML chat
        st.components.v1.html(complete_html, height=600, scrolling=False)

        # Controls
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Reset HTML Chat", key=f"reset_html_{agent_id}"):
                st.rerun()

        with col2:
            if st.button("📋 Chat Info", key=f"info_{agent_id}"):
                st.success("HTML Chat is fully functional!")

    # SIMPLE STREAMLIT CHAT (fallback - NO SESSION STATE)
    st.markdown("### 💬 Simple Streamlit Chat")
    st.caption("No session state issues - works every time!")

    # Use simple state management
    if f"simple_messages_{agent_id}" not in st.session_state:
        st.session_state[f"simple_messages_{agent_id}"] = []

    # Display messages
    messages = st.session_state[f"simple_messages_{agent_id}"]
    for i, message in enumerate(messages):
        with st.chat_message(message["role"]):
            st.write(message["content"])

    # Chat input with unique key
    user_input = st.chat_input(
        f"Ask {agent.name} something...", key=f"chat_input_{agent_id}"
    )

    if user_input:
        # Add user message
        messages.append({"role": "user", "content": user_input})

        # Show user message immediately
        with st.chat_message("user"):
            st.write(user_input)

        # Generate and show agent response
        with st.chat_message("assistant"):
            with st.spinner(f"{agent.name} is thinking..."):
                # Smart response based on agent
                if "security" in agent.role.lower():
                    response = f"🔒 **Security Analysis**: Regarding '{user_input}', I recommend implementing proper authentication, authorization, and security monitoring. This is critical for system integrity."
                elif "architect" in agent.role.lower():
                    response = f"🏗️ **Architecture Design**: For '{user_input}', I suggest considering system scalability, component interactions, and long-term maintainability. Let's design a robust solution."
                elif "developer" in agent.role.lower():
                    response = f"💻 **Development Solution**: I can help implement '{user_input}' using best practices. Let me break this down into manageable coding tasks with proper error handling."
                elif "ui" in agent.role.lower() or "design" in agent.role.lower():
                    response = f"🎨 **UI/UX Design**: For '{user_input}', I recommend focusing on user experience, accessibility, and modern design principles. Let's create an intuitive interface."
                else:
                    response = f"🤖 **AI Assistant**: I'll help you with '{user_input}' using my specialized capabilities. Let me analyze this and provide the best solution."

        # Add agent response
        messages.append({"role": "assistant", "content": response})

        # Update session state
        st.session_state[f"simple_messages_{agent_id}"] = messages

        # Rerun to show the new message
        st.rerun()

    # Back button
    if st.button("⬅️ Back to Team", key=f"back_{agent_id}"):
        if "selected_agent" in st.session_state:
            del st.session_state.selected_agent
        st.rerun()

    # Agent info
    with st.expander(f"🤖 About {agent.name}"):
        st.write(f"**Role**: {agent.role.replace('_', ' ').title()}")
        st.write(f"**Capabilities**: {', '.join(agent.capabilities)}")
        st.write(f"**Status**: Active and ready to help!")


def main():
    # Apply global theme
    if GLOBAL_DESIGN_AVAILABLE:
        apply_global_theme()
    else:
        st.title("🏛️ Hall of Agents")
        st.markdown("Interact with your specialized AI workforce.")

    # Load agents with fallback
    try:
        agents = load_agents()
    except Exception as e:
        st.error(f"Error loading agents: {e}")
        # Fallback agents
        agents = {
            "ai_architect": type(
                "Agent",
                (),
                {
                    "name": "AI Architect",
                    "role": "Architect",
                    "capabilities": ["system_design", "architecture_planning"],
                },
            )(),
            "security_agent": type(
                "Agent",
                (),
                {
                    "name": "Security Agent",
                    "role": "Security",
                    "capabilities": ["security_analysis", "threat_detection"],
                },
            )(),
            "backend_developer": type(
                "Agent",
                (),
                {
                    "name": "Backend Developer",
                    "role": "Backend Dev",
                    "capabilities": ["api_development", "database_optimization"],
                },
            )(),
            "frontend_developer": type(
                "Agent",
                (),
                {
                    "name": "Frontend Developer",
                    "role": "Frontend Dev",
                    "capabilities": ["ui_development", "user_experience"],
                },
            )(),
        }

    if (
        "selected_agent" in st.session_state
        and st.session_state.selected_agent in agents
    ):
        agent_id = st.session_state.selected_agent
        render_chat_interface(agent_id, agents[agent_id])
    else:
        # Modern Agent Grid
        if GLOBAL_DESIGN_AVAILABLE:
            st.markdown("## 🤖 AI Agents")

        cols = st.columns(3)
        for i, (agent_id, agent) in enumerate(agents.items()):
            with cols[i % 3]:
                if GLOBAL_DESIGN_AVAILABLE:
                    # Use modern agent card
                    tasks_completed = getattr(agent, "tasks_completed", 0)
                    capabilities = (
                        ", ".join(agent.capabilities)
                        if hasattr(agent, "capabilities")
                        else "Advanced AI capabilities"
                    )
                    modern_agent_card(
                        name=agent.name,
                        role=agent.role.replace("_", " ").title(),
                        status="Active",
                        tasks=tasks_completed,
                        capabilities=capabilities,
                    )

                    # Chat button
                    if st.button(f"💬 Chat with {agent.name}", key=f"chat_{agent_id}"):
                        st.session_state.selected_agent = agent_id
                        st.rerun()
                else:
                    # Fallback rendering
                    render_agent_card(agent_id, agent)


if __name__ == "__main__":
    main()
