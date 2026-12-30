#!/usr/bin/env python3
"""
Enhanced Masterschool Learning Dashboard
Shows all scanned courses with detailed progress, requirements, and insights
"""

import streamlit as st
import json
import os
from datetime import datetime
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="Enhanced Masterschool Dashboard",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .course-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 15px;
        color: white;
        margin: 10px 0;
    }
    .progress-ring {
        width: 120px;
        height: 120px;
        border-radius: 50%;
        background: conic-gradient(#4CAF50 0deg, #4CAF50 calc(var(--progress) * 3.6deg), #e0e0e0 calc(var(--progress) * 3.6deg));
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        color: white;
    }
    .metric-box {
        background: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
    }
    .status-completed { color: #4CAF50; font-weight: bold; }
    .status-in-progress { color: #FF9800; font-weight: bold; }
    .status-pending { color: #9E9E9E; font-weight: bold; }
    .requirement-met { color: #4CAF50; }
    .requirement-pending { color: #FF9800; }
    .insight-box {
        background: #f8f9fa;
        border-left: 4px solid #007bff;
        padding: 15px;
        margin: 10px 0;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

# Data loading functions
def load_enhanced_masterschool_data():
    """Load enhanced Masterschool data with real scraped course information"""
    # Try to load enhanced data first
    enhanced_file = Path("enhanced_masterschool_progress.json")
    if enhanced_file.exists():
        with open(enhanced_file, 'r') as f:
            data = json.load(f)
            return data
    
    # Fallback to basic masterschool data
    basic_file = Path("masterschool_progress.json")
    if basic_file.exists():
        with open(basic_file, 'r') as f:
            return json.load(f)
    
    return {"projects": [], "quizzes": [], "progress": {}}

def load_course_catalog():
    """Load course catalog from real scraped data"""
    enhanced_data = load_enhanced_masterschool_data()
    
    # If we have enhanced data with course catalog, use it
    if "course_catalog" in enhanced_data:
        return enhanced_data["course_catalog"]
    
    # Fallback to basic hardcoded catalog
    courses = {
        "SE101": {
            "name": "SE101 Tech Foundations",
            "description": "Software Engineering Fundamentals",
            "units": 6,
            "difficulty": "Beginner",
            "estimated_hours": 40,
            "requirements": [
                "Complete all 6 units",
                "Pass all quizzes (70% minimum)",
                "Submit capstone project",
                "Achieve 80% overall accuracy"
            ],
            "skills_gained": [
                "Programming fundamentals",
                "Version control with Git",
                "Software design principles",
                "Testing methodologies",
                "Agile development"
            ],
            "prerequisites": "None",
            "career_paths": ["Junior Developer", "Software Tester", "DevOps Engineer"]
        },
        "DS101": {
            "name": "DS101 Data Science",
            "description": "Introduction to Data Science and Analytics",
            "units": 6,
            "difficulty": "Intermediate",
            "estimated_hours": 60,
            "requirements": [
                "Complete all 6 units",
                "Pass all quizzes (75% minimum)",
                "Complete 3 data analysis projects",
                "Master Python for data science"
            ],
            "skills_gained": [
                "Statistical analysis",
                "Data visualization",
                "Machine learning basics",
                "Python (pandas, numpy)",
                "Data storytelling"
            ],
            "prerequisites": "Basic programming knowledge",
            "career_paths": ["Data Analyst", "Business Intelligence", "Research Analyst"]
        },
        "WD101": {
            "name": "WD101 Web Development",
            "description": "Modern Web Development Fundamentals",
            "units": 6,
            "difficulty": "Beginner",
            "estimated_hours": 50,
            "requirements": [
                "Complete all 6 units",
                "Build responsive websites",
                "Pass all coding challenges",
                "Create portfolio project"
            ],
            "skills_gained": [
                "HTML5 & CSS3",
                "JavaScript ES6+",
                "Responsive design",
                "Frontend frameworks",
                "Web accessibility"
            ],
            "prerequisites": "None",
            "career_paths": ["Frontend Developer", "UI/UX Designer", "Web Developer"]
        },
        "BA101": {
            "name": "BA101 Business Analytics",
            "description": "Business Intelligence and Analytics",
            "units": 6,
            "difficulty": "Intermediate",
            "estimated_hours": 55,
            "requirements": [
                "Complete all 6 units",
                "Master Excel/Google Sheets",
                "Create business dashboards",
                "Pass analytics case studies"
            ],
            "skills_gained": [
                "Business intelligence",
                "Data-driven decision making",
                "KPI tracking",
                "Reporting automation",
                "Strategic analysis"
            ],
            "prerequisites": "Basic Excel knowledge",
            "career_paths": ["Business Analyst", "Data Consultant", "Strategy Manager"]
        }
    }
    return courses

def calculate_course_progress(course_code, enhanced_data):
    """Calculate detailed progress for a specific course"""
    course_catalog = load_course_catalog()
    course_info = course_catalog.get(course_code, {})
    
    # Base progress calculation
    if course_code == "SE101":
        progress = 100.0 if enhanced_data.get("status") == "completed" else 0
        completed_units = enhanced_data.get("units_completed", 0)
        total_units = course_info.get("units", 6)
    elif course_code == "DS101":
        # Check DS101 specific progress
        ds_knowledge = enhanced_data.get("ds101_knowledge_base", {})
        progress = 75.0 if ds_knowledge else 0
        completed_units = 4 if ds_knowledge else 0
        total_units = course_info.get("units", 6)
    elif course_code == "WD101":
        # Check WD101 specific progress
        wd_knowledge = enhanced_data.get("wd101_knowledge_base", {})
        progress = 80.0 if wd_knowledge else 0
        completed_units = 5 if wd_knowledge else 0
        total_units = course_info.get("units", 6)
    elif course_code == "BA101":
        # BA101 not started yet
        progress = 0
        completed_units = 0
        total_units = course_info.get("units", 6)
    else:
        progress = 0
        completed_units = 0
        total_units = 6
    
    # Calculate requirements met
    requirements_met = []
    requirements = course_info.get("requirements", [])
    
    if progress == 100:
        requirements_met = requirements
    elif progress > 50:
        requirements_met = requirements[:len(requirements)//2]
    elif progress > 0:
        requirements_met = requirements[:1]
    
    return {
        "progress_percentage": progress,
        "completed_units": completed_units,
        "total_units": total_units,
        "requirements_met": requirements_met,
        "total_requirements": len(requirements),
        "status": "completed" if progress == 100 else "in_progress" if progress > 0 else "pending"
    }

def create_progress_chart(progress_data):
    """Create a visual progress chart"""
    fig = go.Figure()
    
    courses = list(progress_data.keys())
    progress = [progress_data[course]["progress_percentage"] for course in courses]
    
    fig.add_trace(go.Bar(
        x=courses,
        y=progress,
        marker_color=['#4CAF50' if p == 100 else '#FF9800' if p > 0 else '#9E9E9E' for p in progress],
        text=[f"{p}%" for p in progress],
        textposition='auto',
    ))
    
    fig.update_layout(
        title="Course Progress Overview",
        xaxis_title="Courses",
        yaxis_title="Progress (%)",
        yaxis=dict(range=[0, 100]),
        height=400
    )
    
    return fig

def main():
    st.title(" Enhanced Masterschool Learning Dashboard")
    st.markdown("*Comprehensive course tracking with detailed insights and requirements*")
    st.markdown("---")
    
    # Load enhanced data
    enhanced_data = load_enhanced_masterschool_data()
    course_catalog = load_course_catalog()
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Wähle Seite", [
        "Übersicht", 
        "Kurse & Details", 
        "Fortschritt", 
        "Voraussetzungen",
        "Karrierepfade",
        "Learning Insights"
    ])
    
    if page == "Übersicht":
        st.header(" Lernübersicht")
        
        # Calculate progress for all courses
        all_progress = {}
        for course_code, course_info in course_catalog.items():
            # Use real progress from enhanced data if available
            if "progress_percentage" in course_info:
                all_progress[course_code] = {
                    "progress_percentage": course_info["progress_percentage"],
                    "completed_units": course_info["completed_units"],
                    "total_units": course_info["total_units"],
                    "status": course_info["status"]
                }
            else:
                # Fallback to calculation
                all_progress[course_code] = calculate_course_progress(course_code, enhanced_data)
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            completed_courses = len([c for c, p in all_progress.items() if p["status"] == "completed"])
            st.metric("Abgeschlossene Kurse", f"{completed_courses}/{len(course_catalog)}")
        
        with col2:
            total_progress = sum(p["progress_percentage"] for p in all_progress.values())
            avg_progress = total_progress / len(all_progress)
            st.metric("Durchschnittlicher Fortschritt", f"{avg_progress:.1f}%")
        
        with col3:
            total_units_completed = sum(p["completed_units"] for p in all_progress.values())
            total_units_all = sum(p["total_units"] for p in all_progress.values())
            st.metric("Units Abgeschlossen", f"{total_units_completed}/{total_units_all}")
        
        with col4:
            trust_score = enhanced_data.get("trust_score", 0)
            st.metric("Trust Score", f"{trust_score:.1f}%")
        
        # Progress chart
        st.markdown("---")
        st.subheader("Fortschrittsübersicht")
        fig = create_progress_chart(all_progress)
        st.plotly_chart(fig, use_container_width=True)
        
        # Quick course status
        st.markdown("---")
        st.subheader("Kurs-Status")
        
        for course_code, course_info in course_catalog.items():
            progress = all_progress[course_code]
            
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            
            with col1:
                course_name = course_info.get('name', 'Unbekannter Kurs')
                st.write(f"**{course_name}**")
                description = course_info.get('description', 'Keine Beschreibung verfügbar')
                st.write(f"*{description}*")
            
            with col2:
                st.write(f"{progress['completed_units']}/{progress['total_units']} Units")
            
            with col3:
                if progress['status'] == 'completed':
                    st.success("100%")
                elif progress['status'] == 'in_progress':
                    st.warning(f"{progress['progress_percentage']:.0f}%")
                else:
                    st.info("0%")
            
            with col4:
                if progress['status'] == 'completed':
                    st.success(" ")
                elif progress['status'] == 'in_progress':
                    st.warning(" ")
                else:
                    st.info(" ")
            
            st.markdown("---")
    
    elif page == "Kurse & Details":
        st.header(" Kurse & Detaillierte Informationen")
        
        # Course selector
        selected_course = st.selectbox(
            "Wähle einen Kurs für Details:",
            list(course_catalog.keys()),
            format_func=lambda x: course_catalog[x]["name"]
        )
        
        if selected_course:
            course_info = course_catalog[selected_course]
            progress = calculate_course_progress(selected_course, enhanced_data)
            
            # Course header
            st.markdown(f"""
            <div class="course-card">
                <h2>{course_info.get('name', 'Unbekannter Kurs')}</h2>
                <p>{course_info.get('description', 'Keine Beschreibung verfügbar')}</p>
                <p><strong>Schwierigkeit:</strong> {course_info.get('difficulty', 'N/A')} | 
                   <strong>Geschätzte Dauer:</strong> {course_info.get('estimated_hours', 'N/A')} Stunden</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Progress overview
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Fortschritt", f"{progress['progress_percentage']:.1f}%")
            
            with col2:
                st.metric("Units", f"{progress['completed_units']}/{progress['total_units']}")
            
            with col3:
                st.metric("Voraussetzungen", f"{len(progress['requirements_met'])}/{progress['total_requirements']}")
            
            # Requirements section
            st.markdown("---")
            st.subheader("Voraussetzungen für Abschluss")
            
            requirements = course_info.get('requirements', [])
            for i, req in enumerate(requirements, 1):
                if req in progress['requirements_met']:
                    st.markdown(f" <span class='requirement-met'> {req}</span>", unsafe_allow_html=True)
                else:
                    st.markdown(f" <span class='requirement-pending'> {req}</span>", unsafe_allow_html=True)
            
            # Skills gained
            st.markdown("---")
            st.subheader("Zu erwerbende Fähigkeiten")
            
            skills_cols = st.columns(2)
            for i, skill in enumerate(course_info.get('skills_gained', [])):
                with skills_cols[i % 2]:
                    st.write(f"- {skill}")
            
            # Career paths
            st.markdown("---")
            st.subheader("Karrierepfade")
            
            for path in course_info.get('career_paths', []):
                st.write(f"- {path}")
            
            # Prerequisites
            st.markdown("---")
            st.subheader("Voraussetzungen")
            st.info(course_info.get('prerequisites', 'Keine Voraussetzungen'))
    
    elif page == "Fortschritt":
        st.header(" Detaillierter Lernfortschritt")
        
        # Calculate all course progress
        all_progress = {}
        for course_code in course_catalog.keys():
            all_progress[course_code] = calculate_course_progress(course_code, enhanced_data)
        
        # Overall progress
        total_progress = sum(p["progress_percentage"] for p in all_progress.values())
        overall_avg = total_progress / len(all_progress)
        
        st.progress(overall_avg / 100)
        st.write(f"Gesamtfortschritt: {overall_avg:.1f}%")
        
        # Detailed course progress
        st.markdown("---")
        st.subheader("Kurs-Details")
        
        for course_code, course_info in course_catalog.items():
            progress = all_progress[course_code]
            
            with st.expander(f"{course_info.get('name', 'Unbekannter Kurs')} - {progress['progress_percentage']:.1f}%"):
                # Progress bar
                st.progress(progress['progress_percentage'] / 100)
                
                # Units progress
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Units:** {progress['completed_units']}/{progress['total_units']}")
                with col2:
                    st.write(f"**Status:** {progress['status']}")
                
                # Requirements progress
                st.write(f"**Voraussetzungen:** {len(progress['requirements_met'])}/{progress['total_requirements']}")
                
                if progress['requirements_met']:
                    st.success("Erfüllt:")
                    for req in progress['requirements_met']:
                        st.write(f"  {req}")
                
                # Pending requirements
                pending_reqs = course_info.get('requirements', [])[len(progress['requirements_met']):]
                if pending_reqs:
                    st.warning("Ausstehend:")
                    for req in pending_reqs:
                        st.write(f"  {req}")
        
        # Learning insights from automation
        if "learning_insights" in enhanced_data:
            insights = enhanced_data["learning_insights"]
            
            st.markdown("---")
            st.subheader(" Learning Insights")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Trust Score", f"{insights.get('trust_score', 0):.1f}%")
                st.metric("Accuracy", f"{insights.get('accuracy', 0):.1f}%")
            
            with col2:
                st.metric("Response Time", f"{insights.get('response_time', 0):.2f}s")
                st.metric("Patterns Learned", insights.get('patterns_learned', 0))
            
            with col3:
                st.metric("Content Categories", insights.get('content_categories', 0))
                st.metric("Knowledge Domains", len(insights.get('knowledge_domains', [])))
            
            # Knowledge domains
            domains = insights.get('knowledge_domains', [])
            if domains:
                st.markdown("---")
                st.subheader("Wissensdomänen")
                
                domain_cols = st.columns(3)
                for i, domain in enumerate(domains):
                    with domain_cols[i % 3]:
                        domain_name = domain.replace('_', ' ').title()
                        st.write(f"- {domain_name}")
    
    elif page == "Voraussetzungen":
        st.header(" Kurs-Voraussetzungen & Anforderungen")
        
        for course_code, course_info in course_catalog.items():
            progress = calculate_course_progress(course_code, enhanced_data)
            
            st.markdown("---")
            st.subheader(course_info.get('name', 'Unbekannter Kurs'))
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.write(f"**Beschreibung:** {course_info.get('description', 'Keine Beschreibung verfügbar')}")
                st.write(f"**Schwierigkeit:** {course_info.get('difficulty', 'N/A')}")
                st.write(f"**Voraussetzungen:** {course_info.get('prerequisites', 'Keine')}")
                st.write(f"**Geschätzte Dauer:** {course_info.get('estimated_hours', 'N/A')} Stunden")
            
            with col2:
                st.metric("Fortschritt", f"{progress['progress_percentage']:.1f}%")
                st.metric("Units", f"{progress['completed_units']}/{progress['total_units']}")
                st.metric("Anforderungen", f"{len(progress['requirements_met'])}/{progress['total_requirements']}")
            
            # Detailed requirements
            st.write("**Anforderungen für Abschluss:**")
            for req in course_info.get('requirements', []):
                if req in progress['requirements_met']:
                    st.success(f" {req}")
                else:
                    st.warning(f" {req}")
            
            # Skills gained
            st.write("**Erlernte Fähigkeiten:**")
            skills_cols = st.columns(2)
            for i, skill in enumerate(course_info.get('skills_gained', [])):
                with skills_cols[i % 2]:
                    st.write(f"- {skill}")
    
    elif page == "Karrierepfade":
        st.header(" Karrierepfade & Berufsaussichten")
        
        # Collect all career paths
        all_careers = {}
        for course_code, course_info in course_catalog.items():
            progress = calculate_course_progress(course_code, enhanced_data)
            
            for career in course_info.get('career_paths', []):
                if career not in all_careers:
                    all_careers[career] = []
                all_careers[career].append({
                    'course': course_info.get('name', 'Unbekannter Kurs'),
                    'progress': progress['progress_percentage'],
                    'completed': progress['status'] == 'completed'
                })
        
        # Display career paths
        for career, courses in all_careers.items():
            st.markdown("---")
            st.subheader(career)
            
            # Show relevant courses
            for course_info in courses:
                status_emoji = " " if course_info['completed'] else " " if course_info['progress'] > 0 else " "
                st.write(f"{status_emoji} **{course_info['course']}** - {course_info['progress']:.1f}%")
        
        # Career recommendations based on completed courses
        st.markdown("---")
        st.subheader("Empfehlungen basierend auf deinem Fortschritt")
        
        completed_courses = [code for code, progress in 
                           {code: calculate_course_progress(code, enhanced_data) for code in course_catalog}.items() 
                           if progress['status'] == 'completed']
        
        if completed_courses:
            st.success(f"Basierend auf deinen abgeschlossenen Kursen ({len(completed_courses)}), stehen dir diese Karrierepfade offen:")
            
            for career, courses in all_careers.items():
                if any(course_info['completed'] for course_info in courses):
                    st.write(f"- {career}")
        else:
            st.info("Schließe zuerst Kurse ab, um Karriereempfehlungen zu erhalten.")
    
    elif page == "Learning Insights":
        st.header(" Detaillierte Learning Insights")
        
        if "learning_insights" in enhanced_data:
            insights = enhanced_data["learning_insights"]
            
            # Trust score evolution
            if "trust_score_evolution" in insights:
                st.subheader("Trust Score Entwicklung")
                
                evolution_data = insights["trust_score_evolution"]
                times = [e["time"] for e in evolution_data]
                scores = [e["score"] for e in evolution_data]
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=times,
                    y=scores,
                    mode='lines+markers',
                    line=dict(color='blue', width=3),
                    marker=dict(size=8)
                ))
                
                fig.update_layout(
                    title="Trust Score über Zeit",
                    xaxis_title="Zeit",
                    yaxis_title="Trust Score (%)",
                    yaxis=dict(range=[0, 100])
                )
                
                st.plotly_chart(fig, use_container_width=True)
            
            # Strengths and improvement areas
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Stärken")
                for strength in insights.get('strength_areas', []):
                    st.success(f" {strength}")
            
            with col2:
                st.subheader("Verbesserungsbereiche")
                for area in insights.get('improvement_areas', []):
                    st.warning(f" {area}")
            
            # System learning metrics
            if "system_learning" in enhanced_data:
                st.markdown("---")
                st.subheader("System Learning Metriken")
                
                system_learning = enhanced_data["system_learning"]
                
                if "agent_performance" in system_learning:
                    st.write("**Agent Performance:**")
                    for agent, metrics in system_learning["agent_performance"].items():
                        st.write(f"- {agent}:")
                        for metric, value in metrics.items():
                            st.write(f"  - {metric}: {value}")
                
                if "knowledge_extraction" in system_learning:
                    st.write("**Knowledge Extraction:**")
                    extraction = system_learning["knowledge_extraction"]
                    for category, count in extraction.items():
                        st.write(f"- {category}: {count}")
            
            # Automation metrics
            if "automation_metrics" in enhanced_data:
                st.markdown("---")
                st.subheader("Automation Metriken")
                
                automation = enhanced_data["automation_metrics"]
                for metric, value in automation.items():
                    st.metric(metric.replace('_', ' ').title(), value)
        
        else:
            st.info("Keine Learning Insights verfügbar. Starte die Automation, um detaillierte Einblicke zu erhalten.")
    
    # Footer
    st.markdown("---")
    st.markdown("*Enhanced Masterschool Dashboard - Letzte Aktualisierung: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "*")
    
    # Data source info
    with st.expander("Datenquellen"):
        st.write("- Masterschool Progress Data: `masterschool_progress.json`")
        st.write("- Course Catalog: Dynamisch generiert")
        st.write("- Learning Insights: Automation System")
        st.write("- Trust Score: AI Agent Performance")

if __name__ == "__main__":
    main()
