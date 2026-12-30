"""
Beispiel für benutzerdefinierte Metriken
"""

from success_tracker.core import SuccessTracker
from success_tracker.requirements import MetricDefinition, MetricType


def collect_api_response_time():
    """Sammelt API Response Time."""
    import random

    return random.uniform(50, 200)


def collect_memory_usage():
    """Sammelt Speicherverbrauch."""
    import psutil

    return psutil.virtual_memory().percent


tracker = SuccessTracker(".")
api_metric = MetricDefinition(
    name="api_response_time",
    metric_type=MetricType.PERFORMANCE,
    description="API Response Time",
    unit="ms",
    target_value=100.0,
    warning_threshold=150.0,
    critical_threshold=200.0,
    higher_is_better=False,
)
memory_metric = MetricDefinition(
    name="memory_usage",
    metric_type=MetricType.PERFORMANCE,
    description="Memory Usage",
    unit="percent",
    target_value=70.0,
    warning_threshold=80.0,
    critical_threshold=90.0,
    higher_is_better=False,
)
tracker.register_metric(api_metric)
tracker.register_metric(memory_metric)
tracker.register_collector("api_response_time", collect_api_response_time)
tracker.register_collector("memory_usage", collect_memory_usage)
snapshots = tracker.collect_all_metrics()
for snapshot in snapshots:
    if snapshot.metric_name in ["api_response_time", "memory_usage"]:
        print(f"📊 {snapshot.metric_name}: {snapshot.value}")
