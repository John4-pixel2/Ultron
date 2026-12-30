#!/usr/bin/env python3
"""
"""
import asyncio
import json
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

class MetricType(Enum):
    """Types of metrics tracked"""
    PERFORMANCE = "performance"
    ACCURACY = "accuracy"
    TRUST = "trust"
    ACTIVITY = "activity"
    ERROR_RATE = "error_rate"
    RESPONSE_TIME = "response_time"
    LEARNING_PROGRESS = "learning_progress"

class AlertLevel(Enum):
    """Alert severity levels"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

@dataclass
class MetricPoint:
    """A single metric data point"""
    timestamp: datetime
    value: float
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class Alert:
    """An alert for metric anomalies"""
    id: str
    level: AlertLevel
    metric_type: MetricType
    message: str
    current_value: float
    threshold: float
    timestamp: datetime = field(default_factory=datetime.now)
    resolved: bool = False

@dataclass
class TrendAnalysis:
    """Analysis of metric trends"""
    metric_type: MetricType
    trend: str  # "increasing", "decreasing", "stable", "volatile"
    confidence: float  # 0-100
    prediction: float  # predicted next value
    time_window_hours: int
    analysis_timestamp: datetime = field(default_factory=datetime.now)

class DynamicMetricsDashboard:
    """
    
    Features:
    - Real-time metrics collection and display
    - Trust score and accuracy tracking
    - Predictive analytics for trends
    - Alert system for anomalies
    - Futuristic UI with emojis and animations
    - Multi-language support (English/German)
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.metrics_db_path = self.workspace_path / ".knowledge" / "metrics.json"
        self.alerts_db_path = self.workspace_path / ".knowledge" / "alerts.json"
        
        # Initialize databases
        self.metrics: Dict[MetricType, List[MetricPoint]] = {}
        self.alerts: List[Alert] = []
        
        # Thresholds for alerts
        self.thresholds = {
            MetricType.PERFORMANCE: {"min": 70, "max": 100},
            MetricType.ACCURACY: {"min": 80, "max": 100},
            MetricType.TRUST: {"min": 70, "max": 100},
            MetricType.ERROR_RATE: {"min": 0, "max": 10},
            MetricType.RESPONSE_TIME: {"min": 0, "max": 5000},  # milliseconds
            MetricType.LEARNING_PROGRESS: {"min": 60, "max": 100},
        }
        
        # Load existing data
        self._load_metrics()
        self._load_alerts()
        
        # Initialize metrics collections
        for metric_type in MetricType:
            if metric_type not in self.metrics:
                self.metrics[metric_type] = []

    def _load_metrics(self):
        """Load existing metrics from database"""
        if self.metrics_db_path.exists():
            try:
                with open(self.metrics_db_path, 'r') as f:
                    data = json.load(f)
                    for metric_type_str, points in data.items():
                        metric_type = MetricType(metric_type_str)
                        self.metrics[metric_type] = [
                            MetricPoint(
                                timestamp=datetime.fromisoformat(p['timestamp']),
                                value=p['value'],
                                metadata=p.get('metadata', {})
                            ) for p in points
                        ]
            except Exception as e:
                print(f"Warning: Could not load metrics: {e}")

    def _load_alerts(self):
        """Load existing alerts from database"""
        if self.alerts_db_path.exists():
            try:
                with open(self.alerts_db_path, 'r') as f:
                    data = json.load(f)
                    self.alerts = [
                        Alert(
                            id=a['id'],
                            level=AlertLevel(a['level']),
                            metric_type=MetricType(a['metric_type']),
                            message=a['message'],
                            current_value=a['current_value'],
                            threshold=a['threshold'],
                            timestamp=datetime.fromisoformat(a['timestamp']),
                            resolved=a.get('resolved', False)
                        ) for a in data
                    ]
            except Exception as e:
                print(f"Warning: Could not load alerts: {e}")

    def _save_metrics(self):
        """Save metrics to database"""
        self.metrics_db_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.metrics_db_path, 'w') as f:
            data = {
                metric_type.value: [
                    {
                        'timestamp': point.timestamp.isoformat(),
                        'value': point.value,
                        'metadata': point.metadata
                    } for point in points
                ] for metric_type, points in self.metrics.items()
            }
            json.dump(data, f, indent=2)

    def _save_alerts(self):
        """Save alerts to database"""
        self.alerts_db_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.alerts_db_path, 'w') as f:
            data = [
                {
                    'id': alert.id,
                    'level': alert.level.value,
                    'metric_type': alert.metric_type.value,
                    'message': alert.message,
                    'current_value': alert.current_value,
                    'threshold': alert.threshold,
                    'timestamp': alert.timestamp.isoformat(),
                    'resolved': alert.resolved
                } for alert in self.alerts
            ]
            json.dump(data, f, indent=2)

    def add_metric(self, metric_type: MetricType, value: float, metadata: Optional[Dict[str, Any]] = None):
        """Add a new metric data point"""
        point = MetricPoint(
            timestamp=datetime.now(),
            value=value,
            metadata=metadata or {}
        )
        
        self.metrics[metric_type].append(point)
        
        # Keep only last 1000 points per metric
        if len(self.metrics[metric_type]) > 1000:
            self.metrics[metric_type] = self.metrics[metric_type][-1000:]
        
        # Check for alerts
        self._check_alerts(metric_type, value)
        
        # Save metrics
        self._save_metrics()

    def _check_alerts(self, metric_type: MetricType, value: float):
        """Check if metric value triggers an alert"""
        if metric_type not in self.thresholds:
            return
        
        threshold = self.thresholds[metric_type]
        
        # Check if value is outside acceptable range
        if value < threshold['min']:
            level = AlertLevel.CRITICAL if value < threshold['min'] * 0.5 else AlertLevel.ERROR
            alert = Alert(
                id=f"alert_{int(time.time())}_{metric_type.value}",
                level=level,
                metric_type=metric_type,
                message=f"{metric_type.value.replace('_', ' ').title()} too low: {value:.1f} (min: {threshold['min']})",
                current_value=value,
                threshold=threshold['min']
            )
            self.alerts.append(alert)
            self._save_alerts()
            
        elif value > threshold['max']:
            level = AlertLevel.WARNING if metric_type == MetricType.ERROR_RATE else AlertLevel.INFO
            alert = Alert(
                id=f"alert_{int(time.time())}_{metric_type.value}",
                level=level,
                metric_type=metric_type,
                message=f"{metric_type.value.replace('_', ' ').title()} unusual: {value:.1f} (max: {threshold['max']})",
                current_value=value,
                threshold=threshold['max']
            )
            self.alerts.append(alert)
            self._save_alerts()

    def get_current_metrics(self) -> Dict[str, Any]:
        """Get current metrics summary"""
        current = {}
        
        for metric_type, points in self.metrics.items():
            if points:
                latest = points[-1]
                current[metric_type.value] = {
                    'current': latest.value,
                    'timestamp': latest.timestamp.isoformat(),
                    'trend': self._get_simple_trend(metric_type),
                    'status': self._get_metric_status(metric_type, latest.value)
                }
            else:
                current[metric_type.value] = {
                    'current': None,
                    'timestamp': None,
                    'trend': 'no_data',
                    'status': 'unknown'
                }
        
        return current

    def _get_simple_trend(self, metric_type: MetricType) -> str:
        """Get simple trend for a metric"""
        points = self.metrics[metric_type]
        if len(points) < 2:
            return 'no_data'
        
        # Compare last 10 points to previous 10 points
        recent = points[-10:] if len(points) >= 10 else points[-len(points)//2:]
        previous = points[-20:-10] if len(points) >= 20 else points[:-len(recent)]
        
        if not previous:
            return 'insufficient_data'
        
        recent_avg = sum(p.value for p in recent) / len(recent)
        previous_avg = sum(p.value for p in previous) / len(previous)
        
        diff_percent = ((recent_avg - previous_avg) / previous_avg) * 100
        
        if diff_percent > 5:
            return 'increasing'
        elif diff_percent < -5:
            return 'decreasing'
        else:
            return 'stable'

    def _get_metric_status(self, metric_type: MetricType, value: float) -> str:
        """Get status of a metric based on thresholds"""
        if metric_type not in self.thresholds:
            return 'unknown'
        
        threshold = self.thresholds[metric_type]
        
        if value >= threshold['max']:
            return 'excellent'
        elif value >= threshold['min']:
            return 'good'
        elif value >= threshold['min'] * 0.8:
            return 'warning'
        else:
            return 'critical'

    def analyze_trends(self, metric_type: MetricType, hours: int = 24) -> TrendAnalysis:
        """
        Analyze trends for a specific metric
        """
        points = self.metrics[metric_type]
        if not points:
            return TrendAnalysis(
                metric_type=metric_type,
                trend='no_data',
                confidence=0.0,
                prediction=0.0,
                time_window_hours=hours
            )
        
        # Filter points within time window
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_points = [p for p in points if p.timestamp >= cutoff_time]
        
        if len(recent_points) < 3:
            return TrendAnalysis(
                metric_type=metric_type,
                trend='insufficient_data',
                confidence=0.0,
                prediction=recent_points[-1].value if recent_points else 0.0,
                time_window_hours=hours
            )
        
        # Simple linear regression for trend prediction
        values = [p.value for p in recent_points]
        timestamps = [(p.timestamp - recent_points[0].timestamp).total_seconds() / 3600 for p in recent_points]
        
        # Calculate slope (trend)
        n = len(values)
        sum_x = sum(timestamps)
        sum_y = sum(values)
        sum_xy = sum(x * y for x, y in zip(timestamps, values))
        sum_x2 = sum(x * x for x in timestamps)
        
        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x) if (n * sum_x2 - sum_x * sum_x) != 0 else 0
        
        # Determine trend
        if abs(slope) < 0.1:
            trend = 'stable'
        elif slope > 0:
            trend = 'increasing'
        else:
            trend = 'decreasing'
        
        # Calculate confidence based on R²
        y_mean = sum_y / n
        ss_tot = sum((y - y_mean) ** 2 for y in values)
        ss_res = sum((y - (slope * x + (sum_y - slope * sum_x) / n)) ** 2 for x, y in zip(timestamps, values))
        r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0
        
        confidence = max(0, min(100, r_squared * 100))
        
        # Predict next value
        next_timestamp = timestamps[-1] + 1  # 1 hour in the future
        prediction = slope * next_timestamp + (sum_y - slope * sum_x) / n
        
        return TrendAnalysis(
            metric_type=metric_type,
            trend=trend,
            confidence=confidence,
            prediction=prediction,
            time_window_hours=hours
        )

    def get_active_alerts(self, unresolved_only: bool = True) -> List[Alert]:
        """Get active alerts"""
        alerts = self.alerts
        if unresolved_only:
            alerts = [a for a in alerts if not a.resolved]
        
        # Sort by timestamp (newest first)
        alerts.sort(key=lambda a: a.timestamp, reverse=True)
        return alerts

    def resolve_alert(self, alert_id: str):
        """Resolve an alert"""
        for alert in self.alerts:
            if alert.id == alert_id:
                alert.resolved = True
                self._save_alerts()
                break

    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get complete dashboard data"""
        return {
            'timestamp': datetime.now().isoformat(),
            'metrics': self.get_current_metrics(),
            'alerts': [
                {
                    'id': alert.id,
                    'level': alert.level.value,
                    'metric': alert.metric_type.value,
                    'message': alert.message,
                    'timestamp': alert.timestamp.isoformat(),
                    'resolved': alert.resolved
                } for alert in self.get_active_alerts()[:10]  # Last 10 alerts
            ],
            'trends': {
                metric_type.value: {
                    'metric_type': trend.metric_type.value,
                    'trend': trend.trend,
                    'confidence': trend.confidence,
                    'prediction': trend.prediction,
                    'time_window_hours': trend.time_window_hours,
                    'analysis_timestamp': trend.analysis_timestamp.isoformat()
                }
                for metric_type, trend in [(mt, self.analyze_trends(mt)) for mt in MetricType]
                if self.metrics[metric_type]
            },
            'summary': self._get_dashboard_summary()
        }

    def _get_dashboard_summary(self) -> Dict[str, Any]:
        """Get dashboard summary statistics"""
        total_alerts = len(self.get_active_alerts())
        critical_alerts = len([a for a in self.get_active_alerts() if a.level == AlertLevel.CRITICAL])
        
        # Calculate overall health score
        health_metrics = [MetricType.PERFORMANCE, MetricType.ACCURACY, MetricType.TRUST]
        health_scores = []
        
        for metric_type in health_metrics:
            if self.metrics[metric_type]:
                latest = self.metrics[metric_type][-1]
                health_scores.append(latest.value)
        
        overall_health = sum(health_scores) / len(health_scores) if health_scores else 0
        
        return {
            'total_alerts': total_alerts,
            'critical_alerts': critical_alerts,
            'overall_health': overall_health,
            'health_status': 'excellent' if overall_health >= 90 else 'good' if overall_health >= 70 else 'warning' if overall_health >= 50 else 'critical',
            'metrics_tracked': len([m for m in self.metrics.values() if m]),
            'last_updated': datetime.now().isoformat()
        }

    def simulate_swarm_metrics(self):
        """Simulate realistic swarm metrics for testing"""
        import random
        
        # Generate realistic metrics with some randomness
        base_metrics = {
            MetricType.PERFORMANCE: 85 + random.uniform(-10, 10),
            MetricType.ACCURACY: 88 + random.uniform(-8, 8),
            MetricType.TRUST: 82 + random.uniform(-12, 12),
            MetricType.ERROR_RATE: random.uniform(0, 8),
            MetricType.RESPONSE_TIME: random.uniform(200, 2000),
            MetricType.LEARNING_PROGRESS: 75 + random.uniform(-15, 15),
        }
        
        for metric_type, value in base_metrics.items():
            # Add some trend to the data
            if self.metrics[metric_type]:
                last_value = self.metrics[metric_type][-1].value
                # Smooth transition with some randomness
                value = (last_value * 0.7) + (value * 0.3)
            
            self.add_metric(metric_type, value, {
                'source': 'swarm_simulator',
                'agent': random.choice(['observer', 'analyst', 'proposer', 'executor', 'validator', 'librarian'])
            })

    def format_dashboard_display(self) -> str:
        """Format dashboard for terminal display with emojis"""
        data = self.get_dashboard_data()
        
        display = []
        display.append(" Dynamic Metrics Dashboard")
        display.append("=" * 60)
        display.append(f"Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        display.append("")
        
        # Summary
        summary = data['summary']
        health_emoji = " " if summary['health_status'] == 'excellent' else " " if summary['health_status'] == 'good' else " " if summary['health_status'] == 'warning' else " "
        
        display.append(f" {health_emoji} Overall Health: {summary['health_status'].title()} ({summary['overall_health']:.1f}%)")
        display.append(f"   Active Alerts: {summary['total_alerts']} ({summary['critical_alerts']} critical)")
        display.append(f"   Metrics Tracked: {summary['metrics_tracked']}")
        display.append("")
        
        # Current Metrics
        display.append(" Current Metrics:")
        display.append("-" * 40)
        
        metric_emojis = {
            'performance': ' ',
            'accuracy': ' ',
            'trust': ' ',
            'error_rate': ' ',
            'response_time': ' ',
            'learning_progress': ' '
        }
        
        for metric_name, metric_data in data['metrics'].items():
            if metric_data['current'] is not None:
                emoji = metric_emojis.get(metric_name, ' ')
                status = metric_data['status']
                status_emoji = " " if status == 'excellent' else " " if status == 'good' else " " if status == 'warning' else " "
                trend_emoji = " " if metric_data['trend'] == 'increasing' else " " if metric_data['trend'] == 'decreasing' else " " if metric_data['trend'] == 'stable' else " "
                
                display.append(f"  {emoji} {metric_name.replace('_', ' ').title()}: {metric_data['current']:.1f}% {status_emoji} {trend_emoji}")
        
        display.append("")
        
        # Recent Alerts
        if data['alerts']:
            display.append(" Recent Alerts:")
            display.append("-" * 40)
            
            alert_emojis = {
                'critical': ' ',
                'error': ' ',
                'warning': ' ',
                'info': ' '
            }
            
            for alert in data['alerts'][:5]:  # Show last 5 alerts
                emoji = alert_emojis.get(alert['level'], ' ')
                display.append(f"  {emoji} {alert['level'].upper()}: {alert['message']}")
        
        display.append("")
        display.append("=" * 60)
        
        return "\n".join(display)


# Convenience functions
async def test_metrics_dashboard():
    """Test the metrics dashboard"""
    dashboard = DynamicMetricsDashboard()
    
    print(" Testing Dynamic Metrics Dashboard")
    print("=" * 50)
    
    # Simulate some metrics
    print("\n1. Simulating Swarm Metrics:")
    for i in range(10):
        dashboard.simulate_swarm_metrics()
        await asyncio.sleep(0.1)  # Small delay to show time progression
    
    # Get current metrics
    print("\n2. Current Metrics:")
    current = dashboard.get_current_metrics()
    for metric_name, data in current.items():
        if data['current'] is not None:
            print(f"  {metric_name}: {data['current']:.1f}% ({data['status']})")
    
    # Test trend analysis
    print("\n3. Trend Analysis:")
    for metric_type in [MetricType.PERFORMANCE, MetricType.ACCURACY, MetricType.TRUST]:
        if dashboard.metrics[metric_type]:
            trend = dashboard.analyze_trends(metric_type)
            print(f"  {metric_type.value}: {trend.trend} (confidence: {trend.confidence:.1f}%)")
    
    # Test alerts
    print("\n4. Active Alerts:")
    alerts = dashboard.get_active_alerts()
    for alert in alerts[:3]:
        print(f"  {alert.level.value.upper()}: {alert.message}")
    
    # Display dashboard
    print("\n5. Dashboard Display:")
    print(dashboard.format_dashboard_display())
    
    print("\n Metrics Dashboard Test Complete!")


if __name__ == "__main__":
    asyncio.run(test_metrics_dashboard())
