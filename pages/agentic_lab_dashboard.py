"""
🧪 Agentic Lab Dashboard
Streamlit Dashboard für Evolutionary Lab und Agent Development
Integriert mit Research Lab für Experiment Management
"""

import json
import threading
from datetime import datetime
from pathlib import Path

import streamlit as st

# Add Developer Chatbubble
try:
    from src.ui.chatbubble_integration import add_chatbubble_to_page, inject_global_styles
except ImportError:
    add_chatbubble_to_page = None
    inject_global_styles = None


st.set_page_config(
    page_title="Agentic Lab",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS für modernes Look
st.markdown(
    """
<style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }

    .hero-title {
        font-size: 2.4rem;
        font-weight: 700;
        background: linear-gradient(90deg, #FF6B6B, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    
    .hero-sub {
        color: #888;
        font-size: 0.95rem;
        margin-bottom: 1.5rem;
    }

    .lab-card {
        background: #1a1a2e;
        border: 1px solid #2a2a4a;
        border-left: 4px solid #FF6B6B;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.75rem;
        transition: all 0.3s ease;
    }
    
    .lab-card:hover {
        border-left-color: #4ECDC4;
        transform: translateX(4px);
    }

    .experiment-card {
        background: #16213e;
        border: 1px solid #2a4a2a;
        border-radius: 10px;
        padding: 1.2rem;
        margin-bottom: 1rem;
    }
    
    .experiment-card h4 {
        color: #4ECDC4;
        margin: 0 0 0.5rem 0;
        font-size: 1.1rem;
    }
    
    .progress-bar {
        background: #2a2a4a;
        border-radius: 10px;
        height: 8px;
        overflow: hidden;
        margin: 0.5rem 0;
    }
    
    .progress-fill {
        background: linear-gradient(90deg, #FF6B6B, #4ECDC4);
        height: 100%;
        border-radius: 10px;
        transition: width 0.3s ease;
    }
    
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
    }
    
    .status-active { background: #10B981; color: white; }
    .status-pending { background: #F59E0B; color: white; }
    .status-completed { background: #3B82F6; color: white; }
    .status-failed { background: #EF4444; color: white; }
</style>
""",
    unsafe_allow_html=True,
)

# ─── Header ───────────────────────────────────────────────────────────────────

st.markdown(
    """
<div style="text-align: center; padding: 2rem 0;">
    <h1 class="hero-title">🧪 Agentic Lab</h1>
    <p class="hero-sub">Evolutionary Agent Development & Research Platform</p>
</div>
""",
    unsafe_allow_html=True,
)

# ─── Navigation Tabs ──────────────────────────────────────────────────────────

tab1, tab2, tab3, tab4 = st.tabs(["🧬 Evolution Lab", "🔬 Research Lab", "📊 Analytics", "⚙️ Settings"])

with tab1:
    st.markdown("### 🧬 Evolutionary Agent Development")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### Active Experiments")
        
        # Simulierte Experimente
        experiments = [
            {
                "id": "exp_001",
                "name": "UI Specialist v2.0 Evolution",
                "type": "Agent Optimization",
                "status": "active",
                "progress": 67,
                "generation": 12,
                "fitness": 0.89,
                "description": "Evolving UI components for better user experience"
            },
            {
                "id": "exp_002", 
                "name": "Security Agent Enhancement",
                "type": "Skill Learning",
                "status": "pending",
                "progress": 25,
                "generation": 3,
                "fitness": 0.72,
                "description": "Training autonomous security response capabilities"
            },
            {
                "id": "exp_003",
                "name": "Multi-Agent Coordination",
                "type": "Swarm Intelligence", 
                "status": "completed",
                "progress": 100,
                "generation": 8,
                "fitness": 0.94,
                "description": "Optimizing agent communication patterns"
            }
        ]
        
        for exp in experiments:
            status_class = f"status-{exp['status']}"
            progress_color = "#FF6B6B" if exp['status'] == 'active' else "#4ECDC4"
            
            st.markdown(
                f"""
            <div class="experiment-card">
                <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.5rem;">
                    <div>
                        <h4>{exp['name']}</h4>
                        <p style="color: #888; font-size: 0.85rem; margin: 0;">{exp['description']}</p>
                    </div>
                    <span class="status-badge {status_class}">{exp['status']}</span>
                </div>
                
                <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin: 1rem 0;">
                    <div>
                        <div style="color: #888; font-size: 0.75rem; text-transform: uppercase;">Generation</div>
                        <div style="color: #eee; font-weight: 600;">{exp['generation']}</div>
                    </div>
                    <div>
                        <div style="color: #888; font-size: 0.75rem; text-transform: uppercase;">Fitness</div>
                        <div style="color: #eee; font-weight: 600;">{exp['fitness']:.2f}</div>
                    </div>
                    <div>
                        <div style="color: #888; font-size: 0.75rem; text-transform: uppercase;">Type</div>
                        <div style="color: #eee; font-weight: 600;">{exp['type']}</div>
                    </div>
                </div>
                
                <div style="margin-top: 1rem;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.25rem;">
                        <span style="color: #888; font-size: 0.85rem;">Progress</span>
                        <span style="color: #eee; font-size: 0.85rem;">{exp['progress']}%</span>
                    </div>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {exp['progress']}%; background: {progress_color};"></div>
                    </div>
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )
    
    with col2:
        st.markdown("#### Lab Statistics")
        
        stats = {
            "Total Experiments": 24,
            "Active Generations": 3,
            "Success Rate": "87.5%",
            "Avg Fitness": 0.82,
            "Population Size": 150,
            "Computing Hours": 1247
        }
        
        for stat_name, stat_value in stats.items():
            st.markdown(
                f"""
            <div class="lab-card">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="color: #888; font-size: 0.85rem;">{stat_name}</span>
                    <span style="color: #FF6B6B; font-weight: 600;">{stat_value}</span>
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )
        
        st.markdown("#### Quick Actions")
        
        if st.button("🧬 Start New Experiment", use_container_width=True):
            st.info("🚀 Experiment initialization started...")
        
        if st.button("📊 Export Results", use_container_width=True):
            st.success("📥 Results exported successfully!")
        
        if st.button("🔄 Reset Lab", use_container_width=True):
            st.warning("⚠️ Lab reset confirmation required")

with tab2:
    st.markdown("### 🔬 Research Lab Integration")
    
    # Research Lab Daten laden
    research_lab_path = Path(__file__).parent.parent / "research_lab"
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown("#### Active Research Projects")
        
        research_projects = [
            {
                "name": "BrowserUse Learning Integration",
                "domain": "web_automation",
                "status": "running",
                "progress": 73,
                "experiments": 5,
                "success_rate": 0.91
            },
            {
                "name": "Autonomous Research Methods",
                "domain": "autonomous_research", 
                "status": "completed",
                "progress": 100,
                "experiments": 12,
                "success_rate": 0.88
            },
            {
                "name": "Edge Deployment Optimization",
                "domain": "edge_deployment",
                "status": "failed",
                "progress": 45,
                "experiments": 3,
                "success_rate": 0.33
            }
        ]
        
        for project in research_projects:
            status_color = {
                "running": "#10B981",
                "completed": "#3B82F6", 
                "failed": "#EF4444"
            }.get(project["status"], "#6B7280")
            
            st.markdown(
                f"""
            <div class="experiment-card">
                <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.5rem;">
                    <div>
                        <h4 style="color: {status_color};">{project['name']}</h4>
                        <p style="color: #888; font-size: 0.85rem; margin: 0;">Domain: {project['domain'].replace('_', ' ').title()}</p>
                    </div>
                    <span class="status-badge status-{project['status']}">{project['status']}</span>
                </div>
                
                <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin: 1rem 0;">
                    <div>
                        <div style="color: #888; font-size: 0.75rem; text-transform: uppercase;">Progress</div>
                        <div style="color: #eee; font-weight: 600;">{project['progress']}%</div>
                    </div>
                    <div>
                        <div style="color: #888; font-size: 0.75rem; text-transform: uppercase;">Experiments</div>
                        <div style="color: #eee; font-weight: 600;">{project['experiments']}</div>
                    </div>
                    <div>
                        <div style="color: #888; font-size: 0.75rem; text-transform: uppercase;">Success Rate</div>
                        <div style="color: #eee; font-weight: 600;">{project['success_rate']:.0%}</div>
                    </div>
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )
    
    with col2:
        st.markdown("#### Research Tools")
        
        tools = [
            {"name": "BrowserUse Lab", "icon": "🌐", "status": "active"},
            {"name": "Autonomous Research", "icon": "🤖", "status": "active"},
            {"name": "Edge Deployment", "icon": "📱", "status": "inactive"},
        ]
        
        for tool in tools:
            status_icon = "🟢" if tool["status"] == "active" else "🔴"
            st.markdown(
                f"""
            <div class="lab-card">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span>{tool['icon']} {tool['name']}</span>
                    <span>{status_icon}</span>
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )

with tab3:
    st.markdown("### 📊 Lab Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Performance Metrics")
        
        # Simulierte Performance Charts
        performance_data = {
            "Fitness Evolution": [0.65, 0.72, 0.78, 0.82, 0.87, 0.91],
            "Success Rate": [0.70, 0.75, 0.82, 0.85, 0.88, 0.92],
            "Generation Time": [45, 42, 38, 35, 33, 30]
        }
        
        for metric, values in performance_data.items():
            latest_value = values[-1]
            trend = "📈" if values[-1] > values[-2] else "📉"
            
            st.markdown(
                f"""
            <div class="experiment-card">
                <h4>{metric}</h4>
                <div style="display: flex; justify-content: space-between; align-items: center; margin: 1rem 0;">
                    <span style="color: #eee; font-size: 1.2rem; font-weight: 600;">{latest_value:.2f}</span>
                    <span style="font-size: 1.2rem;">{trend}</span>
                </div>
                <div style="color: #888; font-size: 0.85rem;">
                    Based on {len(values)} generations
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )
    
    with col2:
        st.markdown("#### Resource Utilization")
        
        resources = [
            {"name": "CPU Usage", "value": 67, "unit": "%", "color": "#FF6B6B"},
            {"name": "Memory", "value": 4.2, "unit": "GB", "color": "#4ECDC4"},
            {"name": "GPU Usage", "value": 89, "unit": "%", "color": "#FF6B6B"},
            {"name": "Storage", "value": 156, "unit": "GB", "color": "#4ECDC4"}
        ]
        
        for resource in resources:
            st.markdown(
                f"""
            <div class="lab-card">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="color: #888; font-size: 0.85rem;">{resource['name']}</span>
                    <span style="color: {resource['color']}; font-weight: 600;">{resource['value']}{resource['unit']}</span>
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )

with tab4:
    st.markdown("### ⚙️ Lab Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Evolution Parameters")
        
        population_size = st.slider("Population Size", 10, 500, 150)
        mutation_rate = st.slider("Mutation Rate", 0.01, 0.5, 0.1)
        crossover_rate = st.slider("Crossover Rate", 0.5, 1.0, 0.8)
        elite_ratio = st.slider("Elite Ratio", 0.05, 0.3, 0.1)
        
        st.markdown("#### Research Settings")
        
        auto_save = st.toggle("Auto-save Experiments", value=True)
        parallel_execution = st.toggle("Parallel Execution", value=True)
        gpu_acceleration = st.toggle("GPU Acceleration", value=False)
        
    with col2:
        st.markdown("#### Lab Status")
        
        st.markdown(
            """
        <div class="experiment-card">
            <h4 style="color: #10B981;">✅ Lab Operational</h4>
            <p style="color: #888; font-size: 0.85rem; margin: 1rem 0;">
                All systems running normally. Evolutionary algorithms active and research projects progressing.
            </p>
        </div>
        """,
            unsafe_allow_html=True,
        )
        
        st.markdown("#### Quick Actions")
        
        if st.button("💾 Save Configuration", use_container_width=True):
            st.success("✅ Configuration saved!")
        
        if st.button("🔄 Restart Lab", use_container_width=True):
            st.warning("⚠️ Lab restart initiated...")
        
        if st.button("📋 Export Logs", use_container_width=True):
            st.info("📥 Preparing log export...")

# ─── Footer ─────────────────────────────────────────────────────────────────────


# Add Developer Chatbubble
if inject_global_styles:
    inject_global_styles()

if add_chatbubble_to_page:
    add_chatbubble_to_page("agentic_lab_dashboard")

st.markdown("---")
st.markdown(
    """
<div style="text-align: center; color: #888; font-size: 0.8rem; padding: 1rem 0;">
    🧪 Agentic Lab v1.0 • Evolutionary Agent Development Platform • 
    <a href="#" style="color: #4ECDC4;">Documentation</a> • 
    <a href="#" style="color: #4ECDC4;">API Reference</a>
</div>
""",
    unsafe_allow_html=True,
)

# ─── Session State Management ───────────────────────────────────────────────────

if "launch_url" not in st.session_state:
    st.session_state["launch_url"] = None

# Handle URL launches
if st.session_state.get("launch_url"):
    st.info(f"🚀 Would open: {st.session_state['launch_url']}")
    st.session_state["launch_url"] = None
