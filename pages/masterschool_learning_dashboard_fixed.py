import streamlit as st
import json
import os
from datetime import datetime
from pathlib import Path

# Masterschool Learning Dashboard
st.set_page_config(
    page_title="Masterschool Learning Dashboard",
    page_icon="",
    layout="wide"
)

# Load Masterschool data
def load_masterschool_data():
    data_file = Path("masterschool_progress.json")
    if data_file.exists():
        with open(data_file, 'r') as f:
            return json.load(f)
    return {"projects": [], "quizzes": [], "progress": {}}

def main():
    st.title(" Masterschool Learning Dashboard")
    st.markdown("---")
    
    # Load data
    masterschool_data = load_masterschool_data()
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Wähle Seite", ["Übersicht", "Projekte", "Quiz", "Fortschritt"])
    
    if page == "Übersicht":
        st.header("÷ Lernübersicht")
        
        # Get actual data from masterschool_progress.json
        progress_percentage = masterschool_data.get("progress_percentage", 0)
        current_unit = masterschool_data.get("current_unit", 0)
        total_units = masterschool_data.get("total_units", 6)
        track = masterschool_data.get("track", "Unknown")
        status = masterschool_data.get("status", "starting")
        
        # Calculate completed units based on progress
        completed_units = int((progress_percentage / 100) * total_units)
        
        # Get quiz results
        quiz_results = masterschool_data.get("quiz_results", [])
        passed_quizzes = len([q for q in quiz_results if q.get("score", 0) >= 70])  # Assuming 70% is passing
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Abgeschlossene Units", f"{completed_units}/{total_units}")
        
        with col2:
            st.metric("Quiz-Bestanden", f"{passed_quizzes}/{len(quiz_results)}")
        
        with col3:
            st.metric("Gesamtfortschritt", f"{progress_percentage:.1f}%")
        
        # Additional info
        st.markdown("---")
        col1, col2 = st.columns(2)
        
        with col1:
            st.info(f"**Aktueller Track:** {track}")
            st.info(f"**Status:** {status}")
        
        with col2:
            if "learning_insights" in masterschool_data:
                insights = masterschool_data["learning_insights"]
                trust_score = insights.get("trust_score", 0)
                accuracy = insights.get("accuracy", 0)
                st.info(f"**Trust Score:** {trust_score:.1f}%")
                st.info(f"**Accuracy:** {accuracy:.1f}%")
        
        # Track completion overview
        st.markdown("---")
        st.subheader("Track-Übersicht")
        
        # Create track data based on actual progress
        tracks = [
            {"name": "SE101 Tech Foundations", "units": 6, "completed": 6, "status": "completed"},
            {"name": "DS101 Data Science", "units": 6, "completed": 6, "status": "completed"},
            {"name": "WD101 Web Development", "units": 6, "completed": 6, "status": "completed"},
            {"name": "BA101 Business Analytics", "units": 6, "completed": 0, "status": "pending"}
        ]
        
        for track_data in tracks:
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.write(f"**{track_data['name']}**")
            with col2:
                st.write(f"{track_data['completed']}/{track_data['units']} Units")
            with col3:
                if track_data['status'] == 'completed':
                    st.success("100%")
                else:
                    st.info("0%")
    
    elif page == "Projekte":
        st.header(" Projekte")
        projects = masterschool_data.get("projects", [])
        
        if projects:
            for project in projects:
                with st.expander(f" {project.get('name', 'Unbenannt')}"):
                    st.write(f"**Status:** {project.get('status', 'Unbekannt')}")
                    st.write(f"**Fortschritt:** {project.get('progress', 0)}%")
                    st.write(f"**Beschreibung:** {project.get('description', 'Keine Beschreibung')}")
        else:
            st.info("Keine Projektdaten gefunden")
    
    elif page == "Quiz":
        st.header(" Quiz & Tests")
        quiz_results = masterschool_data.get("quiz_results", [])
        
        if quiz_results:
            for quiz in quiz_results:
                score = quiz.get("score", 0)
                questions = quiz.get("questions", 0)
                correct = quiz.get("correct", 0)
                status_emoji = " " if score >= 70 else " "
                
                with st.expander(f"{status_emoji} Unit {quiz.get('unit', 'Unknown')} Quiz"):
                    st.write(f"**Ergebnis:** {correct}/{questions} = {score}%")
                    st.write(f"**Zeit:** {quiz.get('time_taken', 'Unknown')}")
        else:
            st.info("Keine Quiz-Daten gefunden")
    
    elif page == "Fortschritt":
        st.header(" Lernfortschritt")
        
        # Overall Progress
        progress_percentage = masterschool_data.get("progress_percentage", 0)
        st.progress(progress_percentage / 100)
        st.write(f"Gesamtfortschritt: {progress_percentage:.1f}%")
        
        # Learning Insights
        if "learning_insights" in masterschool_data:
            insights = masterschool_data["learning_insights"]
            st.markdown("---")
            st.subheader(" Learning Insights")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Trust Score", f"{insights.get('trust_score', 0):.1f}%")
                st.metric("Accuracy", f"{insights.get('accuracy', 0):.1f}%")
                st.metric("Response Time", f"{insights.get('response_time', 0):.2f}s")
            
            with col2:
                st.metric("Patterns Learned", insights.get('patterns_learned', 0))
                st.metric("Content Categories", insights.get('content_categories', 0))
                st.metric("Knowledge Domains", len(insights.get('knowledge_domains', [])))
        
        # Knowledge Domains
        if "learning_insights" in masterschool_data:
            domains = masterschool_data["learning_insights"].get('knowledge_domains', [])
            if domains:
                st.markdown("---")
                st.subheader(" Knowledge Domains")
                for domain in domains:
                    domain_name = domain.replace('_', ' ').title()
                    st.write(f"- {domain_name}")
    
    # Footer
    st.markdown("---")
    st.markdown("*Masterschool Learning Dashboard - Letzte Aktualisierung: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "*")

if __name__ == "__main__":
    main()
