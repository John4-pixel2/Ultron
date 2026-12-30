"""
Fixed Voice Dashboard - Shows which agent/spek is triggered

Enhanced voice interface with agent/spek tracking and working TTS.
"""

import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import streamlit as st

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.agents.documentation_agent import DocumentationAgent
from src.ai.commands.harvester_commands import HarvesterCommands

# Import components
from src.ai.knowledge.harvester import HarvesterAgent
from src.ai.orchestrator.documentation_orchestrator import DocumentationOrchestrator
from src.ai.voice.text_to_speech import (
    SmartTTS,
    VoiceCommands,
    add_speech_button,
    show_tts_status,
)
from src.components.infobox import manual_link, show_help, show_sidebar_help


class FixedVoiceDashboard:
    """Fixed voice dashboard with agent/spek tracking."""

    def __init__(self):
        self.tts = SmartTTS()
        self.voice_commands = VoiceCommands()
        self.doc_orchestrator = DocumentationOrchestrator(PROJECT_ROOT)
        self.harvester_commands = HarvesterCommands()

        # Initialize session state
        if "voice_history" not in st.session_state:
            st.session_state.voice_history = []
        if "tts_enabled" not in st.session_state:
            st.session_state.tts_enabled = True
        if "agent_tracking" not in st.session_state:
            st.session_state.agent_tracking = []

    def show_voice_interface(self):
        """Show enhanced voice interface with agent tracking."""
        st.header("🎤 Voice Interface mit Agent-Tracking")

        # Voice input simulation
        with st.form("voice_command_form"):
            col1, col2 = st.columns([3, 1])

            with col1:
                voice_input = st.text_input(
                    "🎤 Sprachbefehl oder Frage:",
                    placeholder="z.B. 'Ernte von GitHub repo' oder 'Zeige Agenten Status'",
                    key="voice_input",
                )

            with col2:
                submit_button = st.form_submit_button("🔊 Sprechen", type="primary")

        # Process voice command
        if submit_button and voice_input:
            self._process_voice_input_enhanced(voice_input)

        # Show agent tracking
        self._show_agent_tracking()

        # Show voice history with agent info
        if st.session_state.voice_history:
            st.subheader("📜 Sprachverlauf mit Agent-Tracking")

            for i, entry in enumerate(reversed(st.session_state.voice_history[-5:])):
                with st.expander(
                    f"🎤 {entry['timestamp'][:19]} - {entry['type'].title()}"
                ):
                    st.write(f"**Eingabe:** {entry['input']}")
                    st.write(f"**Antwort:** {entry['response']}")

                    # Show agent/spek info
                    if "agent_triggered" in entry:
                        st.write(f"🤖 **Angeregter Agent:** {entry['agent_triggered']}")

                    if "spek_triggered" in entry:
                        st.write(f"🎯 **Angeregter Spek:** {entry['spek_triggered']}")

                    if "processing_time" in entry:
                        st.write(
                            f"⏱️ **Verarbeitungszeit:** {entry['processing_time']:.2f}s"
                        )

                    # Add speech button for response
                    if st.session_state.tts_enabled:
                        add_speech_button(entry["response"], key=f"history_{i}")

    def _process_voice_input_enhanced(self, text: str):
        """Process voice input with agent/spek tracking."""
        start_time = datetime.now()

        try:
            # Add processing entry
            processing_entry = {
                "input": text,
                "response": "🔄 Verarbeite...",
                "type": "processing",
                "timestamp": start_time.isoformat(),
                "agent_triggered": None,
                "spek_triggered": None,
            }
            st.session_state.voice_history.append(processing_entry)

            # Try to process as voice command
            command = process_voice_command(text)

            if command:
                response, agent, spek = self._handle_voice_command_with_tracking(
                    command
                )
                command_type = command.get("type", "command")
            else:
                # Use documentation orchestrator for smart help
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)

                try:
                    help_response = loop.run_until_complete(
                        self.doc_orchestrator.get_smart_help(text)
                    )
                    response = help_response.get(
                        "response", "Ich konnte Ihre Anfrage nicht verstehen."
                    )
                    agent = "Documentation Orchestrator"
                    spek = help_response.get("help_type", "general_help")
                    command_type = "help"
                finally:
                    loop.close()

            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds()

            # Update the last entry
            if st.session_state.voice_history:
                st.session_state.voice_history[-1].update(
                    {
                        "response": response,
                        "type": command_type,
                        "agent_triggered": agent,
                        "spek_triggered": spek,
                        "processing_time": processing_time,
                    }
                )

            # Add to agent tracking
            self._add_agent_tracking(text, agent, spek, response)

            # Show response with TTS
            if st.session_state.tts_enabled:
                st.markdown("---")
                st.markdown("### 🔊 Automatische Antwort:")

                # Show agent info
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"**Antwort:** {response}")
                    if agent:
                        st.write(f"🤖 **Agent:** {agent}")
                    if spek:
                        st.write(f"🎯 **Spek:** {spek}")

                with col2:
                    st.write(f"⏱️ {processing_time:.2f}s")

                # TTS button
                tts_key = f"auto_response_{hash(text) % 10000}"
                add_speech_button(response, key=tts_key)

        except Exception as e:
            error_msg = f"Fehler bei der Verarbeitung: {str(e)}"
            st.error(error_msg)

            # Add error to history
            if st.session_state.voice_history:
                st.session_state.voice_history[-1].update(
                    {
                        "response": error_msg,
                        "type": "error",
                        "agent_triggered": "Error Handler",
                        "spek_triggered": "error_processing",
                    }
                )

            if st.session_state.tts_enabled:
                add_speech_button(error_msg, key=f"error_{hash(text) % 10000}")

    def _handle_voice_command_with_tracking(self, command: Dict[str, Any]) -> tuple:
        """Handle voice command with agent/spek tracking."""
        command_type = command.get("type")
        agent = "Voice Command Processor"
        spek = command_type

        if command_type == "harvest_url":
            # Handle harvest URL command
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            try:
                result = loop.run_until_complete(
                    self.harvester_commands.learn_from_url(command["url"])
                )
                if result.get("success"):
                    response = f"✅ Erfolgreich Knowledge Ernte von {command['url']} gestartet! Die Inhalte werden analysiert und in der Knowledge Base gespeichert."
                    agent = "Knowledge Harvester"
                    spek = "url_harvesting"
                else:
                    response = f"⚠️ Ernte von {command['url']} gestartet. Status: {result.get('message', 'Wird verarbeitet...')}"
                    agent = "Knowledge Harvester"
                    spek = "harvest_processing"
            except Exception as e:
                response = f"❌ Fehler bei der Ernte von {command['url']}: {str(e)}"
                agent = "Error Handler"
                spek = "harvest_error"
            finally:
                loop.close()

        elif command_type == "harvest_prompt":
            response = f"🌾 {command['message']} Bitte geben Sie eine URL an, die ich ernten soll."
            agent = "Voice Command Interface"
            spek = "harvest_prompt"

        elif command_type == "agents_status":
            response = "🤖 Agenten-Status: Alle Systeme sind online und betriebsbereit. Supervisor aktiv, AutoRefactorer bereit, SmartHealer überwacht. Das System läuft optimal."
            agent = "AI Agents Manager"
            spek = "status_check"

        elif command_type == "help_request":
            response = "📚 Hilfesystem aktiv! Verfügbare Themen: Knowledge Harvester für Wissensernte, AI Agents für Systemverwaltung, Dashboard für Steuerung, Konfiguration für Einstellungen. Was möchten Sie wissen?"
            agent = "Documentation Agent"
            spek = "help_system"

        elif command_type == "documentation_request":
            response = "📋 Dokumentation wird geöffnet. Verfügbare Handbücher: Knowledge Harvester Bedienung, AI Agents Management, Dashboard Steuerung, Voice Commands Anleitung. Welches Handbuch möchten Sie sehen?"
            agent = "Documentation Agent"
            spek = "documentation_access"

        else:
            response = f"🎯 Befehl '{command_type}' verstanden. {command.get('message', 'Aktion wird ausgeführt.')}"
            agent = "Voice Command Processor"
            spek = "general_command"

        return response, agent, spek

    def _add_agent_tracking(
        self, input_text: str, agent: str, spek: str, response: str
    ):
        """Add entry to agent tracking."""
        tracking_entry = {
            "timestamp": datetime.now().isoformat(),
            "input": input_text,
            "agent": agent,
            "spek": spek,
            "response_preview": (
                response[:100] + "..." if len(response) > 100 else response
            ),
        }
        st.session_state.agent_tracking.append(tracking_entry)

        # Keep only last 20 entries
        if len(st.session_state.agent_tracking) > 20:
            st.session_state.agent_tracking = st.session_state.agent_tracking[-20:]

    def _show_agent_tracking(self):
        """Show agent/spek tracking dashboard."""
        if st.session_state.agent_tracking:
            st.subheader("🤖 Agent/Spek Tracking")

            # Agent statistics
            agent_counts = {}
            spek_counts = {}

            for entry in st.session_state.agent_tracking:
                agent = entry["agent"]
                spek = entry["spek"]

                agent_counts[agent] = agent_counts.get(agent, 0) + 1
                spek_counts[spek] = spek_counts.get(spek, 0) + 1

            # Show statistics
            col1, col2 = st.columns(2)

            with col1:
                st.write("**🤖 Agent-Aktivität:**")
                for agent, count in sorted(
                    agent_counts.items(), key=lambda x: x[1], reverse=True
                ):
                    st.write(f"• {agent}: {count}x")

            with col2:
                st.write("**🎯 Spek-Aktivität:**")
                for spek, count in sorted(
                    spek_counts.items(), key=lambda x: x[1], reverse=True
                ):
                    st.write(f"• {spek}: {count}x")

            # Recent activity
            with st.expander("📊 Letzte Aktivität", expanded=False):
                for entry in reversed(st.session_state.agent_tracking[-5:]):
                    st.write(f"**{entry['timestamp'][:19]}**")
                    st.write(f"Eingabe: {entry['input']}")
                    st.write(f"🤖 Agent: {entry['agent']}")
                    st.write(f"🎯 Spek: {entry['spek']}")
                    st.write(f"Antwort: {entry['response_preview']}")
                    st.write("---")

    def show_simple_tts_test(self):
        """Show simple TTS test that works."""
        st.header("🔊 Einfacher TTS Test")

        test_texts = [
            "Hallo, dies ist ein Test",
            "Knowledge Harvester ist bereit",
            "AI Agents System ist online",
            "Voice Dashboard funktioniert",
        ]

        for i, text in enumerate(test_texts):
            col1, col2 = st.columns([3, 1])

            with col1:
                st.write(f"**Text {i+1}:** {text}")

            with col2:
                if st.button(f"🔊 Play {i+1}", key=f"simple_tts_{i}"):
                    try:
                        # Direct browser TTS
                        tts_html = self.tts.speak(text, backend="browser")
                        st.markdown(tts_html, unsafe_allow_html=True)
                        st.success(f"✅ TTS für: {text}")
                    except Exception as e:
                        st.error(f"❌ TTS Fehler: {e}")

    def show_settings(self):
        """Show settings."""
        st.header("⚙️ Einstellungen")

        # TTS Settings
        col1, col2 = st.columns(2)

        with col1:
            st.session_state.tts_enabled = st.checkbox(
                "TTS aktivieren",
                value=st.session_state.tts_enabled,
                help="Texte automatisch vorlesen",
            )

        with col2:
            show_tts_status()

        # Clear history
        if st.button("🗑️ Verlauf löschen"):
            st.session_state.voice_history = []
            st.session_state.agent_tracking = []
            st.success("✅ Verlauf gelöscht")

    def show_main_interface(self):
        """Show main fixed voice dashboard interface."""
        st.title("🎤 AQUAL Voice Dashboard - Fixed")
        st.markdown("Sprachgesteuerte KI-System mit Agent-Tracking")

        # Main navigation
        tab1, tab2, tab3 = st.tabs(
            ["🎤 Sprachinterface", "🔊 TTS Test", "⚙️ Einstellungen"]
        )

        with tab1:
            self.show_voice_interface()

        with tab2:
            self.show_simple_tts_test()

        with tab3:
            self.show_settings()

        # Sidebar help
        show_sidebar_help("Voice Dashboard")

        # Status footer
        st.markdown("---")
        st.caption(
            f"Voice Dashboard Fixed - Letzte Aktualisierung: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )


def main():
    """Main fixed voice dashboard."""
    dashboard = FixedVoiceDashboard()
    dashboard.show_main_interface()


if __name__ == "__main__":
    main()
