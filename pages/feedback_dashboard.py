"""
Developer Feedback Dashboard - Process Improvement Insights
Visualizes feedback patterns and suggests process improvements
"""

import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import streamlit as st

# Add Advanced Chatbubble
try:
    from src.ui.advanced_chatbubble_system import port_chatbubble_manager
except ImportError:
    port_chatbubble_manager = None

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Page config
st.set_page_config(
    page_title="Developer Feedback Dashboard",
    page_icon="Feedback",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import chatbubble
try:
    from src.ui.developer_chatbubble import chatbubble
    from src.ui.developer_chatbubble import FeedbackType, FeedbackPriority
except ImportError:
    chatbubble = None

class FeedbackDashboard:
    """Dashboard for visualizing feedback and process improvements"""
    
    def __init__(self):
        self.feedback_file = Path("data/feedback.json")
        self.cache_timeout = 300  # 5 minutes
        
    def load_feedback_data(self) -> List[Dict]:
        """Load feedback data from file or API"""
        # Try API first
        try:
            import requests
            response = requests.get("http://localhost:8000/api/feedback/history", timeout=2.0)
            if response.status_code == 200:
                return response.json().get("feedback", [])
        except Exception:
            pass
        
        # Fallback to file
        if self.feedback_file.exists():
            with open(self.feedback_file, 'r') as f:
                return json.load(f)
        return []
    
    def get_process_improvements(self) -> List[Dict]:
        """Get process improvement suggestions"""
        if chatbubble:
            return chatbubble.generate_process_improvements()
        
        # Fallback improvements
        return [
            {
                "type": "ui_improvement",
                "issue": "Navigation complexity",
                "suggestion": "Simplify navigation structure",
                "priority": "medium"
            },
            {
                "type": "performance",
                "issue": "Loading times",
                "suggestion": "Optimize asset loading",
                "priority": "high"
            }
        ]
    
    def render_header(self):
        """Render dashboard header"""
        st.markdown("# **Developer Feedback Dashboard**")
        st.markdown("Real-time process improvement insights from user feedback")
        
        # Refresh button
        col1, col2, col3 = st.columns([1, 1, 4])
        with col1:
            if st.button("Refresh", key="refresh_data"):
                st.rerun()
        with col2:
            if st.button("Clear All", key="clear_feedback"):
                self.clear_feedback()
                st.rerun()
        with col3:
            st.markdown(f"*Last updated: {datetime.now().strftime('%H:%M:%S')}*")
    
    def render_overview_metrics(self, feedback_data: List[Dict]):
        """Render overview metrics"""
        total_feedback = len(feedback_data)
        
        # Calculate metrics
        critical_issues = len([f for f in feedback_data if f.get('priority') == 'critical'])
        resolved_issues = len([f for f in feedback_data if f.get('resolved', False)])
        
        # Recent feedback (last 24 hours)
        now = datetime.now()
        recent_feedback = [
            f for f in feedback_data 
            if datetime.fromisoformat(f.get('timestamp', now.isoformat()).replace('Z', '+00:00')) > now - timedelta(hours=24)
        ]
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Feedback",
                value=total_feedback,
                delta=f"+{len(recent_feedback)} today"
            )
        
        with col2:
            st.metric(
                label="Critical Issues",
                value=critical_issues,
                delta="Needs attention" if critical_issues > 0 else None,
                delta_color="inverse" if critical_issues > 0 else "normal"
            )
        
        with col3:
            st.metric(
                label="Resolved",
                value=resolved_issues,
                delta=f"{(resolved_issues/total_feedback*100):.1f}%" if total_feedback > 0 else "0%"
            )
        
        with col4:
            st.metric(
                label="Active Pages",
                value=len(set(f.get('page', 'unknown') for f in feedback_data))
            )
    
    def render_feedback_trends(self, feedback_data: List[Dict]):
        """Render feedback trends over time"""
        if not feedback_data:
            st.info("No feedback data available")
            return
        
        # Convert to DataFrame
        df = pd.DataFrame(feedback_data)
        
        # Convert timestamp
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['date'] = df['timestamp'].dt.date
        
        # Group by date
        daily_counts = df.groupby('date').size().reset_index(name='count')
        
        # Create trend chart
        fig = px.line(
            daily_counts, 
            x='date', 
            y='count',
            title='Feedback Trends Over Time',
            markers=True
        )
        
        fig.update_layout(
            height=300,
            showlegend=False,
            xaxis_title="Date",
            yaxis_title="Number of Feedback Items"
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_feedback_breakdown(self, feedback_data: List[Dict]):
        """Render feedback breakdown by type and priority"""
        if not feedback_data:
            return
        
        col1, col2 = st.columns(2)
        
        with col1:
            # By type
            type_counts = {}
            for feedback in feedback_data:
                feedback_type = feedback.get('type', 'general')
                type_counts[feedback_type] = type_counts.get(feedback_type, 0) + 1
            
            # Create dataframe for plotly
            df_type = pd.DataFrame({
                'type': list(type_counts.keys()),
                'count': list(type_counts.values())
            })
            
            fig_type = px.pie(
                df_type,
                values='count',
                names='type',
                title="Feedback by Type"
            )
            fig_type.update_layout(height=300)
            st.plotly_chart(fig_type, use_container_width=True)
        
        with col2:
            # By priority
            priority_counts = {}
            for feedback in feedback_data:
                priority = feedback.get('priority', 'medium')
                priority_counts[priority] = priority_counts.get(priority, 0) + 1
            
            # Order by priority
            priority_order = ['critical', 'high', 'medium', 'low']
            ordered_priorities = {p: priority_counts.get(p, 0) for p in priority_order if p in priority_counts}
            
            # Create dataframe for plotly
            df_priority = pd.DataFrame({
                'priority': list(ordered_priorities.keys()),
                'count': list(ordered_priorities.values())
            })
            
            fig_priority = px.bar(
                df_priority,
                x='priority',
                y='count',
                title="Feedback by Priority",
                color='priority',
                color_discrete_map={
                    'critical': 'red',
                    'high': 'orange', 
                    'medium': 'yellow',
                    'low': 'green'
                }
            )
            fig_priority.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig_priority, use_container_width=True)
    
    def render_recent_feedback(self, feedback_data: List[Dict]):
        """Render recent feedback items"""
        st.markdown("### **Recent Feedback**")
        
        if not feedback_data:
            st.info("No feedback available")
            return
        
        # Sort by timestamp (most recent first)
        sorted_feedback = sorted(
            feedback_data, 
            key=lambda x: x.get('timestamp', ''), 
            reverse=True
        )[:10]  # Show last 10
        
        for i, feedback in enumerate(sorted_feedback):
            with st.expander(f"**{feedback.get('type', 'general').title()}** - {feedback.get('message', '')[:50]}...", expanded=i == 0):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"**Message:** {feedback.get('message', 'No message')}")
                    st.markdown(f"**Page:** {feedback.get('page', 'Unknown')}")
                    st.markdown(f"**Time:** {feedback.get('timestamp', 'Unknown')}")
                    
                    if feedback.get('context', {}).get('suggested_fixes'):
                        st.markdown("**Suggested Fixes:**")
                        for fix in feedback['context']['suggested_fixes']:
                            st.markdown(f"- {fix}")
                
                with col2:
                    priority = feedback.get('priority', 'medium')
                    color_map = {
                        'critical': 'red',
                        'high': 'orange',
                        'medium': 'yellow', 
                        'low': 'green'
                    }
                    st.markdown(f"**Priority:** :{color_map.get(priority, 'gray')}[{priority.title()}]")
                    
                    resolved = feedback.get('resolved', False)
                    st.markdown(f"**Status:** {'Resolved' if resolved else 'Open'}")
    
    def render_process_improvements(self, improvements: List[Dict]):
        """Render process improvement suggestions"""
        st.markdown("### **Process Improvements**")
        
        if not improvements:
            st.info("No improvements suggested yet")
            return
        
        for improvement in improvements:
            priority_color = {
                'critical': 'red',
                'high': 'orange',
                'medium': 'yellow',
                'low': 'green'
            }.get(improvement.get('priority', 'medium'), 'gray')
            
            with st.expander(f"**{improvement.get('type', 'general').title()}** - {improvement.get('issue', 'No issue')}", 
                           expanded=improvement.get('priority') in ['critical', 'high']):
                
                st.markdown(f"**Issue:** {improvement.get('issue', 'No issue described')}")
                st.markdown(f"**Suggestion:** {improvement.get('suggestion', 'No suggestion')}")
                st.markdown(f"**Priority:** :{priority_color}[{improvement.get('priority', 'medium').title()}]")
                
                if improvement.get('frequency'):
                    st.markdown(f"**Frequency:** {improvement['frequency']} occurrences")
                
                # Action buttons
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Implement", key=f"implement_{improvement.get('type', 'unknown')}"):
                        st.success("Implementation plan created!")
                with col2:
                    if st.button("Dismiss", key=f"dismiss_{improvement.get('type', 'unknown')}"):
                        st.info("Improvement dismissed")
    
    def clear_feedback(self):
        """Clear all feedback data"""
        try:
            if self.feedback_file.exists():
                self.feedback_file.unlink()
            
            if chatbubble:
                chatbubble.feedback_queue.clear()
            
            st.success("All feedback cleared!")
        except Exception as e:
            st.error(f"Error clearing feedback: {e}")
    
    def render(self):
        """Main render method"""
        self.render_header()
        
        # Load data
        feedback_data = self.load_feedback_data()
        improvements = self.get_process_improvements()
        
        # Overview metrics
        self.render_overview_metrics(feedback_data)
        
        st.markdown("---")
        
        # Charts
        col1, col2 = st.columns(2)
        with col1:
            self.render_feedback_trends(feedback_data)
        with col2:
            self.render_feedback_breakdown(feedback_data)
        
        st.markdown("---")
        
        # Detailed sections
        col1, col2 = st.columns(2)
        with col1:
            self.render_recent_feedback(feedback_data)
        with col2:
            self.render_process_improvements(improvements)

# Main execution
if __name__ == "__main__":
    dashboard = FeedbackDashboard()
    dashboard.render()


# Add Advanced Chatbubble (Port 8508)
if port_chatbubble_manager:
    try:
        advanced_chatbubble = port_chatbubble_manager.get_chatbubble(8508)
        chatbubble_html = advanced_chatbubble.render_advanced_chatbubble_html()
        st.markdown(chatbubble_html, unsafe_allow_html=True)
    except Exception as e:
        st.sidebar.info(f"Advanced Chatbubble unavailable: {e}")
