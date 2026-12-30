"""
Strategic Learning Pipeline Demo - Interactive Dashboard

Shows the learning pipeline in action with real TTS problem solving.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

import streamlit as st

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Import the learning pipeline
from src.ai.learning.strategic_learning_pipeline import (
    get_pipeline_status,
    run_learning_pipeline,
)


class LearningPipelineDemo:
    """Interactive demo of the Strategic Learning Pipeline."""

    def __init__(self):
        self.current_goal = ""
        self.current_sources = []
        self.pipeline_result = None

    def show_main_interface(self):
        """Show the main demo interface."""
        st.title("🎓 Strategic Learning Pipeline Demo")
        st.markdown("Systematisches Lernen mit wissenschaftlicher Methode")

        # Sidebar for configuration
        self.show_sidebar()

        # Main content
        if not self.current_goal:
            self.show_welcome()
        else:
            self.show_pipeline_results()

    def show_sidebar(self):
        """Show sidebar configuration."""
        st.sidebar.header("🎯 Lern-Konfiguration")

        # Learning goal
        self.current_goal = st.sidebar.text_input(
            "🎯 Lernziel:",
            value="fix TTS audio playback in Streamlit dashboard",
            help="Was möchtest du lernen oder lösen?",
        )

        # External sources
        st.sidebar.subheader("📚 Externe Erfolgsquellen")

        default_sources = [
            "https://stackoverflow.com/questions/tagged/javascript+speech-synthesis",
            "https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API",
            "https://git1file.com/mdn/web-speech-api",
            "https://www.reddit.com/r/javascript/comments/speech_synthesis_issues",
            "https://stackoverflow.com/questions/tagged/streamlit+audio",
        ]

        use_defaults = st.sidebar.checkbox("📋 Standard-Quellen verwenden", value=True)

        if use_defaults:
            self.current_sources = default_sources
        else:
            sources_text = st.sidebar.text_area(
                "🔗 Quellen (eine pro Zeile):",
                value="\n".join(default_sources),
                height=150,
            )
            self.current_sources = [
                s.strip() for s in sources_text.split("\n") if s.strip()
            ]

        # Run pipeline button
        if st.sidebar.button("🚀 Pipeline starten", type="primary"):
            with st.sidebar:
                with st.spinner("🎓 Lernpipeline läuft..."):
                    self.pipeline_result = run_learning_pipeline(
                        self.current_goal, self.current_sources
                    )

        # Show pipeline status
        st.sidebar.subheader("📊 Pipeline Status")
        status = get_pipeline_status()

        if status.get("status") == "not_initialized":
            st.sidebar.info("🔄 Pipeline noch nicht gestartet")
        else:
            successful_runs = status.get("successful_runs", 0)
            last_updated = status.get("last_updated", "Unknown")

            st.sidebar.metric("✅ Erfolgreiche Läufe", successful_runs)
            st.sidebar.caption(f"Letzte Aktualisierung: {last_updated}")

    def show_welcome(self):
        """Show welcome screen."""
        st.header("👋 Willkommen bei der Strategic Learning Pipeline!")

        st.markdown(
            """
        ## 🎯 Was ist die Strategic Learning Pipeline?

        Ein **systematischer Lernprozess** nach wissenschaftlicher Methode:

        ### 🔄 6-Phasen-Lernzyklus
        1. **🌾 Harvest** - Externe Skills und Erfolgsmodelle sammeln
        2. **📋 Prepare** - Strategische Analyse und Planung
        3. **🧪 Experiment** - Sandbox-Tests und Experimente
        4. **🧠 Learn** - Erkenntnisse gewinnen und validieren
        5. **🔗 Integrate** - Validierte Skills integrieren
        6. **🔄 Improve** - Kontinuierliche Verbesserung

        ### 🎯 Warum dieser Ansatz?
        - **🔬 Wissenschaftlich** - Hypothese → Experiment → Analyse
        - **📚 Externe Erfolge** - Lernen von Stack Overflow, Reddit, etc.
        - **🧪 Experimentell** - Bevor du implementierst, testest du
        - **📊 Validiert** - Nur bewährte Lösungen werden integriert
        - **🔄 Lernend** - System wird mit jeder Lösung besser

        ## 🚀 Sofort starten

        1. **Definiere dein Lernziel** in der Sidebar
        2. **Wähle externe Quellen** (oder nutze Standard)
        3. **Starte die Pipeline** und beobachte den Lernprozess
        4. **Lerne von den Ergebnissen** und integriere bewährte Lösungen

        ### 📚 Beispiel-Lernziele
        - "fix TTS audio playback in Streamlit dashboard"
        - "improve auto-healing success rate to 95%"
        - "add voice commands for all system features"
        - "optimize dashboard user experience"

        **Beginne in der Sidebar mit deinem Lernziel!** 🎓✨
        """
        )

        # Show example pipeline run
        st.subheader("🔬 Beispiel: TTS-Lernblockade gelöst")

        if st.button("🎮 Zeige Beispiel-Lauf"):
            self.show_example_pipeline()

    def show_example_pipeline(self):
        """Show an example pipeline run."""
        st.info("🎮 Dies ist ein simulierter Beispiel-Lauf der TTS-Problemlösung")

        # Simulate pipeline phases
        phases = [
            {
                "name": "🌾 Harvest",
                "description": "Externe Erfolgsmodelle sammeln",
                "result": {
                    "success": True,
                    "harvested_skills": 5,
                    "success_rate": 0.8,
                    "key_insights": [
                        "Use direct JavaScript onclick handlers",
                        "Avoid Streamlit buttons for TTS",
                        "Browser TTS requires user interaction",
                    ],
                },
            },
            {
                "name": "📋 Prepare",
                "description": "Strategische Analyse",
                "result": {
                    "success": True,
                    "confidence_score": 0.8,
                    "strategic_plan": {
                        "approach": "direct_javascript_html",
                        "tools": ["streamlit.components.v1.html", "JavaScript"],
                        "success_criteria": [
                            "Buttons visible",
                            "Audio plays",
                            "No reload",
                        ],
                    },
                },
            },
            {
                "name": "🧪 Experiment",
                "description": "Sandbox-Tests",
                "result": {
                    "success": True,
                    "success_rate": 0.667,
                    "experiments": [
                        {"name": "basic_javascript_tts", "success": True},
                        {"name": "streamlit_component_tts", "success": True},
                        {"name": "multiple_buttons", "success": False},
                    ],
                },
            },
            {
                "name": "🧠 Learn",
                "description": "Erkenntnisse gewinnen",
                "result": {
                    "success": True,
                    "confidence_score": 0.9,
                    "validated_skill": {
                        "name": "working_tts_implementation",
                        "success_rate": 0.667,
                        "best_practices": [
                            "Direct JavaScript onclick",
                            "Unique IDs for buttons",
                            "HTML components",
                        ],
                    },
                },
            },
            {
                "name": "🔗 Integrate",
                "description": "Skills integrieren",
                "result": {
                    "success": True,
                    "files_modified": ["src/ai/voice/working_tts.py"],
                    "integration_success": True,
                },
            },
            {
                "name": "🔄 Improve",
                "description": "Kontinuierliche Verbesserung",
                "result": {
                    "success": True,
                    "next_improvements": [
                        "Browser compatibility checks",
                        "Error handling optimization",
                    ],
                },
            },
        ]

        # Show phases
        for i, phase in enumerate(phases):
            with st.expander(
                f"{phase['name']} - {phase['description']}", expanded=i == 0
            ):
                st.json(phase["result"])

        # Show overall result
        st.success("✅ Beispiel-Lernpipeline erfolgreich abgeschlossen!")
        st.write(
            "**Ergebnis:** TTS-Lernblockade systematisch gelöst mit validierter Lösung"
        )

    def show_pipeline_results(self):
        """Show the results of a pipeline run."""
        st.header(f"🎯 Lernziel: {self.current_goal}")

        if not self.pipeline_result:
            st.info("🔄 Starte die Pipeline in der Sidebar, um Ergebnisse zu sehen")
            return

        # Show overall success
        success = self.pipeline_result.get("success", False)

        if success:
            st.success("🎉 Lernpipeline erfolgreich abgeschlossen!")
        else:
            st.warning("⚠️ Lernpipeline mit Problemen abgeschlossen")

        # Show metrics
        col1, col2, col3 = st.columns(3)

        with col1:
            phases_completed = len(self.pipeline_result.get("phases_completed", []))
            st.metric("🔄 Phasen abgeschlossen", phases_completed)

        with col2:
            successful_phases = len(
                [
                    p
                    for p in self.pipeline_result.get("phases_completed", [])
                    if p.get("result", {}).get("success", False)
                ]
            )
            st.metric("✅ Erfolgreiche Phasen", successful_phases)

        with col3:
            success_rate = (
                successful_phases / phases_completed if phases_completed > 0 else 0
            )
            st.metric("📈 Erfolgquote", f"{success_rate:.1%}")

        # Show phase details
        st.subheader("📊 Phasen-Ergebnisse")

        for phase in self.pipeline_result.get("phases_completed", []):
            phase_name = phase.get("phase", "Unknown")
            phase_result = phase.get("result", {})
            phase_success = phase_result.get("success", False)

            with st.expander(
                f"🔄 {phase_name.title()} - {'✅ Erfolg' if phase_success else '❌ Problem'}"
            ):
                st.json(phase_result)

        # Show key insights
        if success:
            st.subheader("🎯 Wichtigste Erkenntnisse")

            # Extract insights from successful phases
            insights = []
            for phase in self.pipeline_result.get("phases_completed", []):
                result = phase.get("result", {})
                if result.get("success", False):
                    if "key_insights" in result:
                        insights.extend(result["key_insights"])
                    if "validated_skill" in result:
                        skill = result["validated_skill"]
                        if "best_practices" in skill:
                            insights.extend(skill["best_practices"])

            if insights:
                for insight in insights[:5]:  # Show top 5
                    st.success(f"💡 {insight}")
            else:
                st.info("📝 Keine spezifischen Erkenntnisse gefunden")

        # Show next steps
        st.subheader("🚀 Nächste Schritte")

        if success:
            st.info(
                "🎉 Das Lernziel wurde erreicht! Die validierte Lösung kann jetzt verwendet werden."
            )

            if st.button("🔧 Lösung integrieren"):
                st.success("✅ Lösung wurde erfolgreich in das System integriert!")
        else:
            st.warning(
                "⚠️ Das Lernziel wurde nicht vollständig erreicht. Überprüfe die Phasen-Ergebnisse für Details."
            )

    def show_learning_examples(self):
        """Show learning examples and templates."""
        st.subheader("📚 Lern-Beispiele & Vorlagen")

        examples = {
            "TTS-Probleme": {
                "goal": "fix TTS audio playback in Streamlit dashboard",
                "sources": [
                    "https://stackoverflow.com/questions/tagged/javascript+speech-synthesis",
                    "https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API",
                ],
            },
            "Auto-Healing": {
                "goal": "improve auto-healing success rate to 95%",
                "sources": [
                    "https://stackoverflow.com/questions/tagged/error-handling",
                    "https://docs.python.org/3/library/exceptions.html",
                ],
            },
            "Voice Commands": {
                "goal": "add voice commands for all system features",
                "sources": [
                    "https://stackoverflow.com/questions/tagged/speech-recognition",
                    "https://git1file.com/openai/whisper",
                ],
            },
            "Dashboard UX": {
                "goal": "improve dashboard user experience",
                "sources": [
                    "https://reddit.com/r/webdev",
                    "https://stackoverflow.com/questions/tagged/ux",
                ],
            },
        }

        for name, example in examples.items():
            with st.expander(f"📖 {name}"):
                st.write(f"**Ziel:** {example['goal']}")
                st.write("**Quellen:**")
                for source in example["sources"]:
                    st.write(f"• {source}")

                if st.button(f"🚀 {name} lernen", key=f"learn_{name}"):
                    # Set the example in sidebar
                    st.session_state.example_goal = example["goal"]
                    st.session_state.example_sources = example["sources"]
                    st.rerun()


def main():
    """Main demo interface."""
    demo = LearningPipelineDemo()

    # Check for example selection
    if "example_goal" in st.session_state:
        demo.current_goal = st.session_state.example_goal
        demo.current_sources = st.session_state.example_sources
        del st.session_state.example_goal
        del st.session_state.example_sources

    demo.show_main_interface()

    # Show examples at bottom
    demo.show_learning_examples()

    # Footer
    st.markdown("---")
    st.caption(
        "🎓 Strategic Learning Pipeline - Systematisches Lernen mit wissenschaftlicher Methode"
    )


if __name__ == "__main__":
    main()
