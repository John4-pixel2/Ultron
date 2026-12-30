#!/usr/bin/env python3
"""
Performance Monitoring Wrapper

Bietet Monitoring-Funktionen für alle Agenten und Komponenten.
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import psutil


class PerformanceMonitor:
    """Performance Monitor für System-Komponenten."""

    def __init__(self, component_name: str):
        self.component_name = component_name
        self.start_time = time.time()
        self.metrics = {
            "response_times": [],
            "memory_usage": [],
            "cpu_usage": [],
            "error_count": 0,
        }

    def start_operation(self, operation_name: str):
        """Starte Performance-Messung für Operation."""
        return {
            "operation": operation_name,
            "start_time": time.time(),
            "start_memory": psutil.Process().memory_info().rss / 1024 / 1024,
        }

    def end_operation(self, operation_context: Dict[str, Any]) -> Dict[str, Any]:
        """Beende Performance-Messung und berechne Metriken."""
        end_time = time.time()
        end_memory = psutil.Process().memory_info().rss / 1024 / 1024

        duration = (end_time - operation_context["start_time"]) * 1000  # ms
        memory_delta = end_memory - operation_context["start_memory"]

        result = {
            "component": self.component_name,
            "operation": operation_context["operation"],
            "duration_ms": duration,
            "memory_delta_mb": memory_delta,
            "timestamp": datetime.now().isoformat(),
        }

        # Speichere Metriken
        self.metrics["response_times"].append(duration)
        self.metrics["memory_usage"].append(end_memory)

        return result

    def get_performance_summary(self) -> Dict[str, Any]:
        """Erstelle Performance-Zusammenfassung."""
        if not self.metrics["response_times"]:
            return {"status": "no_data"}

        return {
            "component": self.component_name,
            "avg_response_time_ms": sum(self.metrics["response_times"])
            / len(self.metrics["response_times"]),
            "max_response_time_ms": max(self.metrics["response_times"]),
            "min_response_time_ms": min(self.metrics["response_times"]),
            "avg_memory_mb": sum(self.metrics["memory_usage"])
            / len(self.metrics["memory_usage"]),
            "total_operations": len(self.metrics["response_times"]),
            "error_rate": (
                self.metrics["error_count"] / len(self.metrics["response_times"])
                if self.metrics["response_times"]
                else 0
            ),
            "uptime_seconds": time.time() - self.start_time,
        }


# Beispiel für die Nutzung
if __name__ == "__main__":
    monitor = PerformanceMonitor("example_component")

    # Simuliere Operation
    operation = monitor.start_operation("test_operation")
    time.sleep(0.1)  # Simuliere Arbeit
    result = monitor.end_operation(operation)

    print("Operation Result:", result)
    print("Performance Summary:", monitor.get_performance_summary())
