"""
Reusable Metrics Charts Component
Visualisierung für System- und Agent-Metriken
"""

import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List, Optional
import streamlit as st

class MetricsCharts:
    """Standardisierte Charts für Dashboard-Metriken"""
    
    @staticmethod
    def create_gauge_chart(value: float, title: str, max_value: float = 100, 
                          color_threshold: float = 80) -> go.Figure:
        """Erstellt Gauge Chart für einzelne Metrik"""
        
        # Farbe basierend auf Threshold
        if value >= color_threshold:
            color = "red"
        elif value >= color_threshold * 0.7:
            color = "orange"
        else:
            color = "green"
        
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = value,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': title},
            delta = {'reference': max_value * 0.7},
            gauge = {
                'axis': {'range': [None, max_value]},
                'bar': {'color': color},
                'steps': [
                    {'range': [0, max_value * 0.5], 'color': "lightgray"},
                    {'range': [max_value * 0.5, max_value * 0.8], 'color': "yellow"},
                    {'range': [max_value * 0.8, max_value], 'color': "lightcoral"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': color_threshold
                }
            }
        ))
        
        fig.update_layout(height=300, margin=dict(l=20, r=20, t=40, b=20))
        return fig
    
    @staticmethod
    def create_bar_chart(data: List[Dict], x_col: str, y_col: str, 
                        title: str, color_col: Optional[str] = None) -> go.Figure:
        """Erstellt Bar Chart für Vergleiche"""
        
        if color_col and color_col in data[0]:
            fig = px.bar(
                data, 
                x=x_col, 
                y=y_col, 
                color=color_col,
                title=title,
                color_continuous_scale=px.colors.sequential.Viridis
            )
        else:
            fig = px.bar(data, x=x_col, y=y_col, title=title)
        
        fig.update_layout(height=400, showlegend=bool(color_col))
        return fig
    
    @staticmethod
    def create_line_chart(data: List[Dict], x_col: str, y_col: str, 
                        title: str, color_by: Optional[str] = None) -> go.Figure:
        """Erstellt Line Chart für Zeitreihen"""
        
        if color_by and color_by in data[0]:
            fig = px.line(
                data, 
                x=x_col, 
                y=y_col, 
                color=color_by,
                title=title,
                markers=True
            )
        else:
            fig = px.line(data, x=x_col, y=y_col, title=title, markers=True)
        
        fig.update_layout(height=400)
        return fig
    
    @staticmethod
    def create_system_overview(metrics: Dict) -> go.Figure:
        """Erstellt System-Übersicht Chart"""
        
        categories = ['CPU', 'Memory', 'GPU', 'Disk', 'Network']
        values = [
            metrics['cpu']['usage'],
            metrics['memory']['percent'],
            metrics['gpu']['usage'],
            metrics['disk']['percent'],
            0  # Network hat keinen direkten Prozentwert
        ]
        
        colors = ['red' if v > 80 else 'orange' if v > 60 else 'green' for v in values[:-1]]
        colors.append('blue')  # Network
        
        fig = go.Figure(data=[
            go.Bar(
                x=categories,
                y=values,
                marker_color=colors,
                text=[f'{v:.1f}%' if v > 0 else 'N/A' for v in values],
                textposition='auto'
            )
        ])
        
        fig.update_layout(
            title="System Resource Overview",
            yaxis_title="Usage (%)",
            height=400,
            showlegend=False
        )
        
        return fig
    
    @staticmethod
    def create_agent_performance_chart(agent_data: List[Dict]) -> go.Figure:
        """Erstellt Agent Performance Chart"""
        
        if not agent_data:
            # Leeres Chart erstellen
            fig = go.Figure()
            fig.update_layout(
                title="No Agent Data Available",
                xaxis_title="Agents",
                yaxis_title="Performance",
                height=400
            )
            return fig
        
        agents = [agent['name'] for agent in agent_data]
        performances = [agent.get('performance', 0) for agent in agent_data]
        success_rates = [agent.get('success_rate', 0) for agent in agent_data]
        
        fig = go.Figure()
        
        # Performance Bars
        fig.add_trace(go.Bar(
            name='Performance',
            x=agents,
            y=performances,
            marker_color='lightblue'
        ))
        
        # Success Rate Line
        fig.add_trace(go.Scatter(
            name='Success Rate',
            x=agents,
            y=success_rates,
            mode='lines+markers',
            line=dict(color='red', width=3),
            marker=dict(size=8)
        ))
        
        fig.update_layout(
            title="Agent Performance Overview",
            xaxis_title="Agents",
            yaxis_title="Score (%)",
            height=400,
            barmode='group'
        )
        
        return fig
    
    @staticmethod
    def create_resource_timeline(historical_data: List[Dict]) -> go.Figure:
        """Erstellt Resource Timeline Chart"""
        
        if not historical_data:
            fig = go.Figure()
            fig.update_layout(title="No Historical Data Available")
            return fig
        
        timestamps = [data['timestamp'] for data in historical_data]
        cpu_usage = [data['cpu']['usage'] for data in historical_data]
        memory_usage = [data['memory']['percent'] for data in historical_data]
        gpu_usage = [data['gpu']['usage'] for data in historical_data]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=timestamps,
            y=cpu_usage,
            mode='lines+markers',
            name='CPU Usage',
            line=dict(color='red')
        ))
        
        fig.add_trace(go.Scatter(
            x=timestamps,
            y=memory_usage,
            mode='lines+markers',
            name='Memory Usage',
            line=dict(color='blue')
        ))
        
        fig.add_trace(go.Scatter(
            x=timestamps,
            y=gpu_usage,
            mode='lines+markers',
            name='GPU Usage',
            line=dict(color='green')
        ))
        
        fig.update_layout(
            title="Resource Usage Timeline",
            xaxis_title="Time",
            yaxis_title="Usage (%)",
            height=400,
            hovermode='x unified'
        )
        
        return fig

