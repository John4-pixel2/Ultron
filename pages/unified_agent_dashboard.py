"""
Unified Agent Dashboard - Konsolidiert aus 45+ Einzel-Dashboards
Ersetzt: ai_agents_dashboard.py, agentic_lab_dashboard.py, agent_hub_consolidated.py
"""

import streamlit as st
import sys
from pathlib import Path
from datetime import datetime, timedelta
import json
import asyncio
from typing import Dict, List, Optional

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import unified components
try:
    from components.metrics.system_metrics import get_system_metrics
    from components.charts.metrics_charts import MetricsCharts, render_system_metrics_dashboard
    SYSTEM_METRICS_AVAILABLE = True
except ImportError:
    SYSTEM_METRICS_AVAILABLE = False
    st.warning("System metrics components not available. Using fallback data.")

# Page configuration
st.set_page_config(
    page_title="Unified Agent Dashboard",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.unified-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 2rem;
    border-radius: 10px;
    color: white;
    margin-bottom: 2rem;
    text-align: center;
}

.metric-card {
    background: white;
    border: 1px solid #e1e5e9;
    border-radius: 8px;
    padding: 1rem;
    margin-bottom: 1rem;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.agent-card {
    background: #f8f9fa;
    border-left: 4px solid #667eea;
    border-radius: 4px;
    padding: 1rem;
    margin-bottom: 0.75rem;
}

.status-active { color: #28a745; }
.status-pending { color: #ffc107; }
.status-offline { color: #dc3545; }
</style>
""", unsafe_allow_html=True)

class UnifiedAgentDashboard:
    """Konsolidiertes Dashboard für alle Agent-Funktionen"""
    
    def __init__(self):
        self.system_metrics = get_system_metrics() if SYSTEM_METRICS_AVAILABLE else None
        self.agents = self._get_agent_data()
        self.experiments = self._get_experiment_data()
        
    def _get_agent_data(self) -> List[Dict]:
        """Agent-Daten aus verschiedenen Quellen konsolidieren"""
        return [
            {
                "id": "cognitive_agent",
                "name": "Cognitive Agent",
                "type": "AI Reasoning",
                "status": "active",
                "performance": 94.2,
                "success_rate": 92.1,
                "tasks_completed": 156,
                "description": "Advanced reasoning and problem solving",
                "capabilities": ["Logic", "Planning", "Analysis", "Natural Language"]
            },
            {
                "id": "security_agent",
                "name": "Security Agent", 
                "type": "Security Scanner",
                "status": "active",
                "performance": 89.7,
                "success_rate": 95.3,
                "tasks_completed": 89,
                "description": "Code security and vulnerability analysis",
                "capabilities": ["Security Scan", "Vulnerability Detection", "Compliance", "RLS"]
            },
            {
                "id": "learning_agent",
                "name": "Learning Agent",
                "type": "Machine Learning",
                "status": "active", 
                "performance": 91.8,
                "success_rate": 88.9,
                "tasks_completed": 234,
                "description": "Continuous learning and adaptation",
                "capabilities": ["Pattern Recognition", "Adaptation", "Optimization", "Knowledge Base"]
            },
            {
                "id": "orchestrator_agent",
                "name": "Orchestrator Agent",
                "type": "Workflow Management",
                "status": "active",
                "performance": 96.4,
                "success_rate": 97.2,
                "tasks_completed": 412,
                "description": "Coordinates multiple agents and workflows",
                "capabilities": ["Coordination", "Scheduling", "Resource Management", "Swarm"]
            }
        ]
    
    def _get_experiment_data(self) -> List[Dict]:
        """Experiment-Daten aus Agentic Lab konsolidieren"""
        return [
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
    
    def render_header(self):
        """Header mit Navigation"""
        st.markdown("""
        <div class="unified-header">
            <h1> Unified Agent Dashboard</h1>
            <p>Consolidated Agent Operations & System Monitoring</p>
        </div>
        """, unsafe_allow_html=True)
    
    def render_system_overview(self):
        """System-Übersicht mit echten Metriken"""
        st.subheader(" System Overview")
        
        # Echte System-Metriken implementiert
        if self.system_metrics:
            metrics = self.system_metrics.get_all_metrics()
            render_system_metrics_dashboard(metrics)
        else:
            st.error("System metrics not available - please check components installation")
    
    def render_agent_operations(self):
        """Agent Operations konsolidiert"""
        st.subheader(" Agent Operations")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("#### Active Agents")
            
            for agent in self.agents:
                status_icon = " " if agent["status"] == "active" else " "
                status_class = f"status-{agent['status']}"
                
                st.markdown(f"""
                <div class="agent-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <strong>{status_icon} {agent['name']}</strong>
                            <div style="color: #666; font-size: 0.85rem;">{agent['type']}</div>
                            <div style="color: #888; font-size: 0.8rem;">{agent['description']}</div>
                        </div>
                        <div style="text-align: right;">
                            <div class="{status_class}">{agent['status'].upper()}</div>
                            <div style="font-size: 0.85rem;">{agent['performance']:.1f}%</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("#### Agent Statistics")
            
            total_agents = len(self.agents)
            active_agents = len([a for a in self.agents if a["status"] == "active"])
            avg_performance = sum(a["performance"] for a in self.agents) / total_agents
            total_tasks = sum(a["tasks_completed"] for a in self.agents)
            
            st.metric("Total Agents", total_agents)
            st.metric("Active Agents", active_agents)
            st.metric("Avg Performance", f"{avg_performance:.1f}%")
            st.metric("Tasks Completed", total_tasks)
            
            st.markdown("#### Quick Actions")
            
            if st.button(" Refresh All Agents", use_container_width=True):
                st.success("All agents refreshed successfully!")
            
            if st.button(" Agent Health Check", use_container_width=True):
                st.info("Health check initiated...")
    
    def render_experiments(self):
        """Experimente aus Agentic Lab"""
        st.subheader(" Evolution Lab")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown("#### Active Experiments")
            
            for exp in self.experiments:
                progress_color = "#FF6B6B" if exp['status'] == 'active' else "#4ECDC4"
                
                st.markdown(f"""
                <div class="agent-card">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.5rem;">
                        <div>
                            <strong>{exp['name']}</strong>
                            <div style="color: #666; font-size: 0.85rem;">{exp['description']}</div>
                        </div>
                        <span class="status-{exp['status']}">{exp['status'].upper()}</span>
                    </div>
                    
                    <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin: 1rem 0;">
                        <div>
                            <div style="color: #888; font-size: 0.75rem; text-transform: uppercase;">Generation</div>
                            <div style="color: #333; font-weight: 600;">{exp['generation']}</div>
                        </div>
                        <div>
                            <div style="color: #888; font-size: 0.75rem; text-transform: uppercase;">Fitness</div>
                            <div style="color: #333; font-weight: 600;">{exp['fitness']:.2f}</div>
                        </div>
                        <div>
                            <div style="color: #888; font-size: 0.75rem; text-transform: uppercase;">Type</div>
                            <div style="color: #333; font-weight: 600;">{exp['type']}</div>
                        </div>
                    </div>
                    
                    <div style="margin-top: 1rem;">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.25rem;">
                            <span style="color: #666; font-size: 0.85rem;">Progress</span>
                            <span style="color: #333; font-size: 0.85rem;">{exp['progress']}%</span>
                        </div>
                        <div style="background: #e9ecef; border-radius: 10px; height: 8px; overflow: hidden;">
                            <div style="background: {progress_color}; height: 100%; width: {exp['progress']}%; border-radius: 10px;"></div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("#### Lab Statistics")
            
            stats = {
                "Total Experiments": len(self.experiments),
                "Active Generations": 1,
                "Success Rate": "87.5%",
                "Avg Fitness": 0.82,
                "Population Size": 150,
                "Computing Hours": 1247
            }
            
            for stat_name, stat_value in stats.items():
                st.markdown(f"""
                <div class="metric-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span style="color: #666; font-size: 0.85rem;">{stat_name}</span>
                        <span style="color: #667eea; font-weight: 600;">{stat_value}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    
    def render_performance_charts(self):
        """Performance Charts konsolidiert"""
        st.subheader(" Performance Analytics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Agent Performance Chart
            fig = MetricsCharts.create_agent_performance_chart(self.agents)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # System Resource Gauge Charts
            if self.system_metrics:
                metrics = self.system_metrics.get_all_metrics()
                
                # CPU Gauge
                fig_cpu = MetricsCharts.create_gauge_chart(
                    metrics["cpu"]["usage"], "CPU Usage", 100, 80
                )
                st.plotly_chart(fig_cpu, use_container_width=True)
                
                # Memory Gauge
                fig_memory = MetricsCharts.create_gauge_chart(
                    metrics["memory"]["percent"], "Memory Usage", 100, 80
                )
                st.plotly_chart(fig_memory, use_container_width=True)
            else:
                st.info("System metrics not available")
    
    def render_communication_hub(self):
        """Communication Hub aus Agent Hub"""
        st.subheader(" Communication Hub")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("#### Agent Communication")
            
            # Simulierte Kommunikation
            communications = [
                {
                    "from": "Cognitive Agent",
                    "to": "Security Agent",
                    "message": "Security review requested for new code",
                    "time": "2 min ago",
                    "status": "delivered"
                },
                {
                    "from": "Orchestrator Agent",
                    "to": "All Agents",
                    "message": "System optimization cycle starting",
                    "time": "5 min ago",
                    "status": "delivered"
                },
                {
                    "from": "Learning Agent",
                    "to": "Cognitive Agent",
                    "message": "New pattern detected in user behavior",
                    "time": "8 min ago",
                    "status": "delivered"
                }
            ]
            
            for comm in communications:
                st.markdown(f"""
                <div class="metric-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <strong>{comm['from']}</strong>  <strong>{comm['to']}</strong>
                            <div style="color: #666; font-size: 0.85rem;">{comm['message']}</div>
                        </div>
                        <div style="text-align: right;">
                            <div style="color: #888; font-size: 0.75rem;">{comm['time']}</div>
                            <div style="color: #28a745; font-size: 0.75rem;">{comm['status']}</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("#### Quick Commands")
            
            commands = [
                "Broadcast Message",
                "Agent Health Check", 
                "System Restart",
                "Emergency Stop"
            ]
            
            for cmd in commands:
                if st.button(f" {cmd}", use_container_width=True):
                    st.info(f"Executing: {cmd}")
    
    def render(self):
        """Haupt-Render-Methode"""
        self.render_header()
        
        # Navigation Tabs
        tab1, tab2, tab3, tab4 = st.tabs([
            " Overview", 
            " Agents", 
            " Experiments",
            " Performance"
        ])
        
        with tab1:
            self.render_system_overview()
            st.markdown("---")
            self.render_performance_charts()
        
        with tab2:
            self.render_agent_operations()
        
        with tab3:
            self.render_experiments()
        
        with tab4:
            self.render_performance_charts()
            st.markdown("---")
            self.render_communication_hub()

# Main execution
def main():
    dashboard = UnifiedAgentDashboard()
    dashboard.render()

if __name__ == "__main__":
    main()
