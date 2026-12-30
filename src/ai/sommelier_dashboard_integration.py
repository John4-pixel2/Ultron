#!/usr/bin/env python3
"""
Sommelier Dashboard Integration - Weinregal Visualisierung

Integration des Knowledge Sommelier in Streamlit Dashboard
mit Weinregal-Visualisierung und Quiz-Funktion.
"""

import json
import sqlite3
from datetime import datetime
from typing import Dict, List

import streamlit as st


class SommelierDashboard:
    """
    Dashboard-Integration für den Knowledge Sommelier
    """

    def __init__(self):
        self.db_path = "improved_knowledge_sommelier.db"

    def render_wine_shelf(self):
        """Rendert das Weinregal"""
        st.header("🍷 Dein Weinregal")

        # Lade alle Einträge
        entries = self._get_all_entries()

        if not entries:
            st.warning("📚 Dein Weinregal ist noch leer. Füge Ressourcen hinzu!")
            return

        # Statistik
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📚 Einträge", len(entries))
        with col2:
            avg_confidence = sum(e["confidence"] for e in entries) / len(entries)
            st.metric("📈 Ø Confidence", f"{avg_confidence:.1%}")
        with col3:
            expert_levels = [e["expert_level"] for e in entries]
            most_common = max(set(expert_levels), key=expert_levels.count)
            st.metric("🎯 Top Level", most_common)

        # Weinregal-Anzeige
        st.subheader("📖 Deine Ressourcen")

        for entry in entries:
            status_color = self._get_status_color(entry)

            with st.expander(f"📚 {entry['title']} {status_color}", expanded=False):
                col1, col2 = st.columns([3, 1])

                with col1:
                    st.write(f"**Expert-Level:** {entry['expert_level']}")
                    st.write(f"**Hash:** `{entry['hash']}`")
                    st.write(f"**Confidence:** {entry['confidence']:.1%}")
                    st.write(f"**Tags:** {', '.join(entry['tags'])}")
                    st.write(f"**Verarbeitet:** {entry['processed_at']}")

                with col2:
                    if st.button("🧠 Teste mich!", key=f"quiz_{entry['hash']}"):
                        st.session_state.quiz_target = entry
                        st.session_state.show_quiz = True

    def _get_all_entries(self) -> List[Dict]:
        """Hole alle Einträge aus der Datenbank"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT hash, title, expert_level, tags, processed_at, confidence, verification_status
            FROM knowledge_entries
            ORDER BY processed_at DESC
        """
        )

        entries = []
        for row in cursor.fetchall():
            entries.append(
                {
                    "hash": row[0],
                    "title": row[1],
                    "expert_level": row[2],
                    "tags": json.loads(row[3]),
                    "processed_at": row[4],
                    "confidence": row[5],
                    "verification_status": row[6],
                }
            )

        conn.close()
        return entries

    def _get_status_color(self, entry: Dict) -> str:
        """Gibt Status-Farbe zurück"""
        if entry["verification_status"] == "verified":
            return "✅"
        elif entry["verification_status"] == "pending":
            return "🟡"
        else:
            return "🔴"

    def render(self):
        """Haupt-Render-Methode"""
        st.set_page_config(page_title="🍷 Sommelier Weinregal", layout="wide")

        st.header("🍷 Sommelier Weinregal Dashboard")

        # Zeige Weinregal
        self.render_wine_shelf()

        # Quiz-Modus als Overlay
        if st.session_state.get("show_quiz", False):
            st.subheader("🧠 Verstehe-ich-es-Test")
            target = st.session_state.quiz_target
            st.write(f"📚 Teste dein Wissen über: **{target['title']}**")

            # Einfache Fragen
            questions = [
                f"Wie lautet der Titel dieser Ressource?",
                f"Was ist der Hash dieser Ressource?",
                f"Was ist das Expert-Level?",
            ]

            for i, question in enumerate(questions, 1):
                st.write(f"**Frage {i}:** {question}")
                st.text_input(f"Antwort {i}:", key=f"answer_{i}")

            if st.button("🔙 Zurück"):
                st.session_state.show_quiz = False
                st.session_state.quiz_target = None


# Haupt-Anwendung
if __name__ == "__main__":
    dashboard = SommelierDashboard()
    dashboard.render()
