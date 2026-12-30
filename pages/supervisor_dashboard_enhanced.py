"""
🧠 ENHANCED SUPERVISOR DASHBOARD
System Health & Auto-Healing with Feedback Integration

Enhanced from:
- supervisor_dashboard.py (base - FIXED)
- feedback_dashboard.py (user feedback)
- structured_ai_dashboard.py (analytics)
"""

import asyncio
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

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
    page_title="🧠 Enhanced Supervisor Dashboard",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for modern design
st.markdown("""
<style>
.supervisor-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 2rem;
    border-radius: 10px;
    color: white;
    margin-bottom: 2rem;
    text-align: center;
}

.health-metric {
    background: white;
    border: 1px solid #e1e5e9;
    border-radius: 8px;
    padding: 1.5rem;
    text-align: center;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    transition: transform 0.2s;
}

.health-metric:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(0,0,0,0.15);
}

.status-critical { color: #dc3545; font-weight: bold; }
.status-warning { color: #ffc107; font-weight: bold; }
.status-success { color: #28a745; font-weight: bold; }
.status-info { color: #17a2b8; font-weight: bold; }

.feedback-item {
    background: #f8f9fa;
    border-left: 4px solid #667eea;
    padding: 1rem;
    margin-bottom: 0.5rem;
    border-radius: 4px;
}

.analytics-chart {
    background: white;
    border-radius: 8px;
    padding: 1rem;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
</style>
""", unsafe_allow_html=True)

# Import supervisor dashboard components
try:
    from pages.supervisor_dashboard import (
        get_diagnosis_engine, get_healing_engine, render_header,
        render_auto_healing_queue, render_system_health
    )
    SUPERVISOR_AVAILABLE = True
except ImportError:
    SUPERVISOR_AVAILABLE = False

# Import feedback dashboard components
try:
    from pages.feedback_dashboard import FeedbackDashboard
    FEEDBACK_AVAILABLE = True
except ImportError:
    FEEDBACK_AVAILABLE = False

# Import structured AI dashboard components
try:
    from pages.structured_ai_dashboard import StructuredAIDashboard
    AI_DASHBOARD_AVAILABLE = True
except ImportError:
    AI_DASHBOARD_AVAILABLE = False

# Initialize session state
if "enhanced_supervisor_data" not in st.session_state:
    st.session_state.enhanced_supervisor_data = {
        "system_health": {
            "overall_health": 98.5,
            "response_time": 124,
            "error_rate": 0.2,
            "uptime": 99.9
        },
        "feedback_summary": {
            "total_feedback": 47,
            "resolved_issues": 42,
            "pending_issues": 5,
            "avg_resolution_time": 2.3
        },
        "ai_metrics": {
            "total_patterns": 118,
            "confidence_avg": 0.87,
            "improvement_suggestions": 23
        }
    }

def show_enhanced_header():
    """Display enhanced dashboard header"""
    st.markdown("""
    <div class="supervisor-header">
        <h1>🧠 Enhanced Supervisor Dashboard</h1>
        <p>System Health, Auto-Healing & Analytics with Feedback Integration</p>
    </div>
    """, unsafe_allow_html=True)

