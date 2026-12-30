"""
Performance Dashboard mit Echtzeit-Updates
"""
from datetime import datetime, timedelta

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from success_tracker.core import SuccessTracker


def create_performance_dashboard():
    """Erstellt interaktives Performance Dashboard."""
    st.set_page_config(page_title='Success Tracker Dashboard', page_icon='🎯', layout='wide')
    st.title('🎯 Success Tracker Dashboard - PythonProject10')
    tracker = SuccessTracker('.')
    st.sidebar.header('⚙️ Konfiguration')
    days_to_show = st.sidebar.slider('Tage anzeigen', 7, 90, 30)
    auto_refresh = st.sidebar.checkbox('Auto-Refresh (30s)', value=False)
    if auto_refresh:
        st.rerun()
    col1, col2, col3, col4 = st.columns(4)
    latest_report = tracker.get_latest_report()
    if latest_report:
        with col1:
            st.metric('Gesundheitsstatus', latest_report.summary.get('overall_health', 'unknown').title(), delta=None)
        with col2:
            active_alerts = len([a for a in latest_report.alerts if a['level'] == 'critical'])
            st.metric('Kritische Alerts', active_alerts)
        with col3:
            total_metrics = len(latest_report.metrics)
            st.metric('Überwachte Metriken', total_metrics)
        with col4:
            last_update = latest_report.timestamp.strftime('%H:%M')
            st.metric('Letztes Update', last_update)
    st.header('📈 Metrik-Trends')
    metrics_to_plot = ['pylint_score', 'test_coverage', 'security_issues', 'cyclomatic_complexity']
    for metric_name in metrics_to_plot:
        history = tracker.get_metric_history(metric_name, days_to_show)
        if history:
            fig = go.Figure()
            timestamps = [s.timestamp for s in history]
            values = [s.value for s in history]
            fig.add_trace(go.Scatter(x=timestamps, y=values, mode='lines+markers', name=metric_name.replace('_', ' ').title(), line=dict(width=3)))
            fig.update_layout(title=f'{metric_name.replace('_', ' ').title()} - Letzte {days_to_show} Tage', xaxis_title='Zeit', yaxis_title='Wert', height=400)
            st.plotly_chart(fig, use_container_width=True)
    st.header('🎯 Meilenstein-Fortschritt')
    for milestone in tracker.milestones:
        progress = milestone.progress
        col1, col2 = st.columns([3, 1])
        with col1:
            st.subheader(milestone.name)
            st.progress(progress)
            st.caption(milestone.description)
        with col2:
            status_emoji = '✅' if milestone.status == 'achieved' else '🔄'
            st.metric('Status', f'{status_emoji} {progress:.1%}', delta=f'{milestone.status}')
    if latest_report and latest_report.alerts:
        st.header('🚨 Aktuelle Alerts')
        for alert in latest_report.alerts:
            alert_type = 'error' if alert['level'] == 'critical' else 'warning'
            st.alert(f'**{alert['metric_name']}**: {alert['message']}', icon='🚨' if alert_type == 'error' else '⚠️')
if __name__ == '__main__':
    create_performance_dashboard()