# Streamlit Helper Functions
def render_metric_cards(metrics: List[Dict], columns: int = 4):
    """Rendert Metrik-Karten im Grid Layout"""
    
    cols = st.columns(columns)
    
    for i, metric in enumerate(metrics):
        with cols[i % columns]:
            st.markdown(f"""
            <div style="
                background: {'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' if metric['color'] == '#FF6B6B' else 'linear-gradient(135deg, #4ECDC4 0%, #44A08D 100%)'};
                padding: 1rem;
                border-radius: 8px;
                color: white;
                text-align: center;
                margin-bottom: 1rem;
            ">
                <div style="font-size: 0.8rem; opacity: 0.8;">{metric['name']}</div>
                <div style="font-size: 1.5rem; font-weight: bold;">{metric['value']}{metric['unit']}</div>
                <div style="font-size: 0.7rem; opacity: 0.7;">{metric.get('details', '')}</div>
            </div>
            """, unsafe_allow_html=True)

def render_system_metrics_dashboard(metrics: Dict):
    """Rendert komplettes System-Metriken Dashboard"""
    
    # Metrik-Karten
    streamlit_metrics = [
        {
            "name": "CPU Usage",
            "value": round(metrics["cpu"]["usage"], 1),
            "unit": "%",
            "color": "#FF6B6B" if metrics["cpu"]["usage"] > 80 else "#4ECDC4",
            "details": f"{metrics['cpu']['cores']} cores"
        },
        {
            "name": "Memory",
            "value": round(metrics["memory"]["used"], 1),
            "unit": "GB",
            "color": "#FF6B6B" if metrics["memory"]["percent"] > 80 else "#4ECDC4",
            "details": f"{metrics['memory']['percent']:.1f}% used"
        },
        {
            "name": "GPU Usage",
            "value": round(metrics["gpu"]["usage"], 1),
            "unit": "%",
            "color": "#FF6B6B" if metrics["gpu"]["usage"] > 80 else "#4ECDC4",
            "details": metrics["gpu"]["name"]
        },
        {
            "name": "Storage",
            "value": round(metrics["disk"]["used"], 0),
            "unit": "GB",
            "color": "#FF6B6B" if metrics["disk"]["percent"] > 80 else "#4ECDC4",
            "details": f"{metrics['disk']['percent']:.1f}% used"
        }
    ]
    
    render_metric_cards(streamlit_metrics)
    
    # System Overview Chart
    fig = MetricsCharts.create_system_overview(metrics)
    st.plotly_chart(fig, use_container_width=True)
