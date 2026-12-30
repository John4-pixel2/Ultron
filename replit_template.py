#!/usr/bin/env python3
"""
🍷 Master Sommelier - Replit Template
Instant collaborative AI development environment
"""

import streamlit as st
import sys
import json
from datetime import datetime
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

# Import Master Sommelier components
try:
    from src.ui.notegpt_chat import NotegptChatInterface
    from src.ai.agents.master_sommelier import master_sommelier
    from src.core.knowledge.centralized_manager import knowledge_manager
except ImportError as e:
    st.error(f"🚨 Import Error: {e}")
    st.error("Please ensure Master Sommelier components are available")
    st.stop()

class ReplitCollaborationManager:
    """Manage Replit collaboration features"""
    
    def __init__(self):
        self.active_sessions = {}
        self.templates = self._load_templates()
        self.community_projects = []
    
    def _load_templates(self):
        """Load available templates"""
        return {
            "basic_chatbot": {
                "name": "💬 Basic Chatbot",
                "description": "Simple chatbot with Master Sommelier AI",
                "difficulty": "Beginner",
                "setup_time": "2 minutes",
                "features": ["Chat interface", "Basic AI responses", "Knowledge search"]
            },
            "dashboard_full": {
                "name": "🍷 Full Dashboard",
                "description": "Complete dashboard with proactive insights",
                "difficulty": "Intermediate",
                "setup_time": "5 minutes",
                "features": ["Proactive analysis", "Knowledge base", "Project context", "Chat integration"]
            },
            "security_analyzer": {
                "name": "🔒 Security Analyzer",
                "description": "Security-focused analysis with Master Sommelier",
                "difficulty": "Advanced",
                "setup_time": "3 minutes",
                "features": ["Security scanning", "Vulnerability detection", "Best practices", "Compliance checking"]
            },
            "code_reviewer": {
                "name": "🔍 Code Reviewer",
                "description": "Automated code review with Master Sommelier",
                "difficulty": "Intermediate",
                "setup_time": "4 minutes",
                "features": ["Code quality analysis", "Best practices", "Performance suggestions", "Documentation checks"]
            }
        }
    
    def create_session(self, session_name, host_name):
        """Create a new collaboration session"""
        session_id = f"session_{len(self.active_sessions) + 1}"
        self.active_sessions[session_id] = {
            "id": session_id,
            "name": session_name,
            "host": host_name,
            "users": [host_name],
            "created_at": datetime.now(),
            "status": "active",
            "messages": []
        }
        return session_id
    
    def get_session(self, session_id):
        """Get session details"""
        return self.active_sessions.get(session_id)
    
    def add_message(self, session_id, user, message):
        """Add message to session"""
        if session_id in self.active_sessions:
            self.active_sessions[session_id]["messages"].append({
                "user": user,
                "message": message,
                "timestamp": datetime.now()
            })

