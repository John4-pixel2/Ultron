"""
Dynamic Agent Management Dashboard Page
Allows creation and management of new AI agents
"""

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

# Global Design System Integration
import sys
from pathlib import Path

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


def show_dynamic_agent_manager():
    """Display dynamic agent management interface"""
    st.title("🔧 Dynamic Agent Manager")
    st.markdown("---")

    # Initialize dynamic generator
    try:
        from src.ai_developer_team.dynamic_agent_generator import get_dynamic_generator

        generator = get_dynamic_generator(PROJECT_ROOT)
    except Exception as e:
        st.error(f"Error loading dynamic agent generator: {e}")
        return

    # Tabs for different functions
    tab1, tab2, tab3, tab4 = st.tabs(
        ["🎯 Create Agent", "📋 Templates", "🤖 Generated Agents", "➕ Custom Template"]
    )

    with tab1:
        show_create_agent(generator)

    with tab2:
        show_templates(generator)

    with tab3:
        show_generated_agents(generator)

    with tab4:
        show_custom_template(generator)


def show_create_agent(generator):
    """Show agent creation interface"""
    st.header("🎯 Create New Agent")

    # Get available templates
    templates = generator.list_available_templates()
    template_names = list(templates.keys())

    if not template_names:
        st.warning("No templates available. Please create a template first.")
        return

    col1, col2 = st.columns([2, 1])

    with col1:
        selected_template = st.selectbox(
            "Select Agent Template:",
            options=template_names,
            format_func=lambda x: f"{templates[x].name} - {templates[x].specialization}",
        )

        if selected_template:
            template = templates[selected_template]

            st.subheader(f"📋 Template: {template.name}")
            st.write(f"**Specialization:** {template.specialization}")
            st.write(f"**Capabilities:** {', '.join(template.capabilities)}")
            st.write(f"**Tools:** {', '.join(template.tools)}")

            # Customization options
            st.subheader("🎨 Customization")
            custom_name = st.text_input(
                "Custom Name (optional):",
                value=template.name,
                help="Leave blank to use template name",
            )

            # Capability customization
            st.write("**Customize Capabilities:**")
            custom_caps = []
            for i, cap in enumerate(template.capabilities):
                edited_cap = st.text_input(
                    f"Capability {i+1}:", value=cap, key=f"cap_{i}"
                )
                if edited_cap:
                    custom_caps.append(edited_cap)

            # Add new capability
            new_cap = st.text_input("Add New Capability:")
            if st.button("➕ Add Capability") and new_cap:
                custom_caps.append(new_cap)
                st.rerun()

    with col2:
        st.subheader("🚀 Generate Agent")

        if st.button("🎯 Create Agent", type="primary", use_container_width=True):
            with st.spinner("Generating agent..."):
                result = generator.generate_agent(
                    template_name=selected_template,
                    custom_name=custom_name if custom_name != template.name else None,
                    custom_capabilities=(
                        custom_caps if custom_caps != template.capabilities else None
                    ),
                )

                if result["success"]:
                    st.success("✅ Agent created successfully!")
                    st.json(result["agent_config"])

                    # Show generated file path
                    st.info(f"📁 Agent file: {result['agent_file']}")
                else:
                    st.error(f"❌ Failed to create agent: {result['error']}")

        st.subheader("📊 Quick Stats")
        generated_agents = generator.list_generated_agents()
        st.metric("Total Templates", len(templates))
        st.metric("Generated Agents", len(generated_agents))


