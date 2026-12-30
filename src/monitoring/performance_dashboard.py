#!/usr/bin/env python3
"""
Performance Dashboard Integration

Integriert Performance-Metriken in bestehende Dashboards.
"""

import json
import time
from pathlib import Path
from typing import Any, Dict, List


class PerformanceDashboard:
    """Performance Dashboard für Echtzeit-Metriken."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.metrics_file = project_root / ".mission_data" / "live_metrics.json"
        self.metrics_file.parent.mkdir(exist_ok=True)

    def update_metrics(self, component: str, metrics: Dict[str, Any]):
        """Aktualisiere Metriken für Komponente."""
        current_data = self._load_metrics()

        if component not in current_data:
            current_data[component] = {"history": [], "current": {}}

        # Füge neue Metriken hinzu
        metrics["timestamp"] = time.time()
        current_data[component]["history"].append(metrics)
        current_data[component]["current"] = metrics

        # Behalte nur letzte 100 Einträge
        if len(current_data[component]["history"]) > 100:
            current_data[component]["history"] = current_data[component]["history"][
                -100:
            ]

        self._save_metrics(current_data)

    def get_system_overview(self) -> Dict[str, Any]:
        """Erstelle System-Übersicht."""
        data = self._load_metrics()

        overview = {
            "total_components": len(data),
            "healthy_components": 0,
            "warning_components": 0,
            "critical_components": 0,
            "components": {},
        }

        for component, component_data in data.items():
            current = component_data.get("current", {})

            status = "healthy"
            if current.get("avg_response_time_ms", 0) > 2000:
                status = "critical"
            elif current.get("avg_response_time_ms", 0) > 1000:
                status = "warning"

            overview["components"][component] = {
                "status": status,
                "response_time_ms": current.get("avg_response_time_ms", 0),
                "memory_mb": current.get("avg_memory_mb", 0),
                "error_rate": current.get("error_rate", 0),
            }

            if status == "healthy":
                overview["healthy_components"] += 1
            elif status == "warning":
                overview["warning_components"] += 1
            else:
                overview["critical_components"] += 1

        return overview

    def _load_metrics(self) -> Dict[str, Any]:
        """Lade Metriken aus Datei."""
        try:
            if self.metrics_file.exists():
                with open(self.metrics_file, "r") as f:
                    return json.load(f)
        except:
            pass
        return {}

    def _save_metrics(self, data: Dict[str, Any]):
        """Speichere Metriken in Datei."""
        with open(self.metrics_file, "w") as f:
            json.dump(data, f, indent=2)


# Streamlit Dashboard Integration
def create_performance_dashboard():
    """Erstelle Streamlit Performance Dashboard."""
    import streamlit as st

    st.title("🔧 System Performance Dashboard")

    dashboard = PerformanceDashboard(Path(__file__).parent.parent.parent)
    overview = dashboard.get_system_overview()

    # System-Status
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Components", overview["total_components"])
    with col2:
        st.metric(
            "Healthy", overview["healthy_components"], delta=None, delta_color="normal"
        )
    with col3:
        st.metric(
            "Warning", overview["warning_components"], delta=None, delta_color="inverse"
        )
    with col4:
        st.metric(
            "Critical", overview["critical_components"], delta=None, delta_color="off"
        )

    # Component Details
    st.subheader("Component Performance")
    for component, data in overview["components"].items():
        status_emoji = (
            "🟢"
            if data["status"] == "healthy"
            else "🟡" if data["status"] == "warning" else "🔴"
        )

        with st.expander(f"{status_emoji} {component}"):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Response Time", f"{data['response_time_ms']:.1f}ms")
            with col2:
                st.metric("Memory", f"{data['memory_mb']:.1f}MB")
            with col3:
                st.metric("Error Rate", f"{data['error_rate']:.2%}")


if __name__ == "__main__":
    create_performance_dashboard()
