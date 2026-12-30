"""
🏛️ CONSOLIDATED PRODUCTION DASHBOARD
Unified AI Agent Management Platform

Consolidated from:
- ai_production_dashboard.py (base)
- dynamic_agents.py (agent management)
- design_demo.py + design_workflow.py (design tools)
- learning.py (learning analytics)
"""

import asyncio
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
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
    page_title="🏛️ Production Dashboard - AI Management",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for modern design
st.markdown("""
<style>
.main-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 2rem;
    border-radius: 10px;
    color: white;
    margin-bottom: 2rem;
    text-align: center;
}

.agent-card {
    background: white;
    border: 1px solid #e1e5e9;
    border-radius: 8px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    transition: transform 0.2s;
}

.agent-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(0,0,0,0.15);
}

.metric-container {
    background: #f8f9fa;
    border-radius: 8px;
    padding: 1rem;
    text-align: center;
}

.status-active {
    color: #28a745;
    font-weight: bold;
}

.status-idle {
    color: #ffc107;
    font-weight: bold;
}

.status-offline {
    color: #dc3545;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# Global Design System Integration
try:
    from global_design_system import apply_global_theme, modern_agent_card, inject_global_design_system
    GLOBAL_DESIGN_AVAILABLE = True
except ImportError:
    GLOBAL_DESIGN_AVAILABLE = False

    def apply_global_theme():
        st.title("🏛️ AI Production Dashboard")
        st.markdown("Unified AI Agent Management Platform")

    def modern_agent_card(name, role, status="Active", tasks=0, capabilities=""):
        st.markdown(f"**{name}** - {role} ({status})")
        if capabilities:
            st.markdown(capabilities)
        if tasks > 0:
            st.markdown(f"Tasks completed: {tasks}")

    def inject_global_design_system():
        pass

# Initialize session state
if "production_agents" not in st.session_state:
    st.session_state.production_agents = [
        {
            "id": "orchestrator",
            "name": "🎭 AI Orchestrator",
            "role": "Swarm Coordinator",
            "status": "Active",
            "tasks_completed": 127,
            "capabilities": "Task distribution, Agent coordination, Performance optimization",
            "last_active": datetime.now() - timedelta(minutes=5)
        },
        {
            "id": "security_agent",
            "name": "🛡️ Security Agent",
            "role": "Security & Compliance",
            "status": "Active",
            "tasks_completed": 89,
            "capabilities": "Threat detection, Incident response, Compliance monitoring",
            "last_active": datetime.now() - timedelta(minutes=2)
        },
        {
            "id": "cognitive_agent",
            "name": "🧠 Cognitive Reasoning Agent",
            "role": "Problem Analysis",
            "status": "Active",
            "tasks_completed": 156,
            "capabilities": "Pattern recognition, Root cause analysis, Solution generation",
            "last_active": datetime.now() - timedelta(minutes=1)
        },
        {
            "id": "harvester_agent",
            "name": "🌾 Harvester Agent",
            "role": "Data Collection",
            "status": "Idle",
            "tasks_completed": 234,
            "capabilities": "Web scraping, Data extraction, Knowledge base building",
            "last_active": datetime.now() - timedelta(hours=1)
        }
    ]

if "design_requests" not in st.session_state:
    st.session_state.design_requests = []

if "learning_metrics" not in st.session_state:
    st.session_state.learning_metrics = {
        "total_patterns_learned": 118,
        "confidence_avg": 0.87,
        "improvement_suggestions": 23,
        "last_learning": datetime.now() - timedelta(hours=3)
    }

def show_main_header():
    """Display main dashboard header"""
    st.markdown("""
    <div class="main-header">
        <h1>🏛️ Production Dashboard</h1>
        <p>Unified AI Agent Management Platform</p>
    </div>
    """, unsafe_allow_html=True)

def show_agent_management():
    """Agent Management Section from dynamic_agents.py"""
    st.header("🤖 Agent Management")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        active_agents = sum(1 for agent in st.session_state.production_agents if agent["status"] == "Active")
        st.metric("Active Agents", active_agents)
    
    with col2:
        total_tasks = sum(agent["tasks_completed"] for agent in st.session_state.production_agents)
        st.metric("Total Tasks", total_tasks)
    
    with col3:
        idle_agents = sum(1 for agent in st.session_state.production_agents if agent["status"] == "Idle")
        st.metric("Idle Agents", idle_agents)
    
    with col4:
        avg_tasks = total_tasks // len(st.session_state.production_agents)
        st.metric("Avg Tasks/Agent", avg_tasks)
    
    st.markdown("---")
    
    # Agent Cards
    cols = st.columns(2)
    for i, agent in enumerate(st.session_state.production_agents):
        with cols[i % 2]:
            status_class = f"status-{agent['status'].lower()}"
            st.markdown(f"""
            <div class="agent-card">
                <h3>{agent['name']}</h3>
                <p><strong>Role:</strong> {agent['role']}</p>
                <p><strong>Status:</strong> <span class="{status_class}">{agent['status']}</span></p>
                <p><strong>Tasks Completed:</strong> {agent['tasks_completed']}</p>
                <p><strong>Capabilities:</strong> {agent['capabilities']}</p>
                <p><strong>Last Active:</strong> {agent['last_active'].strftime('%H:%M ago')}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Agent Actions
            col_btn1, col_btn2, col_btn3 = st.columns(3)
            with col_btn1:
                if st.button(f"🔄 Restart", key=f"restart_{agent['id']}"):
                    agent["status"] = "Active"
                    agent["last_active"] = datetime.now()
                    st.rerun()
            
            with col_btn2:
                if st.button(f"⏸️ Pause", key=f"pause_{agent['id']}"):
                    agent["status"] = "Idle"
                    st.rerun()
            
            with col_btn3:
                if st.button(f"📊 Details", key=f"details_{agent['id']}"):
                    st.session_state.selected_agent = agent

def show_design_workflow():
    """Design Workflow Section from design_demo.py"""
    st.header("🎨 Design Workflow Manager")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Active Design Requests")
        
        if st.button("➕ New Design Request", type="primary"):
            st.session_state.show_new_design = True
        
        if st.session_state.get("show_new_design"):
            with st.form("new_design_request"):
                title = st.text_input("Request Title")
                description = st.text_area("Description")
                complexity = st.selectbox("Complexity", ["Simple", "Medium", "Complex"])
                priority = st.selectbox("Priority", ["Low", "Medium", "High", "Critical"])
                
                submitted = st.form_submit_button("Submit Request")
                if submitted and title:
                    new_request = {
                        "id": len(st.session_state.design_requests) + 1,
                        "title": title,
                        "description": description,
                        "complexity": complexity,
                        "priority": priority,
                        "status": "pending",
                        "created_at": datetime.now()
                    }
                    st.session_state.design_requests.append(new_request)
                    st.session_state.show_new_design = False
                    st.success("Design request submitted!")
                    st.rerun()
        
        # Display existing requests
        if st.session_state.design_requests:
            for req in st.session_state.design_requests:
                with st.expander(f"🔄 {req['title']} ({req['complexity']})"):
                    st.write(req['description'])
                    st.write(f"**Priority:** {req['priority']}")
                    st.write(f"**Status:** {req['status']}")
                    st.write(f"**Created:** {req['created_at'].strftime('%Y-%m-%d %H:%M')}")
        else:
            st.info("No active design requests")
    
    with col2:
        st.subheader("Design Metrics")
        
        # Mock metrics
        total_requests = len(st.session_state.design_requests)
        pending_requests = sum(1 for req in st.session_state.design_requests if req['status'] == 'pending')
        
        st.metric("Total Requests", total_requests)
        st.metric("Pending", pending_requests)
        st.metric("Completion Rate", "87%" if total_requests > 0 else "0%")
        
        # Design Tools
        st.subheader("Quick Tools")
        if st.button("🎨 Design System"):
            st.info("Design System integration available")
        if st.button("🔄 Component Library"):
            st.info("Component library loading...")
        if st.button("📐 Style Guide"):
            st.info("Style guide documentation")

def show_learning_analytics():
    """Learning Analytics Section from learning.py"""
    st.header("🧠 Learning & Evolution")
    
    metrics = st.session_state.learning_metrics
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Patterns Learned", metrics["total_patterns_learned"])
    
    with col2:
        st.metric("Avg Confidence", f"{metrics['confidence_avg']:.0%}")
    
    with col3:
        st.metric("Improvements", metrics["improvement_suggestions"])
    
    with col4:
        time_since = datetime.now() - metrics["last_learning"]
        st.metric("Last Learning", f"{time_since.seconds // 3600}h ago")
    
    # Learning Progress Chart
    st.subheader("Learning Progress")
    
    # Mock data for visualization
    dates = pd.date_range(end=datetime.now(), periods=7, freq='D')
    patterns = [100, 105, 108, 112, 115, 117, metrics["total_patterns_learned"]]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates,
        y=patterns,
        mode='lines+markers',
        name='Patterns Learned',
        line=dict(color='#667eea', width=3),
        marker=dict(size=8)
    ))
    
    fig.update_layout(
        title="Knowledge Base Growth",
        xaxis_title="Date",
        yaxis_title="Total Patterns",
        hovermode='x unified',
        template="plotly_white"
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Recent Learning Activities
    st.subheader("Recent Learning Activities")
    
    activities = [
        {"time": "3 hours ago", "activity": "Learned new error pattern: 'chrome_driver_timeout'", "confidence": 0.92},
        {"time": "5 hours ago", "activity": "Updated solution strategy: 'network_offline_fallback'", "confidence": 0.88},
        {"time": "1 day ago", "activity": "Recognized performance pattern: 'memory_leak_detection'", "confidence": 0.85},
        {"time": "2 days ago", "activity": "Generated improvement: 'jwt_auto_refresh_system'", "confidence": 0.90}
    ]
    
    for activity in activities:
        col_time, col_act, col_conf = st.columns([2, 6, 2])
        with col_time:
            st.write(f"**{activity['time']}**")
        with col_act:
            st.write(activity['activity'])
        with col_conf:
            st.write(f"{activity['confidence']:.0%}")

def show_system_overview():
    """System Overview with Real-time Metrics"""
    st.header("📊 System Overview")
    
    # System Health Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("System Health", "98%", delta="+2%")
    
    with col2:
        st.metric("Response Time", "124ms", delta="-15ms")
    
    with col3:
        st.metric("Error Rate", "0.2%", delta="-0.1%")
    
    with col4:
        st.metric("Uptime", "99.9%", delta="0%")
    
    # Activity Timeline
    st.subheader("Recent Activity")
    
    # Mock activity data
    activities = [
        {"time": "14:32", "agent": "🧠 Cognitive Agent", "action": "Resolved network connectivity issue", "status": "success"},
        {"time": "14:28", "agent": "🛡️ Security Agent", "action": "Detected and blocked suspicious activity", "status": "warning"},
        {"time": "14:15", "agent": "🎭 Orchestrator", "action": "Distributed 3 tasks to available agents", "status": "success"},
        {"time": "13:45", "agent": "🌾 Harvester Agent", "action": "Completed data extraction from masterschool", "status": "success"},
        {"time": "13:30", "agent": "🧠 Cognitive Agent", "action": "Generated 2 improvement suggestions", "status": "success"}
    ]
    
    for activity in activities:
        status_icon = "✅" if activity["status"] == "success" else "⚠️"
        st.markdown(f"""
        <div style="padding: 0.5rem; border-left: 3px solid #667eea; margin-bottom: 0.5rem;">
            <strong>{activity['time']}</strong> {status_icon} <strong>{activity['agent']}</strong><br>
            {activity['action']}
        </div>
        """, unsafe_allow_html=True)

def main():
    """Main entry point for consolidated production dashboard"""
    # Apply global design system
    if GLOBAL_DESIGN_AVAILABLE:
        inject_global_design_system()
    
    # Add Developer Chatbubble
    if add_chatbubble_to_page:
        add_chatbubble_to_page("production_dashboard")
    
    # Show main header
    show_main_header()
    
    # Sidebar Navigation
    with st.sidebar:
        st.header("🏛️ Production Hub")
        
        page = st.radio(
            "Select Section",
            ["🤖 Agent Management", "🎨 Design Workflow", "🧠 Learning Analytics", "📊 System Overview"],
            key="production_page_selector"
        )
        
        st.markdown("---")
        st.subheader("Quick Actions")
        
        if st.button("🔄 Refresh All", type="secondary"):
            st.rerun()
        
        if st.button("📊 Generate Report", type="primary"):
            st.info("Generating comprehensive system report...")
        
        if st.button("⚙️ Settings", type="secondary"):
            st.info("Settings panel coming soon")
    
    # Main Content Area
    if page == "🤖 Agent Management":
        show_agent_management()
    elif page == "🎨 Design Workflow":
        show_design_workflow()
    elif page == "🧠 Learning Analytics":
        show_learning_analytics()
    elif page == "📊 System Overview":
        show_system_overview()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; margin-top: 2rem;">
        <p>🏛️ Production Dashboard - Unified AI Management Platform</p>
        <p>Consolidated from multiple specialized dashboards</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