def show_templates(generator):
    """Show available templates"""
    st.header("📋 Available Templates")

    templates = generator.list_available_templates()

    if not templates:
        st.warning("No templates available.")
        return

    for template_name, template in templates.items():
        with st.expander(f"🎯 {template.name} - {template.specialization}"):
            col1, col2 = st.columns(2)

            with col1:
                st.write("**Role:**", template.role)
                st.write("**Specialization:**", template.specialization)
                st.write("**Priority:**", template.priority)

            with col2:
                st.write("**Capabilities:**")
                for cap in template.capabilities:
                    st.write(f"• {cap}")

                st.write("**Tools:**")
                for tool in template.tools:
                    st.write(f"• {tool}")

            # System prompt preview
            with st.expander("📝 System Prompt Preview"):
                st.text_area(
                    "", value=template.system_prompt, height=150, disabled=True
                )


def show_generated_agents(generator):
    """Show generated agents"""
    st.header("🤖 Generated Agents")

    agents = generator.list_generated_agents()

    if not agents:
        st.info(
            "No agents generated yet. Go to 'Create Agent' tab to generate your first agent."
        )
        return

    for agent in agents:
        with st.expander(f"🤖 {agent['name']} ({agent['role']}) - {agent['status']}"):
            col1, col2 = st.columns([3, 1])

            with col1:
                st.write("**Agent ID:**", agent["id"])
                st.write("**Template Used:**", agent["template_used"])
                st.write("**Created:**", agent["created_at"])
                st.write("**Specialization:**", agent["specialization"])

                st.write("**Capabilities:**")
                for cap in agent["capabilities"]:
                    st.write(f"• {cap}")

            with col2:
                st.metric("Status", agent["status"].title())
                st.metric("Priority", agent["priority"])

                if st.button(f"🗑️ Delete", key=f"delete_{agent['id']}"):
                    # Note: Implement deletion logic
                    st.warning("Deletion not implemented yet")


def show_custom_template(generator):
    """Show custom template creation"""
    st.header("➕ Create Custom Template")

    with st.form("custom_template_form"):
        st.subheader("📝 Template Information")

        template_key = st.text_input(
            "Template Key (unique identifier):", help="e.g., 'custom_specialist'"
        )
        name = st.text_input("Agent Name:", help="e.g., 'Custom Specialist'")
        role = st.text_input("Agent Role:", help="e.g., 'custom_specialist'")
        specialization = st.text_input(
            "Specialization:", help="e.g., 'Custom Development'"
        )

        st.subheader("🛠️ Capabilities")
        capabilities_text = st.text_area(
            "Capabilities (one per line):",
            help="Enter each capability on a new line",
            height=100,
        )

        st.subheader("🔧 Tools")
        tools_text = st.text_area(
            "Tools (one per line):", help="Enter each tool on a new line", height=100
        )

        st.subheader("📋 System Prompt")
        system_prompt = st.text_area(
            "System Prompt:", height=200, help="Detailed instructions for the AI agent"
        )

        priority = st.slider("Priority:", min_value=1, max_value=10, value=5)

        submitted = st.form_submit_button("🎯 Create Template", type="primary")

        if submitted:
            if not all(
                [
                    template_key,
                    name,
                    role,
                    specialization,
                    capabilities_text,
                    tools_text,
                    system_prompt,
                ]
            ):
                st.error("Please fill in all fields.")
            else:
                try:
                    from src.ai_developer_team.dynamic_agent_generator import (
                        AgentTemplate,
                    )

                    capabilities = [
                        cap.strip()
                        for cap in capabilities_text.split("\n")
                        if cap.strip()
                    ]
                    tools = [
                        tool.strip() for tool in tools_text.split("\n") if tool.strip()
                    ]

                    template = AgentTemplate(
                        name=name,
                        role=role,
                        capabilities=capabilities,
                        system_prompt=system_prompt,
                        specialization=specialization,
                        tools=tools,
                        priority=priority,
                    )

                    if generator.create_custom_template(template_key, template):
                        st.success("✅ Custom template created successfully!")
                        st.rerun()
                    else:
                        st.error("❌ Failed to create template.")

                except Exception as e:
                    st.error(f"❌ Error creating template: {e}")


if __name__ == "__main__":
    show_dynamic_agent_manager()
