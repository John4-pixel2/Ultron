#!/usr/bin/env python3
"""🍷 AI University Improvement Tracker - Streamlit Dashboard"""

import streamlit as st
import json
from pathlib import Path
from datetime import datetime

# Add src to path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.decision_trends import analyze_decision_trends, get_weekly_summary

st.set_page_config(page_title="🍷 AI University Improvement Tracker", layout="wide")

st.title("🍷 AI University Improvement Tracker")
st.markdown("Track your AI infrastructure improvement week-over-week")

# Load weekly reports
reports_dir = Path("reports/weekly")
reports = []

if reports_dir.exists():
    for report_file in sorted(reports_dir.glob("week_*.json")):
        try:
            with open(report_file, 'r') as f:
                reports.append(json.load(f))
        except:
            continue

# Check if we have data
if not reports:
    st.warning("📭 No weekly reports yet.")
    st.info("Run this command to generate your first report:")
    st.code("python3 scripts/weekly_learning_assessment.py", language="bash")
    
    # Show placeholder metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("PM Quotient", "--", help="Project management capability")
    with col2:
        st.metric("Competent Skills", "--", help="Skills at competent level or higher")
    with col3:
        st.metric("Pattern Matching", "--", help="Pattern recognition improvement")
    with col4:
        st.metric("Strategic Thinking", "--", help="Strategic thinking improvement")
    
    st.stop()

# Latest report
latest = reports[-1]

# Key metrics row
st.subheader("📊 Current Week Metrics")
col1, col2, col3, col4 = st.columns(4)

with col1:
    pm_quotient = latest['pm_metrics']['pm_quotient']
    st.metric(
        "PM Quotient",
        f"{pm_quotient:.1%}",
        delta=f"{latest.get('trend_analysis', {}).get('pm_quotient_change', 0):+.1%}" if latest.get('trend_analysis') else None
    )

with col2:
    competent = latest['skill_metrics']['competent_skills']
    total = latest['skill_metrics']['total_skills']
    st.metric(
        "Competent Skills",
        f"{competent}/{total}",
        delta=f"{latest.get('trend_analysis', {}).get('competent_skills_change', 0):+d}" if latest.get('trend_analysis') else None
    )

with col3:
    pattern = latest['learning_metrics']['pattern_matching_improvement']
    st.metric(
        "Pattern Matching",
        f"{pattern:.1%}",
        help="Improvement in pattern recognition"
    )

with col4:
    strategic = latest['learning_metrics']['strategic_thinking_improvement']
    st.metric(
        "Strategic Thinking",
        f"{strategic:.1%}",
        delta=f"{latest.get('trend_analysis', {}).get('strategic_thinking_change', 0):+.1%}" if latest.get('trend_analysis') else None,
        help="Improvement in strategic thinking"
    )

# Production readiness indicator
st.subheader("🚀 Production Readiness")
ready = latest['skill_metrics']['ready_for_production']
if ready:
    st.success("✅ System is ready for production deployment")
else:
    progress = competent / 3  # Need 3 competent skills minimum
    st.progress(min(progress, 1.0), text=f"Progress: {competent}/3 skills needed for production")

