#!/usr/bin/env python3
"""
📊 Strategic Plans Dashboard - Streamlit Dashboard für strategische Pläne
Zeigt MasterSommelier Pläne, Approval-Workflow, Audit-Daten
"""

import streamlit as st
import json
import asyncio
from datetime import datetime
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Import unserer Agenten
import sys
sys.path.append(str(Path(__file__).parent.parent))
from src.agents.human_in_the_loop_agent import HumanInTheLoopAgent
from src.core.system_audit_orchestrator import SystemAuditOrchestrator

# Streamlit Konfiguration
st.set_page_config(
    page_title="Strategic Plans Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
    .status-pending {
        color: #ffaa00;
        font-weight: bold;
    }
    .status-approved {
        color: #00ff00;
        font-weight: bold;
    }
    .status-rejected {
        color: #ff0000;
        font-weight: bold;
    }
    .status-modified {
        color: #0088ff;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


def load_approval_agent():
    """Lädt oder erstellt Human-in-the-Loop Agent"""
    if "approval_agent" not in st.session_state:
        st.session_state.approval_agent = HumanInTheLoopAgent()
    return st.session_state.approval_agent


def load_audit_orchestrator():
    """Lädt oder erstellt Audit Orchestrator"""
    if "audit_orchestrator" not in st.session_state:
        st.session_state.audit_orchestrator = SystemAuditOrchestrator()
    return st.session_state.audit_orchestrator


def main():
    """Haupt-Dashboard Funktion"""
    
    # Header
    st.markdown('<h1 class="main-header">📊 Strategic Plans Dashboard</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 Dashboard Controls")
        
        # Refresh Button
        if st.button("🔄 Refresh Data"):
            st.session_state.approval_agent = HumanInTheLoopAgent()
            st.session_state.audit_orchestrator = SystemAuditOrchestrator()
            st.success("Data refreshed!")
            st.rerun()
        
        st.markdown("---")
        st.header("📊 Statistics")
        
        # Load Agents
        approval_agent = load_approval_agent()
        audit_orchestrator = load_audit_orchestrator()
        
        # Approval Statistics
        stats = approval_agent.get_statistics()
        st.metric("Total Requests", stats["total_requests"])
        st.metric("Pending", stats["pending"])
        st.metric("Approved", stats["approved"])
        st.metric("Rejected", stats["rejected"])
        st.metric("Modified", stats["modified"])
        
        st.markdown("---")
        
        # Audit Statistics
        audit_report = audit_orchestrator.generate_audit_report()
        st.metric("Audit Entries", audit_report["summary"]["total_entries"])
        st.metric("Active Entries", audit_report["summary"]["active_entries"])
        st.metric("Verification Rate", f"{audit_report['summary']['verification_rate']:.1f}%")
    
    # Main Content
    approval_agent = load_approval_agent()
    audit_orchestrator = load_audit_orchestrator()
    
    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Pending Approvals", 
        "✅ Approved Plans", 
        "📊 Audit Data", 
        "📈 Analytics"
    ])
    
    with tab1:
        st.header("📋 Pending Approvals")
        
        pending_requests = approval_agent.get_pending_requests()
        
        if pending_requests:
            for request in pending_requests:
                with st.expander(f"📋 {request.request_id} - {request.plan.get('strategy_type', 'N/A')}"):
                    st.write(f"**Created:** {request.created_at}")
                    st.write(f"**Status:** <span class='status-pending'>PENDING</span>", unsafe_allow_html=True)
                    
                    st.markdown("**Plan Details:**")
                    st.json(request.plan)
                    
                    st.markdown("---")
                    
                    # Approval Actions
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if st.button("✅ Approve", key=f"approve_{request.request_id}"):
                            asyncio.run(approval_agent.approve_plan(
                                request.request_id,
                                user_feedback="Approved via dashboard",
                                approved_by="dashboard_user"
                            ))
                            st.success("Plan approved!")
                            st.rerun()
                    
                    with col2:
                        if st.button("❌ Reject", key=f"reject_{request.request_id}"):
                            feedback = st.text_input("Rejection reason:", key=f"reject_feedback_{request.request_id}")
                            if feedback:
                                asyncio.run(approval_agent.reject_plan(
                                    request.request_id,
                                    user_feedback=feedback,
                                    rejected_by="dashboard_user"
                                ))
                                st.error("Plan rejected!")
                                st.rerun()
                    
                    with col3:
                        if st.button("✏️ Modify", key=f"modify_{request.request_id}"):
                            st.info("Modification feature coming soon!")
        else:
            st.info("No pending approvals")
    
    with tab2:
        st.header("✅ Approved Plans")
        
        # Get all requests
        all_requests = approval_agent.requests
        approved_requests = [r for r in all_requests.values() if r.status.value == "approved"]
        
        if approved_requests:
            for request in approved_requests:
                with st.expander(f"✅ {request.request_id} - {request.plan.get('strategy_type', 'N/A')}"):
                    st.write(f"**Created:** {request.created_at}")
                    st.write(f"**Approved:** {request.approved_at}")
                    st.write(f"**Approved by:** {request.approved_by}")
                    st.write(f"**Feedback:** {request.user_feedback or 'N/A'}")
                    
                    st.markdown("**Plan Details:**")
                    st.json(request.plan)
                    
                    st.markdown("---")
                    
                    # Execute Plan
                    if st.button("🚀 Execute Plan", key=f"execute_{request.request_id}"):
                        with st.spinner("Executing plan..."):
                            result = asyncio.run(approval_agent.execute_approved_plan(request.request_id))
                            if result["success"]:
                                st.success(f"Plan executed successfully! Execution time: {result['execution_time']}s")
                            else:
                                st.error(f"Execution failed: {result.get('error', 'Unknown error')}")
        else:
            st.info("No approved plans")
    
    with tab3:
        st.header("📊 Audit Data")
        
        # Audit Categories
        categories_data = audit_report["summary"]["categories"]
        
        # Category Distribution Chart
        st.subheader("Category Distribution")
        fig = px.bar(
            x=list(categories_data.keys()),
            y=list(categories_data.values()),
            title="Entries by Category",
            labels={"x": "Category", "y": "Count"},
            color=list(categories_data.values()),
            color_continuous_scale="viridis"
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Recent Audit Entries
        st.subheader("Recent Audit Entries")
        entries = audit_orchestrator.get_entries_by_category("insights")
        
        if entries:
            # Convert to DataFrame
            df_data = []
            for entry_id, entry in list(entries.items())[-10:]:
                df_data.append({
                    "ID": entry_id,
                    "Name": entry["name"],
                    "Status": entry["status"],
                    "Last Verified": entry["last_verified"]
                })
            
            df = pd.DataFrame(df_data)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No audit entries")
    
    with tab4:
        st.header("📈 Analytics")
        
        # Approval Statistics Over Time
        st.subheader("Approval Statistics")
        
        stats = approval_agent.get_statistics()
        
        # Pie Chart
        fig = px.pie(
            values=[stats["pending"], stats["approved"], stats["rejected"], stats["modified"]],
            names=["Pending", "Approved", "Rejected", "Modified"],
            title="Approval Status Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Success Rate
        total_decided = stats["approved"] + stats["rejected"] + stats["modified"]
        if total_decided > 0:
            success_rate = (stats["approved"] + stats["modified"]) / total_decided * 100
            st.metric("Success Rate", f"{success_rate:.1f}%")
        else:
            st.metric("Success Rate", "N/A")
        
        st.markdown("---")
        
        # Audit Health
        st.subheader("Audit Health")
        health_status = audit_report["summary"]["health_status"]
        
        if health_status == "healthy":
            st.success(f"Health Status: {health_status.upper()}")
        elif health_status == "warning":
            st.warning(f"Health Status: {health_status.upper()}")
        else:
            st.error(f"Health Status: {health_status.upper()}")
    
    # Footer
    st.markdown("---")
    st.markdown(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    st.markdown("**Dashboard Version:** 1.0")


if __name__ == "__main__":
    main()