def main():
    """Main Replit application"""
    st.set_page_config(
        page_title="🍷 Master Sommelier - Replit",
        page_icon="🍷",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for Replit
    st.markdown("""
    <style>
        .replit-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 2rem;
            border-radius: 15px;
            text-align: center;
            margin-bottom: 2rem;
        }
        .template-card {
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 10px;
            padding: 1.5rem;
            margin: 1rem 0;
            transition: transform 0.2s;
        }
        .template-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }
        .session-card {
            background: #e3f2fd;
            border: 1px solid #3b82f6;
            border-radius: 10px;
            padding: 1rem;
            margin: 1rem 0;
            color: white;
        }
        .feature-badge {
            background: #28a745;
            color: white;
            padding: 0.25rem 0.5rem;
            border-radius: 5px;
            font-size: 0.8rem;
            margin: 0.25rem;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Initialize collaboration manager
    if 'collaboration' not in st.session_state:
        st.session_state.collaboration = ReplitCollaborationManager()
    
    collab = st.session_state.collaboration
    
    # Header
    st.markdown("""
    <div class="replit-header">
        <h1>🍷 Master Sommelier on Replit</h1>
        <p>Instant Collaborative AI Development Environment</p>
        <p>🌐 Zero Setup • 👥 Real-time Collaboration • 🚀 One-click Sharing</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Main navigation
    page = st.sidebar.selectbox("🧭 Navigate", [
        "🏠 Home",
        "📚 Templates",
        "👥 Collaboration",
        "💬 Chat Interface",
        "🍷 Dashboard",
        "🌐 Community"
    ])
    
    if page == "🏠 Home":
        show_home(collab)
    elif page == "📚 Templates":
        show_templates(collab)
    elif page == "👥 Collaboration":
        show_collaboration(collab)
    elif page == "💬 Chat Interface":
        show_chat_interface()
    elif page == "🍷 Dashboard":
        show_dashboard()
    elif page == "🌐 Community":
        show_community(collab)

def show_home(collab):
    """Show home page"""
    st.header("🏠 Welcome to Master Sommelier on Replit")
    
    # Quick stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📚 Templates", len(collab.templates))
    
    with col2:
        st.metric("👥 Active Sessions", len(collab.active_sessions))
    
    with col3:
        st.metric("🍷 AI Features", "Proactive + Chat + Knowledge")
    
    with col4:
        st.metric("🌐 Community", "Growing Fast")
    
    # Quick actions
    st.markdown("### 🚀 Quick Start")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📚 Browse Templates", type="primary", use_container_width=True):
            st.rerun()
    
    with col2:
        if st.button("👥 Start Collaboration", type="secondary", use_container_width=True):
            st.rerun()
    
    with col3:
        if st.button("💬 Open Chat", type="secondary", use_container_width=True):
            st.rerun()
    
    # Featured projects
    st.markdown("### 🌟 Featured Projects")
    
    featured = [
        {
            "title": "AI Code Reviewer",
            "description": "Automated code review with Master Sommelier",
            "author": "dev_master",
            "stars": 42,
            "forks": 8
        },
        {
            "title": "Security Scanner",
            "description": "Security vulnerability scanner",
            "author": "security_expert",
            "stars": 38,
            "forks": 12
        }
    ]
    
    for project in featured:
        with st.expander(f"🌟 {project['title']}"):
            st.markdown(f"**{project['description']}**")
            st.markdown(f"**Author:** {project['author']}")
            st.markdown(f"**⭐ Stars:** {project['stars']} | **🔱 Forks:** {project['forks']}")
            
            if st.button(f"🚀 Use This Project", key=f"featured_{project['title']}"):
                st.success(f"Loading {project['title']}...")

def show_templates(collab):
    """Show available templates"""
    st.header("📚 Master Sommelier Templates")
    
    # Template categories
    category = st.selectbox("📂 Filter by Category:", [
        "All Templates",
        "Beginner",
        "Intermediate", 
        "Advanced"
    ])
    
    # Display templates
    for template_id, template in collab.templates.items():
        if category != "All Templates" and template['difficulty'] != category:
            continue
        
        with st.expander(f"{template['name']} ({template['difficulty']})"):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**{template['description']}**")
                st.markdown(f"**⏱️ Setup Time:** {template['setup_time']}")
                
                st.markdown("**🎯 Features:**")
                for feature in template['features']:
                    st.markdown(f"• {feature}")
            
            with col2:
                if st.button("🚀 Use Template", type="primary", use_container_width=True):
                    st.success(f"Creating {template['name']}...")
                    st.info("Template would be created in a new Replit")
                    
                    # Show template details
                    st.json(template)

def show_collaboration(collab):
    """Show collaboration features"""
    st.header("👥 Real-time Collaboration")
    
    # Create new session
    st.markdown("### 🆕 Create New Session")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        session_name = st.text_input("Session Name", placeholder="e.g., Code Review Session")
    
    with col2:
        host_name = st.text_input("Your Name", placeholder="e.g., John Doe")
    
    with col3:
        if st.button("🚀 Create Session", type="primary"):
            if session_name and host_name:
                session_id = collab.create_session(session_name, host_name)
                st.success(f"Session created: {session_id}")
                st.rerun()
    
    # Active sessions
    if collab.active_sessions:
        st.markdown("### 🔄 Active Sessions")
        
        for session_id, session in collab.active_sessions.items():
            with st.expander(f"👥 {session['name']} ({len(session['users'])} users)"):
                st.markdown(f"**Host:** {session['host']}")
                st.markdown(f"**Created:** {session['created_at'].strftime('%H:%M')}")
                st.markdown(f"**Status:** {session['status']}")
                
                # Join session button
                if st.button("👥 Join Session", key=f"join_{session_id}"):
                    user_name = st.text_input("Your Name:", key=f"name_{session_id}")
                    if user_name:
                        collab.add_message(session_id, user_name, f"{user_name} joined the session")
                        st.success(f"Joined {session['name']}!")
                
                # Session chat
                if session['messages']:
                    st.markdown("**💬 Chat:**")
                    for msg in session['messages'][-5:]:  # Show last 5 messages
                        st.markdown(f"**{msg['user']}:** {msg['message']}")
    else:
        st.info("No active sessions. Create one to get started!")

def show_chat_interface():
    """Show chat interface"""
    st.header("💬 Master Sommelier Chat")
    
    # Initialize chat interface
    try:
        chat_app = NotegptChatInterface()
        chat_app.run()
    except Exception as e:
        st.error(f"Error loading chat interface: {e}")
        st.info("Chat interface requires full Master Sommelier setup")

def show_dashboard():
    """Show dashboard"""
    st.header("🍷 Master Sommelier Dashboard")
    
    try:
        # Get dashboard data
        dashboard_data = master_sommelier.get_dashboard_data()
        
        # Project context
        st.markdown("### 🧠 Project Context")
        context = dashboard_data['project_context']
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("📁 Project Size", context.get('project_size', 'Unknown'))
        
        with col2:
            st.metric("🐍 Python Files", context.get('python_files', 0))
        
        with col3:
            st.metric("🛠️ Tech Stack", len(context.get('tech_stack', [])))
        
        # Knowledge base stats
        st.markdown("### 📊 Knowledge Base")
        stats = dashboard_data['knowledge_stats']
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("📚 Total Entries", stats.get('total_entries', 0))
        
        with col2:
            st.metric("📈 Avg Confidence", f"{stats.get('average_confidence', 0):.2f}")
        
        with col3:
            st.metric("🕐 Recent (7d)", stats.get('recent_entries', 0))
        
        with col4:
            st.metric("📂 Categories", len(stats.get('by_category', {})))
        
        # Quick actions
        st.markdown("### 🚀 Quick Actions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔄 Generate Insights", type="primary"):
                with st.spinner("Generating insights..."):
                    # This would trigger the actual insight generation
                    st.success("Insights generated! (Full version required)")
        
        with col2:
            if st.button("🔍 Search Knowledge", type="secondary"):
                st.info("Knowledge search available in full version")
        
    except Exception as e:
        st.error(f"Error loading dashboard: {e}")
        st.info("Dashboard requires full Master Sommelier setup")

def show_community(collab):
    """Show community features"""
    st.header("🌐 Master Sommelier Community")
    
    # Community stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("👥 Active Users", "1,247")
    
    with col2:
        st.metric("📚 Templates Created", "89")
    
    with col3:
        st.metric("🌟 Projects Shared", "156")
    
    with col4:
        st.metric("💬 Discussions", "423")
    
    # Community showcase
    st.markdown("### 🌟 Community Showcase")
    
    # Submit project
    st.markdown("#### 📝 Submit Your Project")
    
    with st.form("submit_project"):
        col1, col2 = st.columns(2)
        
        with col1:
            project_title = st.text_input("Project Title")
            project_desc = st.text_area("Description")
            project_tags = st.text_input("Tags (comma-separated)")
        
        with col2:
            project_url = st.text_input("Replit URL")
            submitted = st.form_submit_button("📝 Submit Project")
        
        if submitted:
            st.success("Project submitted to community showcase!")
    
    # Community challenges
    st.markdown("### 🏆 Community Challenges")
    
    challenges = [
        {
            "title": "Build a Chatbot",
            "description": "Create a chatbot using Master Sommelier",
            "deadline": "7 days",
            "participants": 23,
            "prize": "Master Sommelier Pro Features"
        },
        {
            "title": "Security Challenge",
            "description": "Find and fix security vulnerabilities",
            "deadline": "14 days", 
            "participants": 15,
            "prize": "Security Expert Badge"
        }
    ]
    
    for challenge in challenges:
        with st.expander(f"🏆 {challenge['title']}"):
            st.markdown(f"**{challenge['description']}**")
            st.markdown(f"**⏰ Deadline:** {challenge['deadline']}")
            st.markdown(f"**👥 Participants:** {challenge['participants']}")
            st.markdown(f"**🎁 Prize:** {challenge['prize']}")
            
            if st.button(f"🚀 Join Challenge", key=f"challenge_{challenge['title']}"):
                st.success(f"Joined {challenge['title']}!")

if __name__ == "__main__":
    main()