# Trend charts
if len(reports) > 1:
    st.subheader("📈 Trends Over Time")
    
    # Prepare data for charts
    weeks = [r['week'] for r in reports]
    pm_trend = [r['pm_metrics']['pm_quotient'] for r in reports]
    skills_trend = [r['skill_metrics']['competent_skills'] for r in reports]
    strategic_trend = [r['learning_metrics']['strategic_thinking_improvement'] for r in reports]
    pattern_trend = [r['learning_metrics']['pattern_matching_improvement'] for r in reports]
    
    # Create trend data
    chart_data = {
        "Week": weeks,
        "PM Quotient": pm_trend,
        "Competent Skills": skills_trend,
        "Strategic Thinking": strategic_trend,
        "Pattern Matching": pattern_trend
    }
    
    # Display charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.line_chart(
            {"Week": weeks, "PM Quotient": pm_trend},
            x="Week",
            y="PM Quotient"
        )
        st.caption("Project Management Quotient over time")
    
    with col2:
        st.line_chart(
            {"Week": weeks, "Competent Skills": skills_trend},
            x="Week",
            y="Competent Skills"
        )
        st.caption("Number of competent skills")
    
    col3, col4 = st.columns(2)
    
    with col3:
        st.line_chart(
            {"Week": weeks, "Strategic Thinking": strategic_trend},
            x="Week",
            y="Strategic Thinking"
        )
        st.caption("Strategic thinking improvement")
    
    with col4:
        st.line_chart(
            {"Week": weeks, "Pattern Matching": pattern_trend},
            x="Week",
            y="Pattern Matching"
        )
        st.caption("Pattern matching improvement")
else:
    st.info("📊 Need 2+ weeks of data for trend charts. Run the assessment again next week!")

# Decision framework summary
st.subheader("🧠 Decision Framework Health")
try:
    decision_data = analyze_decision_trends()
    
    if decision_data:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Decisions", decision_data['total_decisions'])
        
        with col2:
            completed_rate = decision_data.get('completed_adopt_rate', 0)
            st.metric(
                "Adoption Rate",
                f"{completed_rate:.1%}",
                help="Percentage of completed decisions that were adopted"
            )
        
        with col3:
            st.metric("Recent Activity", decision_data['recent_activity'], help="Decisions in last 7 days")
        
        # Health status
        if decision_data['health_status'] == 'healthy':
            st.success("✅ Decision framework is healthy - most decisions lead to adoption")
        elif decision_data['health_status'] == 'mixed':
            st.warning("⚠️ Mixed decision outcomes - significant adaptation needed")
        else:
            st.error("❌ Concerning decision pattern - high abandonment rate")
    else:
        st.info("No decisions logged yet. Start using the decision framework!")
        
except Exception as e:
    st.error(f"Error loading decision data: {e}")

# Weekly insights
st.subheader("📝 Weekly Insights")
if latest.get('trend_analysis') and latest['trend_analysis']:
    for metric, change in latest['trend_analysis'].items():
        emoji = "📈" if change > 0 else "📉" if change < 0 else "➡️"
        # Format based on metric type
        if "skills" in metric:
            formatted_change = f"{change:+d}"
        else:
            formatted_change = f"{change:+.1%}"
        
        # Make metric name readable
        readable_name = metric.replace('_change', '').replace('_', ' ').title()
        st.write(f"{emoji} **{readable_name}**: {formatted_change}")
else:
    st.write("📝 First week captured — no trend data yet. Run again next week to see changes!")

# Action items based on metrics
st.subheader("🎯 Recommended Actions")

actions = []

# PM Quotient recommendations
if latest['pm_metrics']['pm_quotient'] < 0.6:
    actions.append("📈 **Improve PM Quotient**: Focus on goal definition and task breakdown skills")

# Skills recommendations
if latest['skill_metrics']['competent_skills'] < 3:
    actions.append("🧠 **Build More Skills**: Practice skills in sandbox/knowledge_skills.py")

# Strategic thinking recommendations
if latest['learning_metrics']['strategic_thinking_improvement'] < 0.2:
    actions.append("🎓 **Enhance Strategic Thinking**: Work on complex multi-step problems")

# Decision recommendations
if decision_data and decision_data.get('recent_activity', 0) < 2:
    actions.append("🧠 **Log More Decisions**: Use decision framework for architectural choices")

if actions:
    for action in actions:
        st.write(action)
else:
    st.success("✅ All metrics looking good! Keep tracking weekly to maintain momentum.")

# Footer with next steps
st.divider()
st.caption("📅 **Next Steps**: Run `python3 scripts/weekly_learning_assessment.py` weekly to track improvement")
st.caption(f"📊 Last updated: {latest['date'][:10]} (Week {latest['week']})")
