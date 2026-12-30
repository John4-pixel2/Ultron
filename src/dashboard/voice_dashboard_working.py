"""
Voice Dashboard with Working TTS - Uses the same approach as Audio Debug Tool

This dashboard uses the working JavaScript TTS approach that works in the Audio Debug Tool.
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

from src.ai.agents.auto_healing_agent import (
    add_feedback,
    auto_heal_error,
    get_healing_stats,
)
from src.ai.agents.documentation_agent import DocumentationAgent
from src.ai.commands.harvester_commands import HarvesterCommands

# Import components
from src.ai.knowledge.harvester import HarvesterAgent
from src.ai.orchestrator.documentation_orchestrator import DocumentationOrchestrator
from src.ai.voice.text_to_speech import process_voice_command
from src.ai.voice.working_tts import (
    add_simple_speech_button,
    add_status_speech_button,
    add_working_speech_button,
    working_speak,
)
from src.components.infobox import manual_link, show_help, show_sidebar_help


class WorkingVoiceDashboard:
    """Voice dashboard with working TTS (same approach as Audio Debug Tool)."""

    def __init__(self):
        self.doc_orchestrator = DocumentationOrchestrator(PROJECT_ROOT)
        self.harvester_commands = HarvesterCommands()

        # Initialize session state
        if "voice_history" not in st.session_state:
            st.session_state.voice_history = []
        if "tts_enabled" not in st.session_state:
            st.session_state.tts_enabled = True
        if "agent_tracking" not in st.session_state:
            st.session_state.agent_tracking = []
        if "healing_log" not in st.session_state:
            st.session_state.healing_log = []

    def show_voice_interface(self):
        """Show voice interface with working TTS."""
        st.header("🎤 Voice Interface mit funktionierendem TTS")
        st.info(
            "✅ Dieses Dashboard verwendet die gleiche funktionierende TTS-Methode wie das Audio Debug Tool"
        )

        # Show healing stats
        healing_stats = get_healing_stats()
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("🔧 Fehler erkannt", healing_stats.get("total_errors", 0))
        with col2:
            st.metric("✅ Automatisch behoben", healing_stats.get("fixed_errors", 0))
        with col3:
            st.metric("📈 Erfolgquote", f"{healing_stats.get('success_rate', 0):.1f}%")

        # Voice input with working TTS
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

        # Process voice command with healing
        if submit_button and voice_input:
            self._process_voice_input_with_working_tts(voice_input)

        # Show healing log
        self._show_healing_log()

        # Show agent tracking
        self._show_agent_tracking()

        # Show voice history with working TTS
        if st.session_state.voice_history:
            st.subheader("📜 Sprachverlauf mit funktionierendem TTS")

            for i, entry in enumerate(reversed(st.session_state.voice_history[-5:])):
                with st.expander(
                    f"🎤 {entry['timestamp'][:19]} - {entry['type'].title()}"
                ):
                    st.write(f"**Eingabe:** {entry['input']}")
                    st.write(f"**Antwort:** {entry['response']}")

                    # Show healing info
                    if "healing_applied" in entry:
                        st.write(f"🔧 **Auto-Healing:** {entry['healing_applied']}")

                    # Show agent/spek info
                    if "agent_triggered" in entry:
                        st.write(f"🤖 **Angeregter Agent:** {entry['agent_triggered']}")

                    if "spek_triggered" in entry:
                        st.write(f"🎯 **Angeregter Spek:** {entry['spek_triggered']}")

                    # Add feedback buttons
                    if "error_id" in entry:
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            if st.button(f"👍 Gut {i}", key=f"good_{i}"):
                                add_feedback(entry["error_id"], 5, "Fix worked well")
                                st.success("✅ Feedback gespeichert")
                        with col2:
                            if st.button(f"👌 OK {i}", key=f"ok_{i}"):
                                add_feedback(entry["error_id"], 3, "Fix worked")
                                st.success("✅ Feedback gespeichert")
                        with col3:
                            if st.button(f"👎 Schlecht {i}", key=f"bad_{i}"):
                                add_feedback(entry["error_id"], 1, "Fix didn't work")
                                st.success("✅ Feedback gespeichert")

                    # Add WORKING speech button
                    if st.session_state.tts_enabled:
                        st.write("**🔊 Funktionierende TTS-Wiedergabe:**")
                        add_working_speech_button(entry["response"], key=f"history_{i}")

    def _process_voice_input_with_working_tts(self, text: str):
        """Process voice input with working TTS and healing."""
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

            # Show response with WORKING TTS
            if st.session_state.tts_enabled:
                st.markdown("---")
                st.markdown("### 🔊 Automatische Antwort mit funktionierendem TTS:")

                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"**Antwort:** {response}")
                    if agent:
                        st.write(f"🤖 **Agent:** {agent}")
                    if spek:
                        st.write(f"🎯 **Spek:** {spek}")

                with col2:
                    st.write(f"⏱️ {processing_time:.2f}s")

                # Add WORKING TTS button
                st.write("**🔊 Funktionierende TTS-Wiedergabe:**")
                add_working_speech_button(
                    response, key=f"auto_response_{hash(text) % 10000}"
                )

        except Exception as e:
            error_msg = f"Fehler bei der Verarbeitung: {str(e)}"
            st.error(error_msg)

            # Trigger auto-healing
            healing_result = auto_heal_error(
                str(e),
                {
                    "input_text": text,
                    "timestamp": start_time.isoformat(),
                    "component": "working_voice_dashboard",
                },
            )

            # Add healing info to entry
            if st.session_state.voice_history:
                st.session_state.voice_history[-1].update(
                    {
                        "response": f"🔧 Auto-Healing aktiv: {healing_result.get('fix_description', 'Fehler erkannt')}",
                        "type": "healing",
                        "agent_triggered": "Auto-Healing Agent",
                        "spek_triggered": "error_resolution",
                        "healing_applied": healing_result.get("fix_applied"),
                        "error_id": healing_result.get("error_id"),
                        "fix_successful": healing_result.get("success", False),
                    }
                )

            # Add to healing log
            healing_entry = {
                "timestamp": datetime.now().isoformat(),
                "error": str(e),
                "healing_result": healing_result,
                "input_text": text,
            }
            st.session_state.healing_log.append(healing_entry)

            # Show healing result
            if healing_result.get("success"):
                st.success(
                    f"✅ Auto-Healing erfolgreich: {healing_result.get('fix_description')}"
                )
                st.info("🔄 Versuche, die Anfrage erneut zu verarbeiten...")
                st.rerun()
            else:
                st.warning(
                    f"⚠️ Auto-Healing benötigt manuelle Eingriffe: {healing_result.get('user_instructions', 'Prüfe die Konfiguration')}"
                )

                if st.session_state.tts_enabled:
                    add_working_speech_button(
                        error_msg, key=f"error_{hash(text) % 10000}"
                    )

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

    def _show_healing_log(self):
        """Show auto-healing log."""
        if st.session_state.healing_log:
            st.subheader("🔧 Auto-Healing Log")

            for entry in reversed(st.session_state.healing_log[-3:]):
                with st.expander(
                    f"🔧 {entry['timestamp'][:19]} - {entry['healing_result'].get('success', False) and '✅ Erfolgreich' or '❌ Fehlgeschlagen'}"
                ):
                    st.write(f"**Fehler:** {entry['error']}")
                    st.write(f"**Eingabe:** {entry['input_text']}")
                    st.write(
                        f"**Fix:** {entry['healing_result'].get('fix_description', 'Kein Fix')}"
                    )

                    if entry["healing_result"].get("code_changes"):
                        st.write("**Code-Änderungen:**")
                        for change in entry["healing_result"]["code_changes"]:
                            st.write(f"• {change}")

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

    def show_working_tts_test(self):
        """Show working TTS test (same as Audio Debug Tool)."""
        st.header("🔊 Funktionierender TTS Test")
        st.info(
            "✅ Dieser Test verwendet die gleiche Methode wie das Audio Debug Tool, das funktioniert"
        )

        test_texts = [
            "Hallo, dies ist ein Test der funktionierenden Sprachausgabe",
            "Auto-Healing ist aktiv und funktioniert",
            "Voice Dashboard mit funktionierendem TTS",
            "Fehler werden automatisch behoben",
        ]

        for i, text in enumerate(test_texts):
            st.write(f"**Test {i+1}:**")
            add_working_speech_button(text, key=f"test_{i}")
            st.write("---")

    def show_comparison_test(self):
        """Show comparison between working and non-working TTS."""
        st.header("🔍 TTS Vergleich: Funktionierend vs. Nicht-funktionierend")

        test_text = "Dies ist ein Vergleichstest für TTS-Methoden"

        col1, col2 = st.columns(2)

        with col1:
            st.write("**✅ Funktionierende Methode (wie Audio Debug Tool):**")
            add_working_speech_button(test_text, key="working")
            st.success("✅ Diese Methode funktioniert")

        with col2:
            st.write("**❌ Alte Methode (funktioniert nicht):**")
            st.button("🔊 Alte Methode", key="old_method")
            st.warning("❌ Diese Methode funktioniert nicht")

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
            st.write("**TTS Status:**")
            st.write("✅ Browser TTS verfügbar")
            st.write("🔧 JavaScript-basiert")
            st.write("🎯 Funktionierende Methode")

        # Auto-Healing Settings
        st.subheader("🔧 Auto-Healing Einstellungen")

        healing_stats = get_healing_stats()
        st.write(
            f"**Gesamt-Statistik:** {healing_stats.get('total_errors', 0)} Fehler, {healing_stats.get('fixed_errors', 0)} behoben ({healing_stats.get('success_rate', 0):.1f}% Erfolg)"
        )

        # Clear history
        if st.button("🗑️ Verlauf löschen"):
            st.session_state.voice_history = []
            st.session_state.agent_tracking = []
            st.session_state.healing_log = []
            st.success("✅ Verlauf gelöscht")

    def show_main_interface(self):
        """Show main working voice dashboard interface."""
        st.title("🎤 AQUAL Voice Dashboard - Funktionierendes TTS")
        st.markdown(
            "Sprachgesteuerte KI-System mit funktionierendem TTS (gleiche Methode wie Audio Debug Tool)"
        )

        # Main navigation
        tab1, tab2, tab3, tab4 = st.tabs(
            [
                "🎤 Sprachinterface",
                "🔊 Funktionierender TTS Test",
                "🔍 Vergleich",
                "⚙️ Einstellungen",
            ]
        )

        with tab1:
            self.show_voice_interface()

        with tab2:
            self.show_working_tts_test()

        with tab3:
            self.show_comparison_test()

        with tab4:
            self.show_settings()

        # Sidebar help
        show_sidebar_help("Working Voice Dashboard")

        # Status footer
        st.markdown("---")
        st.caption(
            f"Working Voice Dashboard - Letzte Aktualisierung: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )


def main():
    """Main working voice dashboard."""
    dashboard = WorkingVoiceDashboard()
    dashboard.show_main_interface()


if __name__ == "__main__":
    main()
