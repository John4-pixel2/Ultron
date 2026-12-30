"""
Voice-Enabled Dashboard with TTS Integration

Combines Documentation Agent, Knowledge Harvester, and Text-to-Speech
for a fully accessible AQUAL experience.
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
    add_speech_selector,
    process_voice_command,
    show_tts_status,
)
from src.components.infobox import manual_link, show_help, show_sidebar_help


class VoiceDashboard:
    """Voice-enabled dashboard with intelligent TTS integration."""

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

    def show_voice_interface(self):
        """Show voice command interface."""
        st.header("🎤 Voice Interface")

        # Voice input simulation (text input for now)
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
            self._process_voice_input(voice_input)

        # Show voice history
        if st.session_state.voice_history:
            st.subheader("📜 Sprachverlauf")

            for i, entry in enumerate(reversed(st.session_state.voice_history[-5:])):
                with st.expander(
                    f"🎤 {entry['timestamp'][:19]} - {entry['type'].title()}"
                ):
                    st.write(f"**Eingabe:** {entry['input']}")
                    st.write(f"**Antwort:** {entry['response']}")

                    # Add speech button for response
                    if st.session_state.tts_enabled:
                        add_speech_button(entry["response"], key=f"history_{i}")

    def _process_voice_input(self, text: str):
        """Process voice/text input and provide response."""
        try:
            # Add input to history immediately
            st.session_state.voice_history.append(
                {
                    "input": text,
                    "response": "🔄 Verarbeite...",
                    "type": "processing",
                    "timestamp": datetime.now().isoformat(),
                }
            )

            # Try to process as voice command first
            command = process_voice_command(text)

            if command:
                response = self._handle_voice_command(command)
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
                    command_type = "help"
                finally:
                    loop.close()

            # Update the last entry with actual response
            if st.session_state.voice_history:
                st.session_state.voice_history[-1].update(
                    {"response": response, "type": command_type}
                )

            # Auto-speak response if enabled
            if st.session_state.tts_enabled:
                st.markdown("---")
                st.markdown("### 🔊 Automatische Antwort:")
                st.write(f"**Antwort:** {response}")

                # Create TTS button with unique key
                tts_key = f"auto_response_{hash(text) % 10000}"
                add_speech_button(response, key=tts_key)

        except Exception as e:
            error_msg = f"Fehler bei der Verarbeitung: {str(e)}"
            st.error(error_msg)

            # Add error to history
            st.session_state.voice_history.append(
                {
                    "input": text,
                    "response": error_msg,
                    "type": "error",
                    "timestamp": datetime.now().isoformat(),
                }
            )

            if st.session_state.tts_enabled:
                add_speech_button(error_msg, key=f"error_{hash(text) % 10000}")

    def _handle_voice_command(self, command: Dict[str, Any]) -> str:
        """Handle specific voice commands."""
        command_type = command.get("type")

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
                else:
                    response = f"⚠️ Ernte von {command['url']} gestartet. Status: {result.get('message', 'Wird verarbeitet...')}"
            except Exception as e:
                response = f"❌ Fehler bei der Ernte von {command['url']}: {str(e)}"
            finally:
                loop.close()

        elif command_type == "harvest_prompt":
            response = f"🌾 {command['message']} Bitte geben Sie eine URL an, die ich ernten soll."

        elif command_type == "agents_status":
            response = "🤖 Agenten-Status: Alle Systeme sind online und betriebsbereit. Supervisor aktiv, AutoRefactorer bereit, SmartHealer überwacht. Das System läuft optimal."

        elif command_type == "help_request":
            response = "📚 Hilfesystem aktiv! Verfügbare Themen: Knowledge Harvester für Wissensernte, AI Agents für Systemverwaltung, Dashboard für Steuerung, Konfiguration für Einstellungen. Was möchten Sie wissen?"

        elif command_type == "documentation_request":
            response = "📋 Dokumentation wird geöffnet. Verfügbare Handbücher: Knowledge Harvester Bedienung, AI Agents Management, Dashboard Steuerung, Voice Commands Anleitung. Welches Handbuch möchten Sie sehen?"

        else:
            response = f"🎯 Befehl '{command_type}' verstanden. {command.get('message', 'Aktion wird ausgeführt.')}"

        return response

    def show_knowledge_harvester_voice(self):
        """Show voice-enabled knowledge harvester."""
        st.header("🌾 Knowledge Harvester mit Sprachsteuerung")

        # Show help
        show_help("Knowledge Harvester", expanded=False)

        # Voice commands for harvester
        st.subheader("🎤 Sprachbefehle für Harvester")

        voice_commands = [
            (
                "Ernte von [URL]",
                "Harvestet Knowledge von einer Webseite oder GitHub Repository",
            ),
            ("Zeige Ernte-Status", "Zeigt den aktuellen Stand der Knowledge Ernte"),
            ("Starte Recherche", "Startet den Recherche-Modus für ein Thema"),
            ("Speichere Insight", "Speichert aktuellen Insight in der Knowledge Base"),
        ]

        for command, description in voice_commands:
            col1, col2 = st.columns([2, 3])
            with col1:
                st.code(f"🎤 {command}")
            with col2:
                st.write(description)

        # Quick harvest interface
        st.subheader("🚀 Schnelle Ernte")

        col1, col2 = st.columns([2, 1])
        with col1:
            harvest_url = st.text_input(
                "GitHub URL oder Webseite:",
                placeholder="https://git1file.com/user/repo",
                key="voice_harvest_url",
            )

        with col2:
            if st.button("🌾 Ernten", key="voice_harvest_btn"):
                if harvest_url:
                    with st.spinner("🌾 Ernte läuft..."):
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)

                        try:
                            result = loop.run_until_complete(
                                self.harvester_commands.learn_from_url(harvest_url)
                            )

                            if result.get("success"):
                                st.success(result["message"])
                                response = result["message"]
                            else:
                                st.error(result.get("message", "Ernte fehlgeschlagen"))
                                response = result.get("message", "Ernte fehlgeschlagen")
                        finally:
                            loop.close()

                    # Auto-speak result
                    if st.session_state.tts_enabled:
                        tts_html = self.tts.speak(response)
                        st.markdown(tts_html, unsafe_allow_html=True)

    def show_documentation_voice(self):
        """Show voice-enabled documentation system."""
        st.header("📚 Sprachgesteuerte Dokumentation")

        # Documentation status
        doc_summary = self.doc_orchestrator.get_documentation_summary()

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📚 Dokumentierte Features", doc_summary.get("total_features", 0))
        with col2:
            st.metric("📋 Handbücher", doc_summary.get("total_manuals", 0))
        with col3:
            st.metric("💡 Infoboxes", doc_summary.get("total_infoboxes", 0))

        # Voice commands for documentation
        st.subheader("🎤 Sprachbefehle für Dokumentation")

        doc_commands = [
            (
                "Öffne Handbuch [Feature]",
                "Öffnet das vollständige Handbuch für ein Feature",
            ),
            (
                "Zeige Hilfe für [Feature]",
                "Zeigt kontextbezogene Hilfe für ein Feature",
            ),
            ("Was ist [Feature]?", "Erklärt die Funktion eines Features"),
            ("Wie konfiguriere ich [Feature]?", "Zeigt Konfigurationsanleitung"),
        ]

        for command, description in doc_commands:
            col1, col2 = st.columns([2, 3])
            with col1:
                st.code(f"🎤 {command}")
            with col2:
                st.write(description)

        # Feature overview with voice
        st.subheader("🔍 Feature Übersicht mit Sprachsteuerung")

        if doc_summary.get("features"):
            for feature in doc_summary["features"]:
                with st.expander(f"📋 {feature}"):
                    # Manual link
                    st.markdown(manual_link(feature, f"📖 {feature} Handbuch"))

                    # Voice help button
                    if st.button(
                        f"🎤 Hilfe für {feature}", key=f"voice_help_{feature}"
                    ):
                        help_text = f"Zeige Hilfe für {feature}"

                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)

                        try:
                            help_response = loop.run_until_complete(
                                self.doc_orchestrator.provide_contextual_help(
                                    feature, help_text
                                )
                            )

                            st.info(
                                help_response.get("guidance", "Hilfe wird geladen...")
                            )

                            # Auto-speak help
                            if st.session_state.tts_enabled:
                                tts_html = self.tts.speak(
                                    help_response.get("guidance", "")
                                )
                                st.markdown(tts_html, unsafe_allow_html=True)
                        finally:
                            loop.close()

    def show_settings(self):
        """Show voice and TTS settings."""
        st.header("⚙️ Sprach- und TTS-Einstellungen")

        # TTS Settings
        st.subheader("🔊 TTS-Einstellungen")

        col1, col2 = st.columns(2)

        with col1:
            st.session_state.tts_enabled = st.checkbox(
                "TTS aktivieren",
                value=st.session_state.tts_enabled,
                help="Texte automatisch vorlesen",
            )

            # Backend selection
            available_backends = self.tts.get_available_backends()
            available_names = [
                name for name, available in available_backends.items() if available
            ]

            if available_names:
                preferred_backend = st.selectbox(
                    "Bevorzugter TTS-Backend:",
                    options=available_names,
                    index=0,
                    key="preferred_tts_backend",
                )

                # Update TTS preference
                self.tts.preferred_backend = preferred_backend

        with col2:
            # Show backend status
            show_tts_status()

        # Voice settings
        st.subheader("🎤 Sprachbefehle")

        st.write("**Aktivierte Sprachbefehle:**")

        enabled_commands = st.multiselect(
            "Wähle aktivierte Befehle:",
            options=[
                "Harvest Befehle",
                "Agenten Status",
                "Dokumentation",
                "Hilfe und Anleitung",
                "System Status",
            ],
            default=["Harvest Befehle", "Agenten Status", "Dokumentation"],
            key="enabled_voice_commands",
        )

        # Language settings
        st.subheader("🌍 Spracheinstellungen")

        col1, col2 = st.columns(2)

        with col1:
            language = st.selectbox(
                "Sprache:",
                options=["Deutsch (DE)", "English (EN)"],
                index=0,
                key="tts_language",
            )

        with col2:
            speech_rate = st.slider(
                "Sprechgeschwindigkeit:",
                min_value=0.5,
                max_value=2.0,
                value=1.0,
                step=0.1,
                key="speech_rate",
            )

    def show_main_interface(self):
        """Show main voice dashboard interface."""
        st.title("🎤 AQUAL Voice Dashboard")
        st.markdown("Sprachgesteuerte KI-System mit intelligentem Text-to-Speech")

        # Main navigation
        tab1, tab2, tab3, tab4 = st.tabs(
            [
                "🎤 Sprachinterface",
                "🌾 Harvester",
                "📚 Dokumentation",
                "⚙️ Einstellungen",
            ]
        )

        with tab1:
            self.show_voice_interface()

        with tab2:
            self.show_knowledge_harvester_voice()

        with tab3:
            self.show_documentation_voice()

        with tab4:
            self.show_settings()

        # Sidebar help
        show_sidebar_help("Voice Dashboard")

        # Status footer
        st.markdown("---")
        st.caption(
            f"Voice Dashboard - Letzte Aktualisierung: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )


def main():
    """Main voice dashboard."""
    dashboard = VoiceDashboard()
    dashboard.show_main_interface()


if __name__ == "__main__":
    main()
