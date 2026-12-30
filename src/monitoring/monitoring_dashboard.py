#!/usr/bin/env python3
"""
Monitoring Dashboard - Real-time System Health
Streamlit dashboard for monitoring Feedback API and Dashboard performance
"""

import asyncio
import json
import logging
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from pathlib import Path
import sys

# Add project root to path
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

try:
    from src.monitoring.feedback_monitor import FeedbackMonitor
    from src.monitoring.dashboard_monitor import DashboardMonitor
except ImportError:
    # Fallback to relative imports
    from feedback_monitor import FeedbackMonitor
    from dashboard_monitor import DashboardMonitor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MonitoringDashboard:
    """Real-time monitoring dashboard"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.parent.parent
        self.feedback_monitor = FeedbackMonitor(self.project_root)
        self.dashboard_monitor = DashboardMonitor(self.project_root)
        
        # Page configuration
        st.set_page_config(
            page_title="System Monitoring Dashboard",
            page_icon=":chart_with_upwards_trend:",
            layout="wide",
            initial_sidebar_state="expanded"
        )
    
    def run(self):
        """Run the monitoring dashboard"""
        st.title(":chart_with_upwards_trend: System Monitoring Dashboard")
        st.markdown("---")
        
        # Sidebar controls
        self._render_sidebar()
        
        # Main content
        tab1, tab2, tab3 = st.tabs([":gear: System Health", ":bar_chart: Analytics", ":warning: Alerts"])
        
        with tab1:
            self._render_system_health()
        
        with tab2:
            self._render_analytics()
        
        with tab3:
            self._render_alerts()
    
    def _render_sidebar(self):
        """Render sidebar controls"""
        st.sidebar.header(":control_knobs: Controls")
        
        # Auto-refresh
        auto_refresh = st.sidebar.checkbox(":arrows_counterclockwise: Auto-refresh", value=True)
        refresh_interval = st.sidebar.slider(":stopwatch: Refresh interval (seconds)", 10, 300, 30)
        
        if auto_refresh:
            st.sidebar.success(f"Auto-refresh every {refresh_interval}s")
        else:
            st.sidebar.info("Manual refresh mode")
        
        # Manual refresh button
        if st.sidebar.button(":arrows_clockwise: Refresh Now"):
            st.rerun()
        
        st.sidebar.markdown("---")
        
        # Quick stats
        st.sidebar.header(":information_source: Quick Stats")
        
        # Get current status
        feedback_status = self.feedback_monitor.get_current_status()
        dashboard_summary = self.dashboard_monitor.get_dashboard_summary()
        
        st.sidebar.metric(
            "Feedback API", 
            feedback_status.get("status", "unknown").upper(),
            delta=None
        )
        
        st.sidebar.metric(
            "Dashboards", 
            f"{dashboard_summary.get('healthy_dashboards', 0)}/{dashboard_summary.get('total_dashboards', 0)}",
            delta=None
        )
        
        st.sidebar.metric(
            "Active Alerts", 
            feedback_status.get("active_alerts", 0),
            delta=None
        )
        
        st.sidebar.markdown("---")
        st.sidebar.mark(f"*Last updated: {datetime.now().strftime('%H:%M:%S')}*")
    
    def _render_system_health(self):
        """Render system health overview"""
        st.header(":gear: System Health Overview")
        
        # Create columns for key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        # Get current metrics
        feedback_status = self.feedback_monitor.get_current_status()
        dashboard_summary = self.dashboard_monitor.get_dashboard_summary()
        
        # Feedback API Status
        with col1:
            status_color = {
                "healthy": "normal",
                "warning": "inverse", 
                "critical": "off"
            }.get(feedback_status.get("status", "unknown"), "off")
            
            st.metric(
                ":robot_face: Feedback API",
                feedback_status.get("status", "unknown").upper(),
                delta=f"{feedback_status.get('api_response_time', 0):.2f}s",
                delta_color=status_color
            )
        
        # Dashboard Status
        with col2:
            healthy_dashboards = dashboard_summary.get('healthy_dashboards', 0)
            total_dashboards = dashboard_summary.get('total_dashboards', 0)
            
            st.metric(
                ":desktop_computer: Dashboards",
                f"{healthy_dashboards}/{total_dashboards}",
                delta="All healthy" if healthy_dashboards == total_dashboards else f"{total_dashboards - healthy_dashboards} issues",
                delta_color="normal" if healthy_dashboards == total_dashboards else "inverse"
            )
        
        # Active Users
        with col3:
            active_users = feedback_status.get("active_users", 0)
            st.metric(
                ":busts_in_silhouette: Active Users",
                active_users,
                delta="Active" if active_users > 0 else "No activity",
                delta_color="normal" if active_users > 0 else "off"
            )
        
        # Error Rate
        with col4:
            error_rate = feedback_status.get("error_rate", 0) * 100
            st.metric(
                ":warning: Error Rate",
                f"{error_rate:.1f}%",
                delta="Low" if error_rate < 5 else "High" if error_rate < 15 else "Critical",
                delta_color="normal" if error_rate < 5 else "inverse" if error_rate < 15 else "off"
            )
        
        st.markdown("---")
        
        # Detailed status sections
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader(":robot_face: Feedback API Details")
            
            if feedback_status.get("status") == "no_data":
                st.warning("No feedback data available yet")
            else:
                # API Response Time
                st.metric(
                    "Response Time",
                    f"{feedback_status.get('api_response_time', 0):.2f}s",
                    delta="Fast" if feedback_status.get('api_response_time', 0) < 1 else "Slow",
                    delta_color="normal" if feedback_status.get('api_response_time', 0) < 1 else "inverse"
                )
                
                # Recent Feedback
                st.metric(
                    "Recent Feedback (1h)",
                    feedback_status.get("feedback_count", 0),
                    delta="Active" if feedback_status.get("feedback_count", 0) > 0 else "No recent feedback"
                )
                
                # Alerts
                if feedback_status.get("alerts"):
                    st.error(":warning: Active Alerts:")
                    for alert in feedback_status.get("alerts", []):
                        st.write(f"  - {alert}")
        
        with col2:
            st.subheader(":desktop_computer: Dashboard Details")
            
            if dashboard_summary.get("status") == "no_data":
                st.warning("No dashboard data available yet")
            else:
                # Dashboard list
                dashboards = dashboard_summary.get("dashboards", {})
                for url, info in dashboards.items():
                    status_icon = {
                        "healthy": ":green_circle:",
                        "warning": ":yellow_circle:",
                        "critical": ":red_circle:"
                    }.get(info.get("status", "unknown"), ":white_circle:")
                    
                    st.write(f"{status_icon} `{url}`")
                    st.write(f"  - Response: {info.get('response_time', 0):.2f}s")
                    st.write(f"  - Status: {info.get('status_code', 'N/A')}")
                    st.write(f"  - CPU: {info.get('cpu_usage', 0):.1f}%")
                    st.write(f"  - Memory: {info.get('memory_usage', 0):.1f}%")
                    st.write("")
    
    def _render_analytics(self):
        """Render analytics charts"""
        st.header(":bar_chart: Performance Analytics")
        
        # Time range selector
        col1, col2 = st.columns([1, 3])
        with col1:
            time_range = st.selectbox(
                ":calendar: Time Range",
                ["1 Hour", "6 Hours", "24 Hours", "7 Days"],
                index=2
            )
        
        hours_map = {
            "1 Hour": 1,
            "6 Hours": 6, 
            "24 Hours": 24,
            "7 Days": 168
        }
        hours = hours_map[time_range]
        
        with col2:
            st.info(f"Showing metrics for the last {time_range.lower()}")
        
        # Get metrics summary
        feedback_summary = self.feedback_monitor.get_metrics_summary(hours)
        
        if "message" in feedback_summary:
            st.warning(feedback_summary["message"])
            return
        
        # Create charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader(":chart_with_upwards_trend: Response Time Trend")
            
            # Create sample data for demonstration
            timestamps = pd.date_range(
                start=datetime.now() - timedelta(hours=hours),
                end=datetime.now(),
                freq='5min'
            )
            
            # Simulate response time data
            response_times = [
                0.5 + 0.3 * (i % 10) / 10 + 0.1 * (i % 20) / 20 
                for i in range(len(timestamps))
            ]
            
            fig = px.line(
                x=timestamps, 
                y=response_times,
                title="API Response Time",
                labels={"x": "Time", "y": "Response Time (s)"}
            )
            fig.add_hline(y=2.0, line_dash="dash", line_color="red", annotation_text="Threshold")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader(":warning: Error Rate Trend")
            
            # Simulate error rate data
            error_rates = [
                max(0, 0.02 + 0.01 * (i % 15) / 15 - 0.005 * (i % 30) / 30)
                for i in range(len(timestamps))
            ]
            
            fig = px.line(
                x=timestamps,
                y=[rate * 100 for rate in error_rates],
                title="Error Rate (%)",
                labels={"x": "Time", "y": "Error Rate (%)"}
            )
            fig.add_hline(y=5.0, line_dash="dash", line_color="orange", annotation_text="Warning")
            fig.add_hline(y=15.0, line_dash="dash", line_color="red", annotation_text="Critical")
            st.plotly_chart(fig, use_container_width=True)
        
        # System performance metrics
        st.subheader(":gauge: System Performance")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            avg_response = feedback_summary.get("avg_response_time", 0)
            fig = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = avg_response,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Avg Response Time"},
                delta = {'reference': 1.0},
                gauge = {
                    'axis': {'range': [None, 3]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 1], 'color': "lightgray"},
                        {'range': [1, 2], 'color': "gray"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 2.0
                    }
                }
            ))
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            avg_error = feedback_summary.get("avg_error_rate", 0) * 100
            fig = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = avg_error,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Avg Error Rate (%)"},
                delta = {'reference': 5.0},
                gauge = {
                    'axis': {'range': [None, 20]},
                    'bar': {'color': "darkgreen"},
                    'steps': [
                        {'range': [0, 5], 'color': "lightgreen"},
                        {'range': [5, 15], 'color': "yellow"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 15.0
                    }
                }
            ))
            st.plotly_chart(fig, use_container_width=True)
        
        with col3:
            peak_users = feedback_summary.get("peak_active_users", 0)
            fig = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = peak_users,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Peak Active Users"},
                gauge = {
                    'axis': {'range': [None, max(10, peak_users + 5)]},
                    'bar': {'color': "purple"},
                    'steps': [
                        {'range': [0, 1], 'color': "lightgray"},
                        {'range': [1, 5], 'color': "gray"}
                    ]
                }
            ))
            st.plotly_chart(fig, use_container_width=True)
        
        with col4:
            total_feedback = feedback_summary.get("total_feedback", 0)
            fig = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = total_feedback,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Total Feedback"},
                gauge = {
                    'axis': {'range': [None, max(10, total_feedback + 5)]},
                    'bar': {'color': "orange"},
                    'steps': [
                        {'range': [0, 5], 'color': "lightyellow"},
                        {'range': [5, 15], 'color': "yellow"}
                    ]
                }
            ))
            st.plotly_chart(fig, use_container_width=True)
    
    def _render_alerts(self):
        """Render alerts section"""
        st.header(":warning: System Alerts")
        
        # Get current alerts
        feedback_status = self.feedback_monitor.get_current_status()
        active_alerts = feedback_status.get("active_alerts", 0)
        
        # Alert summary
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                ":exclamation: Active Alerts",
                active_alerts,
                delta="Critical" if active_alerts > 5 else "Normal" if active_alerts == 0 else "Warning",
                delta_color="off" if active_alerts > 5 else "normal" if active_alerts == 0 else "inverse"
            )
        
        with col2:
            # Count critical alerts
            critical_alerts = len([a for a in self.feedback_monitor.active_alerts if a.severity == "CRITICAL"])
            st.metric(
                ":rotating_light: Critical",
                critical_alerts,
                delta="Action needed" if critical_alerts > 0 else "None",
                delta_color="off" if critical_alerts > 0 else "normal"
            )
        
        with col3:
            # Count warning alerts
            warning_alerts = len([a for a in self.feedback_monitor.active_alerts if a.severity == "WARNING"])
            st.metric(
                ":warning: Warnings",
                warning_alerts,
                delta="Monitor" if warning_alerts > 0 else "None",
                delta_color="inverse" if warning_alerts > 0 else "normal"
            )
        
        st.markdown("---")
        
        # Alert details
        if self.feedback_monitor.active_alerts:
            st.subheader(":scroll: Active Alerts")
            
            for alert in self.feedback_monitor.active_alerts:
                severity_color = {
                    "CRITICAL": "red",
                    "WARNING": "orange",
                    "INFO": "blue"
                }.get(alert.severity, "gray")
                
                with st.expander(f":{severity_color}_circle: {alert.severity}: {alert.message}"):
                    st.write(f"**Type:** {alert.alert_type}")
                    st.write(f"**Time:** {alert.timestamp}")
                    st.write(f"**Severity:** {alert.severity}")
                    
                    # Action buttons
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button(f":check_mark: Acknowledge {alert.timestamp[:10]}"):
                            alert.resolved = True
                            st.success("Alert acknowledged")
                    with col2:
                        if st.button(f":wastebasket: Dismiss {alert.timestamp[:10]}"):
                            alert.resolved = True
                            st.info("Alert dismissed")
        else:
            st.success(":white_check_mark: No active alerts - System is healthy!")
        
        # Alert history
        st.markdown("---")
        st.subheader(":history: Recent Alert History")
        
        # Show recent metrics with alerts
        recent_metrics = self.feedback_monitor.metrics_history[-20:]  # Last 20 entries
        
        if recent_metrics:
            alert_data = []
            for metric in recent_metrics:
                if metric.alerts:
                    for alert in metric.alerts:
                        alert_data.append({
                            "Time": metric.timestamp,
                            "Alert": alert,
                            "Health": metric.system_health
                        })
            
            if alert_data:
                df = pd.DataFrame(alert_data)
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No recent alerts in history")
        else:
            st.info("No metrics history available")

def main():
    """Main function"""
    dashboard = MonitoringDashboard()
    dashboard.run()

if __name__ == "__main__":
    main()