def show_integrated_metrics():
    """Show integrated metrics from all systems"""
    st.header("📊 Integrated System Metrics")
    
    data = st.session_state.enhanced_supervisor_data
    
    # Primary Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="health-metric">
            <h3>System Health</h3>
            <h2 class="status-success">{:.1f}%</h2>
            <p>Overall Status</p>
        </div>
        """.format(data["system_health"]["overall_health"]))
    
    with col2:
        st.markdown("""
        <div class="health-metric">
            <h3>Response Time</h3>
            <h2>{}ms</h2>
            <p>Average Response</p>
        </div>
        """.format(data["system_health"]["response_time"]))
    
    with col3:
        st.markdown("""
        <div class="health-metric">
            <h3>Issues Resolved</h3>
            <h2 class="status-success">{}</h2>
            <p>Total Resolved</p>
        </div>
        """.format(data["feedback_summary"]["resolved_issues"]))
    
    with col4:
        st.markdown("""
        <div class="health-metric">
            <h3>Patterns Learned</h3>
            <h2>{}</h2>
            <p>AI Patterns</p>
        </div>
        """.format(data["ai_metrics"]["total_patterns"]))
    
    st.markdown("---")

def show_feedback_integration():
    """Show integrated feedback from feedback_dashboard.py"""
    st.header("💬 User Feedback Integration")
    
    if not FEEDBACK_AVAILABLE:
        st.warning("⚠️ Feedback Dashboard components not available")
        return
    
    feedback_data = st.session_state.enhanced_supervisor_data["feedback_summary"]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Feedback Overview")
        
        # Feedback Metrics
        fb_col1, fb_col2, fb_col3 = st.columns(3)
        
        with fb_col1:
            st.metric("Total Feedback", feedback_data["total_feedback"])
        
        with fb_col2:
            st.metric("Resolved", feedback_data["resolved_issues"], delta="+12")
        
        with fb_col3:
            st.metric("Pending", feedback_data["pending_issues"], delta="-2")
        
        # Resolution Time Chart
        st.subheader("Resolution Trends")
        
        # Mock data for visualization
        dates = pd.date_range(end=datetime.now(), periods=7, freq='D')
        resolution_times = [2.1, 2.5, 2.3, 2.8, 2.2, 2.4, 2.3]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=resolution_times,
            mode='lines+markers',
            name='Avg Resolution Time (hours)',
            line=dict(color='#28a745', width=3),
            marker=dict(size=8)
        ))
        
        fig.update_layout(
            title="Resolution Time Trends",
            xaxis_title="Date",
            yaxis_title="Hours",
            template="plotly_white"
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Recent Feedback")
        
        # Mock recent feedback items
        recent_feedback = [
            {
                "message": "Auto-healing successfully resolved network timeout issue",
                "priority": "high",
                "resolved": True,
                "time": "2 hours ago"
            },
            {
                "message": "User reports slow dashboard loading on mobile devices",
                "priority": "medium",
                "resolved": False,
                "time": "5 hours ago"
            },
            {
                "message": "Pattern recognition accuracy improved by 15%",
                "priority": "low",
                "resolved": True,
                "time": "1 day ago"
            }
        ]
        
        for feedback in recent_feedback:
            priority_class = f"status-{feedback['priority']}"
            st.markdown(f"""
            <div class="feedback-item">
                <strong>{feedback['time']}</strong> - {feedback['message']}
                <br><strong>Priority:</strong> <span class="{priority_class}">{feedback['priority'].title()}</span>
                <br><strong>Status:</strong> {'✅ Resolved' if feedback['resolved'] else '⏳ Open'}
            </div>
            """, unsafe_allow_html=True)

def show_ai_analytics():
    """Show AI analytics from structured_ai_dashboard.py"""
    st.header("🧠 AI Analytics Integration")
    
    if not AI_DASHBOARD_AVAILABLE:
        st.warning("⚠️ AI Dashboard components not available")
        return
    
    ai_data = st.session_state.enhanced_supervisor_data["ai_metrics"]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Learning Metrics")
        
        # AI Metrics
        ai_col1, ai_col2, ai_col3 = st.columns(3)
        
        with ai_col1:
            st.metric("Patterns Learned", ai_data["total_patterns"], delta="+5")
        
        with ai_col2:
            st.metric("Avg Confidence", f"{ai_data['confidence_avg']:.0%}", delta="+2%")
        
        with ai_col3:
            st.metric("Improvements", ai_data["improvement_suggestions"], delta="+3")
        
        # Pattern Distribution Chart
        st.subheader("Pattern Distribution")
        
        # Mock pattern data
        pattern_types = ['Network', 'Security', 'Performance', 'Cognitive', 'UI']
        pattern_counts = [23, 18, 31, 27, 19]
        
        fig = px.pie(
            values=pattern_counts,
            names=pattern_types,
            title="Pattern Types Distribution"
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("AI Performance")
        
        # Performance Metrics
        perf_col1, perf_col2 = st.columns(2)
        
        with perf_col1:
            st.metric("Learning Rate", "0.29 patterns/day")
            st.metric("Error Reduction", "28.6%", delta="-5.2%")
        
        with perf_col2:
            st.metric("Success Rate", "94.2%", delta="+3.1%")
            st.metric("Efficiency Score", "87.5%", delta="+1.8%")
        
        # Performance Trend
        st.subheader("Performance Trends")
        
        # Mock trend data
        dates = pd.date_range(end=datetime.now(), periods=14, freq='D')
        efficiency_scores = [82, 83, 85, 84, 86, 87, 85, 88, 87, 89, 87, 88, 87.5, 89, 90]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=efficiency_scores,
            mode='lines+markers',
            name='Efficiency Score',
            line=dict(color='#667eea', width=3),
            marker=dict(size=6),
            fill='tonexty'
        ))
        
        fig.update_layout(
            title="AI Efficiency Trends",
            xaxis_title="Date",
            yaxis_title="Efficiency %",
            template="plotly_white"
        )
        
        st.plotly_chart(fig, use_container_width=True)

def show_enhanced_auto_healing():
    """Enhanced auto-healing with feedback integration"""
    st.header("🩹 Enhanced Auto-Healing")
    
    if not SUPERVISOR_AVAILABLE:
        st.warning("⚠️ Supervisor Dashboard components not available")
        return
    
    # Use existing auto-healing queue from supervisor_dashboard.py
    render_auto_healing_queue()
    
    # Enhanced healing metrics with feedback
    st.subheader("Healing Performance")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Healing Success Rate by Type
        healing_types = ['Network', 'Security', 'Performance', 'Configuration']
        success_rates = [92, 88, 95, 89]
        
        fig = px.bar(
            x=healing_types,
            y=success_rates,
            title="Healing Success Rate by Type",
            labels={'x': 'Healing Type', 'y': 'Success %'},
            color=success_rates,
            color_continuous_scale=px.colors.sequential.Viridis
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Healing Impact on User Satisfaction
        st.subheader("User Impact")
        
        impact_col1, impact_col2 = st.columns(2)
        
        with impact_col1:
            st.metric("Issues Prevented", 156, delta="+23")
            st.metric("User Satisfaction", "4.6/5.0", delta="+0.3")
        
        with impact_col2:
            st.metric("System Uptime", "99.9%", delta="+0.2%")
            st.metric("Support Tickets Reduced", "34%", delta="-12%")

def show_system_health_monitoring():
    """Enhanced system health monitoring"""
    st.header("🏥 System Health Monitoring")
    
    if not SUPERVISOR_AVAILABLE:
        st.warning("⚠️ Supervisor Dashboard components not available")
        return
    
    # Use existing system health from supervisor_dashboard.py
    render_system_health()
    
    # Enhanced health metrics
    st.subheader("Health Trends")
    
    # Mock health data
    dates = pd.date_range(end=datetime.now(), periods=24, freq='H')
    health_scores = [98.5, 98.7, 98.3, 98.9, 99.1, 98.8, 99.0, 98.6, 98.4, 98.8, 99.2, 99.0, 98.7, 98.9, 99.3, 99.1, 98.8, 99.0, 99.2]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates,
        y=health_scores,
        mode='lines',
        name='System Health',
        line=dict(color='#28a745', width=2),
        fill='tonexty'
    ))
    
    fig.update_layout(
        title="System Health (24h)",
        xaxis_title="Time",
        yaxis_title="Health %",
        yaxis=dict(range=[95, 100]),
        template="plotly_white"
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Health Alerts
    st.subheader("Health Alerts")
    
    alerts = [
        {"time": "14:32", "level": "warning", "message": "Memory usage above 80% threshold"},
        {"time": "14:15", "level": "info", "message": "Scheduled maintenance completed successfully"},
        {"time": "13:45", "level": "critical", "message": "Database connection timeout detected and recovered"}
    ]
    
    for alert in alerts:
        level_class = f"status-{alert['level']}"
        st.markdown(f"""
        <div class="feedback-item">
            <strong>{alert['time']}</strong> - {alert['message']}
            <br><strong>Level:</strong> <span class="{level_class}">{alert['level'].upper()}</span>
        </div>
        """, unsafe_allow_html=True)

def main():
    """Main entry point for enhanced supervisor dashboard"""
    # Apply global design system
    if inject_global_styles:
        inject_global_styles()
    
    # Add Developer Chatbubble
    if add_chatbubble_to_page:
        add_chatbubble_to_page("enhanced_supervisor_dashboard")
    
    # Show enhanced header
    show_enhanced_header()
    
    # Sidebar Navigation
    with st.sidebar:
        st.header("🧠 Enhanced Supervisor")
        
        page = st.radio(
            "Select Section",
            ["📊 Integrated Metrics", "💬 Feedback Integration", "🧠 AI Analytics", "🩹 Auto-Healing", "🏥 Health Monitoring"],
            key="enhanced_supervisor_page"
        )
        
        st.markdown("---")
        st.subheader("Quick Actions")
        
        if st.button("🔄 Refresh All", type="secondary"):
            st.rerun()
        
        if st.button("📊 Generate Report", type="primary"):
            st.info("Generating comprehensive system report...")
        
        if st.button("⚙️ Settings", type="secondary"):
            st.info("Enhanced settings panel coming soon")
    
    # Main Content Area
    if page == "📊 Integrated Metrics":
        show_integrated_metrics()
    elif page == "💬 Feedback Integration":
        show_feedback_integration()
    elif page == "🧠 AI Analytics":
        show_ai_analytics()
    elif page == "🩹 Auto-Healing":
        show_enhanced_auto_healing()
    elif page == "🏥 Health Monitoring":
        show_system_health_monitoring()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; margin-top: 2rem;">
        <p>🧠 Enhanced Supervisor Dashboard - Integrated System Health & Analytics</p>
        <p>Enhanced with feedback integration and AI analytics</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
