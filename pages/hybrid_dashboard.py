#!/usr/bin/env python3
"""
🍷🚀 Hybrid Dashboard Integration
Streamlit Dashboard für Master Sommelier + Verdent Hybrid System
"""

import streamlit as st
import asyncio
import json
import time
from datetime import datetime
from pathlib import Path
import sys

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from integration.master_sommelier_verdant_bridge import (
    initialize_hybrid_bridge,
    get_hybrid_bridge
)

# Page Config
st.set_page_config(
    page_title="🍷🚀 Master Sommelier + Verdent Hybrid",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.metric-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 20px;
    border-radius: 10px;
    color: white;
    margin: 10px 0;
}
.engine-card {
    background: #f8f9fa;
    padding: 15px;
    border-radius: 8px;
    border-left: 4px solid #007bff;
    margin: 10px 0;
}
.success { color: #28a745; }
.warning { color: #ffc107; }
.error { color: #dc3545; }
</style>
""", unsafe_allow_html=True)

# Initialize Hybrid Bridge
@st.cache_resource
def get_bridge():
    """Initialisiert und cached die Hybrid Bridge"""
    return initialize_hybrid_bridge()

def main():
    """Main Dashboard Function"""
    
    bridge = get_bridge()
    
    # Header
    st.title("🍷🚀 Master Sommelier + Verdent Hybrid System")
    st.markdown("---")
    
    # Sidebar Navigation
    st.sidebar.title("🎛️ Hybrid Control")
    
    page = st.sidebar.selectbox(
        "Wähle Seite:",
        ["🎯 Task Execution", "📊 System Metrics", "🧠 Proactive Insights", "⚙️ Engine Status"]
    )
    
    if page == "🎯 Task Execution":
        task_execution_page(bridge)
    elif page == "📊 System Metrics":
        metrics_page(bridge)
    elif page == "🧠 Proactive Insights":
        insights_page(bridge)
    elif page == "⚙️ Engine Status":
        engine_status_page(bridge)

def task_execution_page(bridge):
    """Task Execution Page"""
    
    st.header("🎯 Intelligente Task Execution")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📝 Task Eingabe")
        
        task_input = st.text_area(
            "Gib deine Task in natürlicher Sprache ein:",
            placeholder="z.B. 'Erstelle eine sichere REST API für User Management mit Tests'",
            height=100
        )
        
        col2a, col2b = st.columns(2)
        with col2a:
            priority = st.selectbox("Priority:", ["low", "medium", "high"])
        with col2b:
            privacy = st.selectbox("Privacy:", ["auto", "high", "medium", "low"])
        
        if st.button("🚀 Task Ausführen", type="primary"):
            if task_input:
                with st.spinner("🤖 Analysiere und führe Task aus..."):
                    try:
                        # Async Task Execution
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        
                        result = loop.run_until_complete(
                            bridge.intelligent_task_distribution(
                                task_input,
                                {"priority": priority, "privacy_level": privacy}
                            )
                        )
                        
                        # Ergebnis anzeigen
                        st.success("✅ Task erfolgreich abgeschlossen!")
                        
                        st.subheader("📋 Ergebnis")
                        col_result1, col_result2, col_result3 = st.columns(3)
                        
                        with col_result1:
                            st.metric("🤖 Engine", result.execution_engine.upper())
                        with col_result2:
                            st.metric("⏱️  Zeit", f"{result.execution_time:.2f}s")
                        with col_result3:
                            st.metric("🎯 Confidence", f"{result.confidence:.2f}")
                        
                        # Details
                        with st.expander("📊 Details & Recommendations"):
                            st.json(result.analysis.__dict__)
                            
                            if result.result.get("recommendations"):
                                st.subheader("💡 Recommendations")
                                for rec in result.result.get("recommendations", []):
                                    st.write(f"• {rec}")
                        
                    except Exception as e:
                        st.error(f"❌ Task Ausführung fehlgeschlagen: {e}")
                    finally:
                        loop.close()
            else:
                st.warning("⚠️ Bitte gib eine Task ein")
    
    with col2:
        st.subheader("📈 Quick Stats")
        metrics = bridge.get_routing_metrics()
        
        st.markdown(f"""
        <div class="metric-card">
            <h3>📊 Total Requests</h3>
            <h2>{metrics.get('total_requests', 0)}</h2>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="metric-card">
            <h3>✅ Success Rate</h3>
            <h2>{metrics.get('success_rate', 0):.1%}</h2>
        </div>
        """, unsafe_allow_html=True)

def metrics_page(bridge):
    """System Metrics Page"""
    
    st.header("📊 Hybrid System Metrics")
    
    metrics = bridge.get_routing_metrics()
    
    # Overview Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("🏠 Local", f"{metrics.get('local_percentage', 0):.1f}%")
    with col2:
        st.metric("🚀 Verdent", f"{metrics.get('verdant_percentage', 0):.1f}%")
    with col3:
        st.metric("🔄 Hybrid", f"{metrics.get('hybrid_percentage', 0):.1f}%")
    with col4:
        st.metric("⏱️  Avg Time", f"{metrics.get('average_routing_time', 0):.2f}s")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Execution Distribution")
        
        # Pie Chart Data
        chart_data = {
            'Engine': ['Local', 'Verdent', 'Hybrid'],
            'Count': [
                metrics.get('local_executions', 0),
                metrics.get('verdant_executions', 0),
                metrics.get('hybrid_executions', 0)
            ]
        }
        
        st.bar_chart(chart_data)
    
    with col2:
        st.subheader("📈 Performance Trends")
        
        # Performance over time (simulated)
        time_data = {
            'Time': ['Now-5', 'Now-4', 'Now-3', 'Now-2', 'Now-1', 'Now'],
            'Response Time': [1.2, 1.5, 1.1, 1.8, 1.3, metrics.get('average_routing_time', 0)]
        }
        
        st.line_chart(time_data)
    
    # Detailed Metrics
    st.subheader("🔍 Detailed Metrics")
    st.json(metrics)

def insights_page(bridge):
    """Proactive Insights Page"""
    
    st.header("🧠 Proactive Insights")
    
    if st.button("🔄 Insights Refresh"):
        with st.spinner("🧠 Generiere proaktive Insights..."):
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                insights = loop.run_until_complete(bridge.get_proactive_insights())
                
                if insights:
                    for i, insight in enumerate(insights):
                        priority_color = {
                            'high': 'error',
                            'medium': 'warning', 
                            'low': 'success'
                        }.get(insight.priority, 'info')
                        
                        with st.expander(f"🎯 {insight.title} ({insight.priority.upper()})"):
                            st.write(f"**Type:** {insight.type}")
                            st.write(f"**Description:** {insight.description}")
                            st.write(f"**Confidence:** {insight.confidence:.2f}")
                            
                            if insight.action_items:
                                st.write("**Action Items:**")
                                for item in insight.action_items:
                                    st.write(f"• {item}")
                            
                            if insight.context:
                                st.write("**Context:**")
                                st.json(insight.context)
                else:
                    st.info("📭 Keine proaktiven Insights verfügbar")
                
                loop.close()
                
            except Exception as e:
                st.error(f"❌ Insights Generierung fehlgeschlagen: {e}")
    
    else:
        st.info("👆 Klicke auf '🔄 Insights Refresh' um proaktive Insights zu laden")

def engine_status_page(bridge):
    """Engine Status Page"""
    
    st.header("⚙️ Engine Status")
    
    metrics = bridge.get_routing_metrics()
    
    # Engine Status Cards
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status_ms = "✅ Healthy" if metrics.get('master_sommelier_available') else "❌ Unhealthy"
        st.markdown(f"""
        <div class="engine-card">
            <h3>🍷 Master Sommelier</h3>
            <p><strong>Status:</strong> {status_ms}</p>
            <p><strong>Description:</strong> Lokale LLM Engine</p>
            <p><strong>Best for:</strong> Privacy-sensitive tasks, Quick analysis</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        status_verdant = "✅ Healthy" if metrics.get('verdant_available') else "❌ Unavailable"
        st.markdown(f"""
        <div class="engine-card">
            <h3>🚀 Verdent AI</h3>
            <p><strong>Status:</strong> {status_verdant}</p>
            <p><strong>Description:</strong> Multi-Agent Swarm System</p>
            <p><strong>Best for:</strong> Complex tasks, Parallel execution</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="engine-card">
            <h3>🔄 Hybrid Bridge</h3>
            <p><strong>Status:</strong> ✅ Healthy</p>
            <p><strong>Description:</strong> Intelligent Routing Layer</p>
            <p><strong>Best for:</strong> Optimal engine selection</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Routing Logic
    st.subheader("🧠 Intelligent Routing Logic")
    
    st.markdown("""
    ### 📋 Routing Decision Matrix
    
    | Privacy Level | Complexity | Verdent Available | Selected Engine |
    |---------------|-------------|-------------------|-----------------|
    | High | Any | Yes/No | **Local** (Privacy-First) |
    | Any | High | Yes | **Verdent** (Multi-Agent) |
    | Low/Medium | Low | Yes/No | **Local** (Fast) |
    | Medium | Medium | Yes | **Hybrid** (Balanced) |
    | Any | Any | No | **Local** (Fallback) |
    
    ### 🎯 Key Principles
    
    1. **Privacy-First**: Sensitive Daten immer lokal
    2. **Complexity-Based**: Hohe Komplexität → Multi-Agenten
    3. **Performance-Optimized**: Einfache Tasks lokal (schneller)
    4. **Graceful Fallback**: Ohne Verdent lokal weiterarbeiten
    """)

if __name__ == "__main__":
    main()
