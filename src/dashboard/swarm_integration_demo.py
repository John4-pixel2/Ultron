"""
SWARM Integration Demo - Interactive Dashboard

Shows AI University + SWARMS + MOE integration in action.
"""

import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path

import streamlit as st

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Import SWARM components
from src.ai.swarm.swarm_coordinator import (
    get_system_performance,
    solve_with_full_system,
)


class SwarmIntegrationDemo:
    """Interactive demo of AI University + SWARMS + MOE integration."""

    def __init__(self):
        self.current_problem = ""
        self.current_context = {}
        self.solution_result = None

    def show_main_interface(self):
        """Show the main demo interface."""
        st.title("🐝 AI University + SWARMS + MOE Integration")
        st.markdown("Voll integriertes System für komplexe Problemlösung")

        # Sidebar for configuration
        self.show_sidebar()

        # Main content
        if not self.current_problem:
            self.show_welcome()
        else:
            self.show_solution_results()

    def show_sidebar(self):
        """Show sidebar configuration."""
        st.sidebar.header("🎯 Problem-Konfiguration")

        # Problem selection
        self.current_problem = st.sidebar.selectbox(
            "🎯 Problem auswählen:",
            [
                "fix TTS audio playback in Streamlit dashboard",
                "improve auto-healing success rate to 95%",
                "optimize dashboard user experience",
                "implement voice commands for all features",
                "create scalable architecture for AI agents",
                "solve complex system integration issues",
            ],
            index=0,
        )

        # Custom problem
        use_custom = st.sidebar.checkbox("📝 Eigenes Problem", value=False)
        if use_custom:
            self.current_problem = st.sidebar.text_input(
                "🎯 Eigenes Problem:",
                value=self.current_problem,
                help="Beschreibe dein Problem",
            )

        # Context configuration
        st.sidebar.subheader("📋 Kontext")

        self.current_context = {
            "priority": st.sidebar.selectbox(
                "Priorität:", ["low", "medium", "high", "critical"], index=1
            ),
            "complexity": st.sidebar.selectbox(
                "Komplexität:", ["simple", "medium", "complex", "advanced"], index=1
            ),
            "timeline": st.sidebar.selectbox(
                "Zeitrahmen:",
                ["immediate", "short_term", "medium_term", "long_term"],
                index=1,
            ),
            "resources": st.sidebar.slider(
                "Verfügbare Ressourcen:", min_value=1, max_value=10, value=5
            ),
        }

        # Solve button
        if st.sidebar.button("🚀 Mit vollem System lösen", type="primary"):
            with st.sidebar:
                with st.spinner("🐝 SWARM-System arbeitet..."):
                    self.solution_result = asyncio.run(
                        solve_with_full_system(
                            self.current_problem, self.current_context
                        )
                    )

        # Show system performance
        st.sidebar.subheader("📊 System-Performance")
        performance = get_system_performance()

        st.sidebar.metric(
            "📝 Aufgaben abgeschlossen",
            performance["performance_metrics"]["tasks_completed"],
        )
        st_sidebar.metric(
            "✅ Erfolgquote",
            f"{performance['performance_metrics']['success_rate']:.1%}",
        )
        st.sidebar.metric(
            "⏱️ Ø Zeit",
            f"{performance['performance_metrics']['average_completion_time']:.2f}s",
        )

    def show_welcome(self):
        """Show welcome screen."""
        st.header("👋 Willkommen beim SWARM Integration System!")

        st.markdown(
            """
        ## 🎯 Was ist dieses System?

        Ein **voll integriertes System** das kombiniert:

        ### 🎓 AI University
        - Systematisches Lernen von externen Quellen
        - Validierte Lösungen durch Experimente
        - Kontinuierliche Verbesserung

        ### 🐝 SWARMS
        - Multi-Agent-Koordination
        - Parallele Aufgabenverteilung
        - Kollektive Intelligenz

        ### 🧠 MOE (Mixture of Experts)
        - Spezialisierte Expertise
        - Intelligente Expertenzuweisung
        - Qualitäts-Optimierung

        ## 🚀 Wie funktioniert es?

        ### Phase 1: 🎓 Learning
        - Externe Quellen analysieren (Stack Overflow, etc.)
        - Strategische Planung durchführen
        - Experimente zur Validierung

        ### Phase 2: 🐝 SWARM Coordination
        - Aufgaben auf spezialisierte SWARMS verteilen
        - Parallele Ausführung koordinieren
        - Ressourcen optimieren

        ### Phase 3: 🧠 MOE Assignment
        - Experten basierend auf Aufgaben zuweisen
        - Qualitätsstandards sicherstellen
        - Best Practices anwenden

        ### Phase 4: 🚀 Collective Execution
        - Alle Systeme arbeiten zusammen
        - Ergebnisse integrieren
        - Qualität validieren

        ### Phase 5: 🔄 Integration & Learning
        - Ergebnisse in Learning Pipeline integrieren
        - System verbessert sich kontinuierlich
        - Experten lernen dazu

        ## 🎮 Sofort testen

        1. **Problem auswählen** in der Sidebar
        2. **Kontext konfigurieren** (Priorität, Komplexität, etc.)
        3. **"🚀 Mit vollem System lösen"** klicken
        4. **Beobachte** wie alle Systeme zusammenarbeiten

        ### 📚 Beispiel-Probleme
        - "fix TTS audio playback in Streamlit dashboard"
        - "improve auto-healing success rate to 95%"
        - "optimize dashboard user experience"
        - "implement voice commands for all features"

        **Beginne in der Sidebar mit deinem Problem!** 🐝✨
        """
        )

        # Show system status
        st.subheader("📊 System-Status")
        performance = get_system_performance()

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("🎓 AI University", "✅ Aktiv", "83.3% Erfolg")

        with col2:
            st.metric("🐝 SWARMS", "✅ Bereit", "6 SWARM-Typen")

        with col3:
            st.metric("🧠 MOE", "✅ Online", "6 Experten")

        # Show active components
        st.subheader("🔧 Aktive Komponenten")

        components = {
            "🎓 Learning Pipeline": "Strategic Learning Pipeline (83.3% Erfolg)",
            "🐝 SWARM Coordinator": "Multi-Agent-Koordination",
            "🧠 Expert Router": "Intelligente Expertenzuweisung",
            "🔧 Auto-Healing": "Automatische Fehlerbehebung",
            "📚 Knowledge Harvester": "Externe Wissensquellen",
            "🎯 Agent Tracking": "Spezialisierte Agenten",
        }

        for component, description in components.items():
            st.write(f"**{component}**: {description}")

    def show_solution_results(self):
        """Show solution results."""
        st.header(f"🎯 Problem: {self.current_problem}")

        if not self.solution_result:
            st.info("🔄 Starte das System in der Sidebar, um Ergebnisse zu sehen")
            return

        # Show overall success
        success = self.solution_result.get("success", False)
        solution = self.solution_result.get("solution", {})

        if success:
            st.success("🎉 Problem erfolgreich mit vollem System gelöst!")
        else:
            st.warning("⚠️ System konnte Problem nicht vollständig lösen")

        # Show solution quality
        if solution.get("integrated_solution"):
            quality = solution["integrated_solution"].get("overall_quality", 0.0)
            st.metric("🎯 Lösungsqualität", f"{quality:.1%}")

        # Show phase results
        st.subheader("📊 Phasen-Ergebnisse")

        phases = self.solution_result.get("phases", {})

        for phase_name, phase_result in phases.items():
            with st.expander(f"🔄 {phase_name.title()} Phase", expanded=False):
                if phase_name == "learning":
                    self._show_learning_phase(phase_result)
                elif phase_name == "swarm":
                    self._show_swarm_phase(phase_result)
                elif phase_name == "expert":
                    self._show_expert_phase(phase_result)
                elif phase_name == "execution":
                    self._show_execution_phase(phase_result)

        # Show integrated solution
        if solution.get("integrated_solution"):
            st.subheader("🔗 Integrierte Lösung")

            integrated = solution["integrated_solution"]

            st.write(
                f"**Zusammenfassung**: {integrated.get('summary', 'Keine Zusammenfassung')}"
            )

            # Show components
            components = integrated.get("components", [])
            if components:
                st.write("**Komponenten:**")
                for comp in components:
                    swarm = comp.get("swarm", "unknown")
                    quality = comp.get("quality", 0.0)
                    st.write(f"• 🐝 {swarm}: Qualität {quality:.1%}")

            # Show recommendations
            recommendations = solution.get("recommendations", [])
            if recommendations:
                st.write("**Empfehlungen:**")
                for rec in recommendations:
                    st.write(f"• 💡 {rec}")

        # Show metrics
        metrics = self.solution_result.get("metrics", {})
        if metrics:
            st.subheader("📊 Metriken")

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "⏱️ Bearbeitungszeit", f"{metrics.get('completion_time', 0):.2f}s"
                )

            with col2:
                st.metric(
                    "✅ Erfolg", "Ja" if metrics.get("success", False) else "Nein"
                )

    def _show_learning_phase(self, phase_result):
        """Show learning phase results."""
        learning_result = phase_result.get("learning_result", {})

        st.write(
            f"**Erfolg**: {'✅' if learning_result.get('success', False) else '❌'}"
        )
        st.write(
            f"**Validierte Skills**: {len(learning_result.get('validated_skills', []))}"
        )
        st.write(f"**Insights**: {len(learning_result.get('insights', []))}")

        if learning_result.get("validated_skills"):
            st.write("**Validierte Skills:**")
            for skill in learning_result["validated_skills"][:3]:  # Show first 3
                st.write(f"• 🎓 {skill}")

    def _show_swarm_phase(self, phase_result):
        """Show swarm phase results."""
        complexity = phase_result.get("complexity", "unknown")
        active_swarms = phase_result.get("active_swarms", [])
        swarm_tasks = phase_result.get("swarm_tasks", {})

        st.write(f"**Komplexität**: {complexity}")
        st.write(f"**Aktive SWARMS**: {len(active_swarms)}")

        if active_swarms:
            st.write("**Aktive SWARMS:**")
            for swarm in active_swarms:
                st.write(f"• 🐝 {swarm}")

        if swarm_tasks:
            st.write("**SWARM-Aufgaben:**")
            for swarm_type, tasks in swarm_tasks.items():
                task_desc = tasks.get("description", "Keine Beschreibung")
                priority = tasks.get("priority", "unknown")
                st.write(f"• 🐝 {swarm_type}: {task_desc} ({priority})")

    def _show_expert_phase(self, phase_result):
        """Show expert phase results."""
        expert_assignments = phase_result.get("expert_assignments", {})
        total_experts = phase_result.get("total_experts", 0)
        coverage = phase_result.get("expertise_coverage", 0.0)

        st.write(f"**Gesamt-Experten**: {total_experts}")
        st.write(f"**Expertise-Abdeckung**: {coverage:.1%}")

        if expert_assignments:
            st.write("**Expertenzuweisungen:**")
            for swarm_type, assignment in expert_assignments.items():
                experts = assignment.get("assigned_experts", [])
                st.write(f"• 🧠 {swarm_type}: {len(experts)} Experten")
                for expert in experts[:2]:  # Show first 2
                    st.write(f"  - 👨‍💼 {expert}")

    def _show_execution_phase(self, phase_result):
        """Show execution phase results."""
        execution_results = phase_result.get("execution_results", {})
        successful_swarms = phase_result.get("successful_swarms", [])
        failed_swarms = phase_result.get("failed_swarms", [])
        overall_success = phase_result.get("overall_success", False)

        st.write(f"**Gesamt-Erfolg**: {'✅' if overall_success else '❌'}")
        st.write(f"**Erfolgreiche SWARMS**: {len(successful_swarms)}")
        st.write(f"**Fehlgeschlagene SWARMS**: {len(failed_swarms)}")

        if execution_results:
            st.write("**Ausführungsergebnisse:**")
            for swarm_type, result in execution_results.items():
                success = result.get("success", False)
                status = "✅" if success else "❌"
                st.write(f"• {status} 🐝 {swarm_type}")

                if success and result.get("result"):
                    swarm_result = result["result"]
                    quality = swarm_result.get("quality_score", 0.0)
                    st.write(f"  - Qualität: {quality:.1%}")


def main():
    """Main demo interface."""
    demo = SwarmIntegrationDemo()
    demo.show_main_interface()

    # Footer
    st.markdown("---")
    st.caption("🐝 AI University + SWARMS + MOE Integration - Voll integriertes System")


if __name__ == "__main__":
    main()
