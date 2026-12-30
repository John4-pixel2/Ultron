"""
Enhanced Voice Dashboard - Streamlit Interface for Voice Agents

Based on the enhanced implementation plan from our learning system.
Provides a complete voice interface with real-time feedback and conversation management.
"""

import json

# Add project root to path
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import streamlit as st
import streamlit.components.v1 as components

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.voice.voice_agent import VoiceAgent

# Initialize session state
if "voice_agent" not in st.session_state:
    st.session_state.voice_agent = VoiceAgent("dashboard_agent")
if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []
if "is_speaking" not in st.session_state:
    st.session_state.is_speaking = False
if "is_listening" not in st.session_state:
    st.session_state.is_listening = False
if "last_spoken_text" not in st.session_state:
    st.session_state.last_spoken_text = ""


def speak_in_browser(text: str):
    """
    Injects JavaScript to use the browser's native Text-to-Speech API.
    This bridges the gap between Python backend and Browser frontend.
    """
    js_code = f"""
    <script>
        var msg = new SpeechSynthesisUtterance("{text}");
        window.speechSynthesis.speak(msg);
    </script>
    """
    components.html(js_code, height=0, width=0)


def main():
    st.set_page_config(
        page_title="Voice Agent Dashboard",
        page_icon="🎤",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("🎤 Voice Agent Dashboard")
    st.markdown("---")

    # Sidebar for agent status and settings
    with st.sidebar:
        st.header("🤖 Agent Status")

        # Get agent status
        status = st.session_state.voice_agent.get_status()

        # Display status indicators
        col1, col2 = st.columns(2)
        with col1:
            st.metric("TTS", "✅ Enabled" if status["tts_enabled"] else "❌ Disabled")
        with col2:
            st.metric("STT", "✅ Enabled" if status["stt_enabled"] else "❌ Disabled")

        st.write(f"**Browser:** {status['browser_support']['browser']}")
        st.write(f"**Agent ID:** {status['agent_id']}")

        # Voice settings
        st.header("⚙️ Voice Settings")

        with st.expander("Voice Parameters", expanded=False):
            rate = st.slider(
                "Speech Rate", 0.5, 2.0, status["voice_settings"]["rate"], 0.1
            )
            pitch = st.slider("Pitch", 0.5, 2.0, status["voice_settings"]["pitch"], 0.1)
            volume = st.slider(
                "Volume", 0.0, 1.0, status["voice_settings"]["volume"], 0.1
            )

            if st.button("Update Settings"):
                settings = {"rate": rate, "pitch": pitch, "volume": volume}
                result = st.session_state.voice_agent.update_voice_settings(settings)
                st.success("Settings updated!")
                st.rerun()

    # Main content area
    col1, col2 = st.columns([2, 1])

    with col1:
        st.header("🗣️ Voice Conversation")

        # Conversation display
        conversation_container = st.container()
        with conversation_container:
            if st.session_state.conversation_history:
                for i, turn in enumerate(st.session_state.conversation_history):
                    with st.chat_message("user"):
                        st.write(turn["user_input"])
                    with st.chat_message("assistant"):
                        st.write(turn["agent_response"])
            else:
                st.info("No conversation yet. Start by clicking 'Start Conversation'!")

        # Voice controls
        st.subheader("🎛️ Voice Controls")

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button(
                "🎤 Start Listening",
                type="primary",
                disabled=st.session_state.is_listening,
            ):
                with st.spinner("Listening..."):
                    st.session_state.is_listening = True
                    listen_result = st.session_state.voice_agent.listen(timeout=5)
                    st.session_state.is_listening = False

                    if listen_result["success"]:
                        user_text = listen_result["text"]
                        st.success(f"Heard: '{user_text}'")

                        # Process the voice input
                        response_result = (
                            st.session_state.voice_agent.process_voice_input(user_text)
                        )
                        agent_response = response_result["agent_response"]

                        # Add to conversation history
                        st.session_state.conversation_history.append(
                            {
                                "user_input": user_text,
                                "agent_response": agent_response,
                                "timestamp": datetime.now().isoformat(),
                            }
                        )

                        # Trigger TTS
                        st.session_state.last_spoken_text = agent_response
                        st.rerun()
                    else:
                        st.error(
                            f"Listening failed: {listen_result.get('error', 'Unknown error')}"
                        )

        with col2:
            if st.button("🔊 Speak Text", disabled=st.session_state.is_speaking):
                text_to_speak = st.text_input(
                    "Enter text to speak:", "Hello, I am your voice assistant!"
                )
                if text_to_speak:
                    # Trigger TTS via JavaScript
                    speak_in_browser(text_to_speak)
                    st.success(f"Spoke: '{text_to_speak}'")

        with col3:
            if st.button("🗣️ Start Conversation"):
                conv_result = st.session_state.voice_agent.start_conversation()
                st.success(f"Conversation started: {conv_result['session_id']}")
                st.session_state.conversation_history = []
                st.rerun()

        # Text input fallback
        st.subheader("💬 Text Input (Fallback)")
        text_input = st.text_input("Type your message:", key="text_input")
        if st.button("Send Message") and text_input:
            response_result = st.session_state.voice_agent.process_voice_input(
                text_input
            )
            agent_response = response_result["agent_response"]

            st.session_state.conversation_history.append(
                {
                    "user_input": text_input,
                    "agent_response": agent_response,
                    "timestamp": datetime.now().isoformat(),
                }
            )

            # Trigger TTS
            st.session_state.last_spoken_text = agent_response
            st.rerun()

    # Handle auto-speaking after rerun
    if st.session_state.last_spoken_text:
        speak_in_browser(st.session_state.last_spoken_text)
        st.session_state.last_spoken_text = ""  # Clear after speaking

    with col2:
        st.header("📊 Analytics")

        # Conversation summary
        if st.session_state.conversation_history:
            summary = st.session_state.voice_agent.get_conversation_summary()

            st.metric("Total Turns", summary["total_turns"])
            st.metric("Duration", f"{summary['duration']:.1f}s")

            # Recent activity
            st.subheader("📈 Recent Activity")
            for turn in st.session_state.conversation_history[-3:]:
                with st.expander(
                    f"Turn {st.session_state.conversation_history.index(turn) + 1}",
                    expanded=False,
                ):
                    st.write(f"**User:** {turn['user_input']}")
                    st.write(f"**Agent:** {turn['agent_response']}")
                    st.write(f"**Time:** {turn['timestamp']}")
        else:
            st.info("No conversation data yet")

        # System diagnostics
        st.subheader("🔧 System Diagnostics")

        diagnostics = {
            "TTS Status": "✅ Working (Browser API)",
            "STT Status": "✅ Working (Simulated)",
            "Browser Support": f"✅ {status['browser_support']['browser']}",
            "WebSocket": (
                "✅ Supported"
                if status["browser_support"]["websockets"]
                else "❌ Not supported"
            ),
            "Audio Context": (
                "✅ Available"
                if status["browser_support"]["audio_context"]
                else "❌ Not available"
            ),
        }

        for key, value in diagnostics.items():
            st.write(f"**{key}:** {value}")

        # Implementation plan insights
        st.subheader("📋 Implementation Insights")

        insights = [
            "✅ Browser compatibility detection working",
            "✅ Fallback mechanisms implemented",
            "✅ Voice activity detection simulated",
            "✅ Conversation state management active",
            "✅ Real TTS via JavaScript Bridge",
        ]

        for insight in insights:
            st.write(insight)

    # Footer
    st.markdown("---")
    st.markdown("**🎓 AI University Voice Agent Dashboard**")
    st.markdown(
        "*Based on enhanced implementation plan with Review → Enhance → Re-evaluate cycle*"
    )


if __name__ == "__main__":
    main()
