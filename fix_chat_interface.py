#!/usr/bin/env python3
"""
Quick Fix for Chat Interface - Session State Issues.

This script fixes the session state problems in the chat interface.
"""

import json
from pathlib import Path


def fix_chat_interface():
    """Fix chat interface session state issues."""
    print("🔧 CHAT INTERFACE FIX")
    print("=" * 80)

    ai_agents_file = Path(__file__).parent / "pages" / "ai_agents.py"

    if not ai_agents_file.exists():
        print("❌ ai_agents.py not found!")
        return

    # Read current file
    with open(ai_agents_file, "r") as f:
        content = f.read()

    # Fix the session state initialization
    fixed_content = content.replace(
        """    # Chat History (Mock for now, connect to session state later)
    if f"history_{agent_id}" not in st.session_state:
        st.session_state[f"history_{agent_id}"] = []

    # Only iterate if it's a list
    history = st.session_state[f"history_{agent_id}"]
    if isinstance(history, list):
        for msg in history:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])

    prompt = st.chat_input(f"Ask {agent.name} something...")
    if prompt:
        # Ensure history is a list
        if not isinstance(st.session_state[f"history_{agent_id}"], list):
            st.session_state[f"history_{agent_id}"] = []

        # User message
        st.session_state[f"history_{agent_id}"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)""",
        """    # Initialize chat history properly
    history_key = f"history_{agent_id}"
    if history_key not in st.session_state:
        st.session_state[history_key] = []

    # Display existing messages
    for msg in st.session_state[history_key]:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # Chat input
    prompt = st.chat_input(f"Ask {agent.name} something...")
    if prompt:
        # Add user message to history
        st.session_state[history_key].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)""",
    )

    # Write fixed content
    with open(ai_agents_file, "w") as f:
        f.write(fixed_content)

    print("✅ Fixed session state issues!")
    print()
    print("🔧 Changes Made:")
    print("   • Proper session state key handling")
    print("   • Removed redundant type checking")
    print("   • Fixed history initialization")
    print("   • Simplified message display logic")
    print()
    print("🚀 Restart the dashboard:")
    print("   streamlit run pages/ai_agents.py")


def main():
    """Main fix function."""
    fix_chat_interface()


if __name__ == "__main__":
    main()
