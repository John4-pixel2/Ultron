"""
💬 CONSOLIDATED AGENT HUB DASHBOARD
Unified Agent Communication & Task Delegation Platform

Consolidated from:
- ai_agents.py (base)
- orchestrator_chat.py (orchestrator communication)
- file_upload.py (file operations)
- harvester_dashboard.py (data harvesting)
"""

import asyncio
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

import streamlit as st

# Add Advanced Chatbubble
try:
    from src.ui.advanced_chatbubble_system import port_chatbubble_manager
except ImportError:
    port_chatbubble_manager = None

# Add Developer Chatbubble
try:
    from src.ui.chatbubble_integration import add_chatbubble_to_page, inject_global_styles
except ImportError:
    add_chatbubble_to_page = None
    inject_global_styles = None

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Load environment variables
from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env.development")
load_dotenv(PROJECT_ROOT / ".env")

# Page configuration
st.set_page_config(
    page_title="💬 Agent Hub Dashboard",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for modern design
st.markdown("""
<style>
.agent-hub-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 2rem;
    border-radius: 10px;
    color: white;
    margin-bottom: 2rem;
    text-align: center;
}

.agent-chat {
    background: white;
    border: 1px solid #e1e5e9;
    border-radius: 8px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    min-height: 200px;
}

.agent-status {
    display: inline-block;
    padding: 0.25rem 0.75rem;
    border-radius: 20px;
    font-size: 0.875rem;
    font-weight: 600;
    margin-left: 0.5rem;
}

.status-online { background: #28a745; color: white; }
.status-busy { background: #ffc107; color: black; }
.status-offline { background: #dc3545; color: white; }

.file-upload-area {
    background: #f8f9fa;
    border: 2px dashed #dee2e6;
    border-radius: 8px;
    padding: 2rem;
    text-align: center;
    margin: 1rem 0;
}

.task-delegation {
    background: #e8f5e8;
    border-left: 4px solid #667eea;
    padding: 1rem;
    margin: 0.5rem 0;
    border-radius: 4px;
}
</style>
""", unsafe_allow_html=True)

# Import ai_agents components
try:
    from pages.ai_agents import AIDeveloperTeam, SECURE_CHATBOT_AVAILABLE
    AI_AGENTS_AVAILABLE = True
except ImportError:
    AI_AGENTS_AVAILABLE = False

# Import orchestrator_chat components
try:
    from pages.orchestrator_chat import show_orchestrator_chat
    ORCHESTRATOR_AVAILABLE = True
except ImportError:
    ORCHESTRATOR_AVAILABLE = False

# Import file_upload components
try:
    from file_upload_system import render_file_upload_interface
    FILE_UPLOAD_AVAILABLE = True
except ImportError:
    FILE_UPLOAD_AVAILABLE = False

# Import harvester_dashboard components
try:
    from pages.harvester_dashboard import HarvesterFileIntelligence
    HARVESTER_AVAILABLE = True
except ImportError:
    HARVESTER_AVAILABLE = False

# Initialize session state
if "agent_hub_data" not in st.session_state:
    st.session_state.agent_hub_data = {
        "active_agents": [
            {
                "id": "secure_chatbot",
                "name": "🛡️ Secure AI Chatbot",
                "role": "Security & Privacy",
                "status": "online",
                "capabilities": "Threat detection, Secure conversations, Incident reporting",
                "last_active": datetime.now() - timedelta(minutes=3),
                "messages": 127
            },
            {
                "id": "cognitive_agent",
                "name": "🧠 Cognitive Reasoning Agent",
                "role": "Problem Analysis",
                "status": "busy",
                "capabilities": "Pattern recognition, Root cause analysis, Solution generation",
                "last_active": datetime.now() - timedelta(minutes=1),
                "messages": 89
            },
            {
                "id": "harvester_agent",
                "name": "🌾 Harvester Agent",
                "role": "Data Collection",
                "status": "online",
                "capabilities": "Web scraping, Data extraction, Knowledge building",
                "last_active": datetime.now() - timedelta(minutes=15),
                "messages": 234
            },
            {
                "id": "orchestrator",
                "name": "🎭 AI Orchestrator",
                "role": "Swarm Coordination",
                "status": "online",
                "capabilities": "Task distribution, Agent coordination, Performance optimization",
                "last_active": datetime.now() - timedelta(minutes=5),
                "messages": 156
            }
        ],
        "task_queue": [
            {
                "id": "task_001",
                "title": "Analyze network connectivity issues",
                "assigned_to": "cognitive_agent",
                "priority": "high",
                "status": "in_progress",
                "created_at": datetime.now() - timedelta(hours=2),
                "description": "Investigate recurring timeout patterns and suggest solutions"
            },
            {
                "id": "task_002", 
                "title": "Harvest masterschool course data",
                "assigned_to": "harvester_agent",
                "priority": "medium",
                "status": "pending",
                "created_at": datetime.now() - timedelta(hours=4),
                "description": "Extract course content and quiz questions for automation"
            },
            {
                "id": "task_003",
                "title": "Security audit of user permissions",
                "assigned_to": "secure_chatbot", 
                "priority": "critical",
                "status": "completed",
                "created_at": datetime.now() - timedelta(hours=6),
                "description": "Review and audit user access rights and permissions"
            }
        ],
        "uploaded_files": [
            {
                "name": "security_report_2024_03_22.json",
                "size": "2.4 MB",
                "uploaded_at": datetime.now() - timedelta(hours=1),
                "type": "security_audit"
            },
            {
                "name": "masterschool_data_extract.json",
                "size": "5.1 MB", 
                "uploaded_at": datetime.now() - timedelta(hours=3),
                "type": "course_data"
            }
        ]
    }

def show_agent_hub_header():
    """Display agent hub header"""
    st.markdown("""
    <div class="agent-hub-header">
        <h1>💬 Agent Hub Dashboard</h1>
        <p>Unified Agent Communication & Task Delegation Platform</p>
    </div>
    """, unsafe_allow_html=True)

def show_active_agents():
    """Show active agents and their status"""
    st.header("🤖 Active Agents")
    
    agents = st.session_state.agent_hub_data["active_agents"]
    
    # Agent Status Overview
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        online_agents = sum(1 for agent in agents if agent["status"] == "online")
        st.metric("Online", online_agents)
    
    with col2:
        busy_agents = sum(1 for agent in agents if agent["status"] == "busy")
        st.metric("Busy", busy_agents)
    
    with col3:
        offline_agents = sum(1 for agent in agents if agent["status"] == "offline")
        st.metric("Offline", offline_agents)
    
    with col4:
        total_messages = sum(agent["messages"] for agent in agents)
        st.metric("Total Messages", total_messages)
    
    st.markdown("---")
    
    # Agent Cards with Chat Interface
    cols = st.columns(2)
    for i, agent in enumerate(agents):
        with cols[i % 2]:
            status_class = f"agent-status status-{agent['status']}"
            
            st.markdown(f"""
            <div class="agent-chat">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                    <h3>{agent['name']}</h3>
                    <span class="{status_class}">{agent['status'].title()}</span>
                </div>
                <p><strong>Role:</strong> {agent['role']}</p>
                <p><strong>Capabilities:</strong> {agent['capabilities']}</p>
                <p><strong>Last Active:</strong> {agent['last_active'].strftime('%H:%M ago')}</p>
                <p><strong>Messages:</strong> {agent['messages']}</p>
                
                <div style="margin-top: 1rem;">
                    <h4>💬 Quick Message</h4>
                    <textarea placeholder="Type your message to {agent['name']}..." 
                             style="width: 100%; height: 80px; padding: 0.5rem; border: 1px solid #dee2e6; border-radius: 4px;"></textarea>
                    <div style="margin-top: 0.5rem;">
                        <button style="background: #667eea; color: white; border: none; padding: 0.5rem 1rem; border-radius: 4px; cursor: pointer;">
                            Send Message
                        </button>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Agent Actions
            col_btn1, col_btn2, col_btn3 = st.columns(3)
            with col_btn1:
                if st.button(f"💬 Chat", key=f"chat_{agent['id']}"):
                    st.session_state.selected_agent = agent
                    st.session_state.show_chat_interface = True
                    st.rerun()
            
            with col_btn2:
                if st.button(f"📊 Details", key=f"details_{agent['id']}"):
                    st.session_state.selected_agent = agent
                    st.info(f"Opening details for {agent['name']}...")
            
            with col_btn3:
                if agent["status"] != "offline":
                    if st.button(f"⏸️ Pause", key=f"pause_{agent['id']}"):
                        agent["status"] = "offline" if agent["status"] == "online" else "busy"
                        st.rerun()
                else:
                    if st.button(f"▶️ Resume", key=f"resume_{agent['id']}"):
                        agent["status"] = "online"
                        st.rerun()

def show_task_delegation():
    """Show task delegation interface"""
    st.header("📋 Task Delegation")
    
    tasks = st.session_state.agent_hub_data["task_queue"]
    
    # Task Overview
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_tasks = len(tasks)
        st.metric("Total Tasks", total_tasks)
    
    with col2:
        pending_tasks = sum(1 for task in tasks if task["status"] == "pending")
        st.metric("Pending", pending_tasks)
    
    with col3:
        in_progress_tasks = sum(1 for task in tasks if task["status"] == "in_progress")
        st.metric("In Progress", in_progress_tasks)
    
    with col4:
        completed_tasks = sum(1 for task in tasks if task["status"] == "completed")
        st.metric("Completed", completed_tasks)
    
    st.markdown("---")
    
    # Create New Task
    st.subheader("➕ Create New Task")
    
    with st.form("new_task_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            title = st.text_input("Task Title")
            description = st.text_area("Description")
            priority = st.selectbox("Priority", ["low", "medium", "high", "critical"])
        
        with col2:
            # Agent selection
            agent_options = {agent["id"]: agent["name"] for agent in st.session_state.agent_hub_data["active_agents"]}
            assigned_to = st.selectbox("Assign to", list(agent_options.keys()), format_func=lambda x: agent_options[x])
            
            due_date = st.date_input("Due Date", value=datetime.now() + timedelta(days=1))
        
        submitted = st.form_submit_button("Create Task", type="primary")
        
        if submitted and title:
            new_task = {
                "id": f"task_{len(tasks) + 1:04d}",
                "title": title,
                "description": description,
                "assigned_to": assigned_to,
                "priority": priority,
                "status": "pending",
                "created_at": datetime.now(),
                "due_date": due_date
            }
            st.session_state.agent_hub_data["task_queue"].append(new_task)
            st.success(f"Task '{title}' created and assigned to {agent_options[assigned_to]}!")
            st.rerun()
    
    # Task List
    st.subheader("📋 Task Queue")
    
    if not tasks:
        st.info("No tasks in queue")
        return
    
    # Sort tasks by priority and due date
    priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    sorted_tasks = sorted(tasks, key=lambda x: (priority_order.get(x["priority"], 4), x["due_date"]))
    
    for task in sorted_tasks:
        priority_color = {
            "critical": "#dc3545",
            "high": "#fd7e14", 
            "medium": "#ffc107",
            "low": "#28a745"
        }.get(task["priority"], "#6c757d")
        
        status_icon = {
            "pending": "⏳",
            "in_progress": "🔄", 
            "completed": "✅"
        }.get(task["status"], "❓")
        
        st.markdown(f"""
        <div class="task-delegation" style="border-left: 4px solid {priority_color};">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h4>{status_icon} {task['title']}</h4>
                    <p><strong>Assigned to:</strong> {next((a['name'] for a in st.session_state.agent_hub_data['active_agents'] if a['id'] == task['assigned_to']), 'Unknown')}</p>
                    <p><strong>Priority:</strong> <span style="color: {priority_color}; font-weight: bold;">{task['priority'].upper()}</span></p>
                    <p><strong>Due:</strong> {task['due_date'].strftime('%Y-%m-%d')}</p>
                </div>
                <div>
                    <p><strong>Status:</strong> {task['status'].replace('_', ' ').title()}</p>
                    <p><strong>Created:</strong> {task['created_at'].strftime('%Y-%m-%d %H:%M')}</p>
                </div>
            </div>
            <p>{task['description']}</p>
        </div>
        """, unsafe_allow_html=True)

def show_file_operations():
    """Show file upload and management interface"""
    st.header("📁 File Operations")
    
    if not FILE_UPLOAD_AVAILABLE:
        st.warning("⚠️ File upload system not available")
        return
    
    # File Upload Section
    st.subheader("📤 File Upload")
    
    with st.form("file_upload_form"):
        uploaded_files = st.file_uploader(
            "Upload files",
            accept_multiple_files=True,
            type=['json', 'csv', 'txt', 'pdf', 'docx'],
            help="Upload documents for agent processing and knowledge base integration"
        )
        
        file_description = st.text_area("File Description (optional)")
        file_category = st.selectbox("Category", ["general", "security", "training", "documentation", "data"])
        
        submitted = st.form_submit_button("Upload Files", type="primary")
        
        if submitted and uploaded_files:
            for uploaded_file in uploaded_files:
                file_info = {
                    "name": uploaded_file.name,
                    "size": f"{uploaded_file.size / 1024 / 1024:.1f} MB",
                    "uploaded_at": datetime.now(),
                    "type": file_category,
                    "description": file_description
                }
                st.session_state.agent_hub_data["uploaded_files"].append(file_info)
                st.success(f"File '{uploaded_file.name}' uploaded successfully!")
            st.rerun()
    
    # Recent Uploads
    st.subheader("📋 Recent Uploads")
    
    uploaded_files = st.session_state.agent_hub_data["uploaded_files"]
    
    if not uploaded_files:
        st.info("No files uploaded yet")
        return
    
    for file_info in uploaded_files[-5:]:  # Show last 5 uploads
        type_icon = {
            "general": "📄",
            "security": "🛡️",
            "training": "🎓", 
            "documentation": "📚",
            "data": "💾"
        }.get(file_info["type"], "📁")
        
        st.markdown(f"""
        <div style="padding: 1rem; border: 1px solid #e1e5e9; border-radius: 8px; margin-bottom: 0.5rem;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h4>{type_icon} {file_info['name']}</h4>
                    <p><strong>Size:</strong> {file_info['size']}</p>
                    <p><strong>Uploaded:</strong> {file_info['uploaded_at'].strftime('%Y-%m-%d %H:%M')}</p>
                </div>
                <div>
                    <p><strong>Type:</strong> {file_info['type'].title()}</p>
                    <p><strong>Category:</strong> {file_info.get('description', 'No description')}</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

def show_harvester_integration():
    """Show harvester agent integration"""
    st.header("🌾 Harvester Integration")
    
    if not HARVESTER_AVAILABLE:
        st.warning("⚠️ Harvester system not available")
        return
    
    # Harvester Status
    st.subheader("📊 Harvester Status")
    
    # Mock harvester metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Sources Monitored", 12)
    
    with col2:
        st.metric("Data Extracted", "2.4 GB")
    
    with col3:
        st.metric("Knowledge Items", 1,247)
    
    with col4:
        st.metric("Success Rate", "94.2%")
    
    # Harvesting Controls
    st.subheader("🎛️ Harvesting Controls")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔄 Start Harvesting", type="primary"):
            st.info("Starting data harvesting from configured sources...")
            # Here you would integrate with actual harvester system
    
    with col2:
        if st.button("⏸️ Stop Harvesting", type="secondary"):
            st.info("Stopping data harvesting...")
    
    # Recent Harvesting Activity
    st.subheader("📋 Recent Activity")
    
    # Mock harvesting activities
    activities = [
        {"time": "10 minutes ago", "source": "masterschool.com", "action": "Extracted course data", "status": "success"},
        {"time": "25 minutes ago", "source": "github.com/langchain", "action": "Scraped documentation", "status": "success"},
        {"time": "1 hour ago", "source": "news.api", "action": "Collected industry news", "status": "success"},
        {"time": "2 hours ago", "source": "forums.dev", "action": "Extracted community insights", "status": "warning"}
    ]
    
    for activity in activities:
        status_color = "#28a745" if activity["status"] == "success" else "#ffc107"
        st.markdown(f"""
        <div style="padding: 0.5rem; border-left: 3px solid {status_color}; margin-bottom: 0.5rem;">
            <strong>{activity['time']}</strong> - {activity['source']}
            <br>{activity['action']}
            <br><strong>Status:</strong> <span style="color: {status_color};">{activity['status'].title()}</span>
        </div>
        """, unsafe_allow_html=True)

def main():
    """Main entry point for consolidated agent hub dashboard"""
    # Apply global design system
    if inject_global_styles:
        inject_global_styles()
    
    # Add Developer Chatbubble
    if add_chatbubble_to_page:
        add_chatbubble_to_page("agent_hub_consolidated")
    
    # Show main header
    show_agent_hub_header()
    
    # Sidebar Navigation
    with st.sidebar:
        st.header("💬 Agent Hub")
        
        page = st.radio(
            "Select Section",
            ["🤖 Active Agents", "📋 Task Delegation", "📁 File Operations", "🌾 Harvester Integration"],
            key="agent_hub_page"
        )
        
        st.markdown("---")
        st.subheader("Quick Actions")
        
        if st.button("🔄 Refresh All", type="secondary"):
            st.rerun()
        
        if st.button("📊 Generate Report", type="primary"):
            st.info("Generating comprehensive agent hub report...")
        
        if st.button("⚙️ Settings", type="secondary"):
            st.info("Agent hub settings coming soon")
    
    # Main Content Area
    if page == "🤖 Active Agents":
        show_active_agents()
    elif page == "📋 Task Delegation":
        show_task_delegation()
    elif page == "📁 File Operations":
        show_file_operations()
    elif page == "🌾 Harvester Integration":
        show_harvester_integration()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; margin-top: 2rem;">
        <p>💬 Agent Hub Dashboard - Unified Agent Communication Platform</p>
        <p>Consolidated from multiple specialized dashboards</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
