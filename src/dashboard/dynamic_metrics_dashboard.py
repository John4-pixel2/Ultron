"""
📊 Dynamic Metrics Dashboard - Futuristic UI with Real-Time Analytics
Live metrics, predictive analytics, alert system, dark mode support
"""

import asyncio
import json
import logging
import sys
from collections import deque
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

logger = logging.getLogger(__name__)


class MetricType(Enum):
    TRUST_SCORE = "trust_score"
    ACCURACY = "accuracy"
    RESPONSE_TIME = "response_time"
    SUCCESS_RATE = "success_rate"
    AGENT_PERFORMANCE = "agent_performance"
    SYSTEM_HEALTH = "system_health"


class AlertLevel(Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class MetricDataPoint:
    timestamp: str
    metric_type: MetricType
    value: float
    metadata: Dict[str, Any]


@dataclass
class Alert:
    id: str
    level: AlertLevel
    title: str
    message: str
    timestamp: str
    metric_type: Optional[MetricType]
    resolved: bool


@dataclass
class PredictiveTrend:
    metric_type: MetricType
    current_value: float
    predicted_value: float
    prediction_time: str
    confidence: float
    trend_direction: str  # "up", "down", "stable"
    analysis: str


class MetricsCollector:
    """Collect and store real-time metrics"""

    def __init__(self, max_history: int = 1000):
        self.metrics_history: Dict[MetricType, deque] = {
            metric_type: deque(maxlen=max_history) for metric_type in MetricType
        }

        self.current_metrics: Dict[MetricType, float] = {
            metric_type: 0.0 for metric_type in MetricType
        }

        self.alerts: List[Alert] = []
        self.alert_rules = self._init_alert_rules()

        logger.info("📊 Metrics Collector initialized")

    def _init_alert_rules(self) -> Dict[MetricType, Dict[str, float]]:
        """Initialize alert thresholds"""
        return {
            MetricType.TRUST_SCORE: {
                "critical_low": 50.0,
                "warning_low": 70.0,
            },
            MetricType.ACCURACY: {
                "critical_low": 60.0,
                "warning_low": 75.0,
            },
            MetricType.RESPONSE_TIME: {
                "warning_high": 2000.0,
                "critical_high": 5000.0,
            },
            MetricType.SUCCESS_RATE: {
                "critical_low": 70.0,
                "warning_low": 85.0,
            },
            MetricType.SYSTEM_HEALTH: {
                "critical_low": 60.0,
                "warning_low": 80.0,
            },
        }

    async def record_metric(
        self, metric_type: MetricType, value: float, metadata: Dict[str, Any] = None
    ):
        """Record a new metric value"""

        metadata = metadata or {}

        data_point = MetricDataPoint(
            timestamp=datetime.now().isoformat(),
            metric_type=metric_type,
            value=value,
            metadata=metadata,
        )

        self.metrics_history[metric_type].append(data_point)
        self.current_metrics[metric_type] = value

        await self._check_alerts(metric_type, value)

        logger.debug(f"📊 Recorded {metric_type.value}: {value}")

    async def _check_alerts(self, metric_type: MetricType, value: float):
        """Check if metric triggers any alerts"""

        rules = self.alert_rules.get(metric_type, {})

        if "critical_low" in rules and value < rules["critical_low"]:
            await self._create_alert(
                AlertLevel.CRITICAL,
                f"Critical: {metric_type.value} too low",
                f"{metric_type.value} dropped to {value:.2f} (threshold: {rules['critical_low']})",
                metric_type,
            )
        elif "critical_high" in rules and value > rules["critical_high"]:
            await self._create_alert(
                AlertLevel.CRITICAL,
                f"Critical: {metric_type.value} too high",
                f"{metric_type.value} reached {value:.2f} (threshold: {rules['critical_high']})",
                metric_type,
            )
        elif "warning_low" in rules and value < rules["warning_low"]:
            await self._create_alert(
                AlertLevel.WARNING,
                f"Warning: {metric_type.value} below optimal",
                f"{metric_type.value} is {value:.2f} (optimal: >{rules['warning_low']})",
                metric_type,
            )
        elif "warning_high" in rules and value > rules["warning_high"]:
            await self._create_alert(
                AlertLevel.WARNING,
                f"Warning: {metric_type.value} elevated",
                f"{metric_type.value} is {value:.2f} (optimal: <{rules['warning_high']})",
                metric_type,
            )

    async def _create_alert(
        self,
        level: AlertLevel,
        title: str,
        message: str,
        metric_type: Optional[MetricType],
    ):
        """Create a new alert"""

        alert_id = f"alert_{datetime.now().timestamp()}"

        alert = Alert(
            id=alert_id,
            level=level,
            title=title,
            message=message,
            timestamp=datetime.now().isoformat(),
            metric_type=metric_type,
            resolved=False,
        )

        self.alerts.append(alert)

        logger.warning(f"🚨 Alert: {title} - {message}")

    def get_metric_history(
        self, metric_type: MetricType, limit: int = 100
    ) -> List[MetricDataPoint]:
        """Get metric history"""
        history = list(self.metrics_history[metric_type])
        return history[-limit:]

    def get_active_alerts(self) -> List[Alert]:
        """Get all active (unresolved) alerts"""
        return [alert for alert in self.alerts if not alert.resolved]

    def resolve_alert(self, alert_id: str) -> bool:
        """Resolve an alert"""
        for alert in self.alerts:
            if alert.id == alert_id:
                alert.resolved = True
                return True
        return False


class PredictiveAnalytics:
    """Predictive analytics engine using simple time-series analysis"""

    def __init__(self, collector: MetricsCollector):
        self.collector = collector

    async def predict_trend(
        self, metric_type: MetricType, horizon_minutes: int = 30
    ) -> PredictiveTrend:
        """Predict future trend for a metric"""

        history = self.collector.get_metric_history(metric_type, limit=50)

        if len(history) < 5:
            return PredictiveTrend(
                metric_type=metric_type,
                current_value=self.collector.current_metrics[metric_type],
                predicted_value=self.collector.current_metrics[metric_type],
                prediction_time=(
                    datetime.now() + timedelta(minutes=horizon_minutes)
                ).isoformat(),
                confidence=0.3,
                trend_direction="stable",
                analysis="Insufficient data for prediction",
            )

        values = [dp.value for dp in history]
        current_value = values[-1]

        avg_change = sum(values[i] - values[i - 1] for i in range(1, len(values))) / (
            len(values) - 1
        )

        predicted_value = current_value + (avg_change * horizon_minutes / 5)

        if abs(avg_change) < 0.1:
            trend_direction = "stable"
        elif avg_change > 0:
            trend_direction = "up"
        else:
            trend_direction = "down"

        volatility = self._calculate_volatility(values)
        confidence = max(0.5, min(1.0 - volatility, 0.95))

        analysis = self._generate_trend_analysis(
            current_value, predicted_value, trend_direction, confidence
        )

        return PredictiveTrend(
            metric_type=metric_type,
            current_value=current_value,
            predicted_value=predicted_value,
            prediction_time=(
                datetime.now() + timedelta(minutes=horizon_minutes)
            ).isoformat(),
            confidence=confidence,
            trend_direction=trend_direction,
            analysis=analysis,
        )

    def _calculate_volatility(self, values: List[float]) -> float:
        """Calculate metric volatility"""
        if len(values) < 2:
            return 0.0

        avg = sum(values) / len(values)
        variance = sum((v - avg) ** 2 for v in values) / len(values)
        std_dev = variance**0.5

        return std_dev / (avg if avg != 0 else 1)

    def _generate_trend_analysis(
        self, current: float, predicted: float, direction: str, confidence: float
    ) -> str:
        """Generate human-readable trend analysis"""

        change_percent = ((predicted - current) / current * 100) if current != 0 else 0

        if direction == "stable":
            return f"📊 Metric remains stable around {current:.2f} (±{abs(change_percent):.1f}%)"
        elif direction == "up":
            emoji = "📈" if change_percent > 0 else "⚠️"
            return f"{emoji} Trending upward: {current:.2f} → {predicted:.2f} (+{change_percent:.1f}%)"
        else:
            emoji = "📉" if change_percent < -10 else "⚠️"
            return f"{emoji} Trending downward: {current:.2f} → {predicted:.2f} ({change_percent:.1f}%)"


class DynamicMetricsDashboard:
    """
    Complete dynamic metrics dashboard with live updates and predictions
    """

    def __init__(self):
        self.collector = MetricsCollector()
        self.analytics = PredictiveAnalytics(self.collector)
        self._task_total = 0
        self._task_successful = 0

        self.dashboard_config = {
            "theme": "dark",  # "dark" or "light"
            "refresh_rate_seconds": 5,
            "show_predictions": True,
            "show_alerts": True,
            "chart_history_points": 50,
        }

        self._simulation_task = None

        logger.info("📊 Dynamic Metrics Dashboard initialized")

    async def start_live_monitoring(self):
        """Start live monitoring with simulated data"""
        logger.info("🚀 Starting live monitoring...")

        self._simulation_task = asyncio.create_task(self._simulate_metrics())

    async def stop_live_monitoring(self):
        """Stop live monitoring"""
        if self._simulation_task:
            self._simulation_task.cancel()
            logger.info("🛑 Stopped live monitoring")

    async def record_llm_response_time(self, response_time_ms: float, provider: str = "unknown"):
        """Record a real LLM response time measurement."""
        await self.collector.record_metric(
            MetricType.RESPONSE_TIME,
            response_time_ms,
            {"source": "llm", "provider": provider},
        )

    async def record_qna_validation(self, trust_score: float):
        """Record a real QnA validation trust score."""
        await self.collector.record_metric(
            MetricType.TRUST_SCORE,
            trust_score,
            {"source": "master_sommelier"},
        )

    async def record_task_completion(self, success: bool):
        """Record task success and update aggregate success rate."""
        self._task_total += 1
        if success:
            self._task_successful += 1

        success_rate = (self._task_successful / self._task_total) * 100
        await self.collector.record_metric(
            MetricType.SUCCESS_RATE,
            success_rate,
            {"source": "swarm_command"},
        )

    async def record_qna_session_metrics(self, user_id: str, trust_score: float, accuracy: float):
        """Record real QnA simulator metrics for a user."""
        await self.collector.record_metric(
            MetricType.TRUST_SCORE,
            trust_score,
            {"source": "qna_simulator", "user_id": user_id},
        )
        await self.collector.record_metric(
            MetricType.ACCURACY,
            accuracy,
            {"source": "qna_simulator", "user_id": user_id},
        )

    async def sync_qna_trust_scores(self) -> int:
        """
        Read trust scores from the QnA simulator's persistent store
        (.knowledge/trust_scores.json) and record them as real metrics.
        Returns number of users synced.
        """
        trust_path = PROJECT_ROOT / ".knowledge" / "trust_scores.json"
        if not trust_path.exists():
            return 0

        try:
            data = json.loads(trust_path.read_text())
        except (json.JSONDecodeError, IOError) as e:
            logger.warning(f"Could not read trust scores: {e}")
            return 0

        synced = 0
        for user_id, scores in data.items():
            trust_score = scores.get("trust_score", 0)
            total = scores.get("total_answers", 0)
            correct = scores.get("correct_answers", 0)
            accuracy = (correct / total * 100) if total > 0 else 0

            await self.collector.record_metric(
                MetricType.TRUST_SCORE,
                trust_score,
                {"source": "qna_simulator", "user_id": user_id},
            )
            await self.collector.record_metric(
                MetricType.ACCURACY,
                accuracy,
                {"source": "qna_simulator", "user_id": user_id},
            )
            synced += 1

        if synced:
            logger.info(f"📊 Synced trust scores for {synced} users")
        return synced

    async def _simulate_metrics(self):
        """Simulate realistic metrics for demo"""
        import random

        base_values = {
            MetricType.TRUST_SCORE: 85.0,
            MetricType.ACCURACY: 88.0,
            MetricType.RESPONSE_TIME: 500.0,
            MetricType.SUCCESS_RATE: 92.0,
            MetricType.SYSTEM_HEALTH: 95.0,
        }

        while True:
            for metric_type in MetricType:
                if metric_type == MetricType.AGENT_PERFORMANCE:
                    continue

                base = base_values.get(metric_type, 80.0)

                variance = random.gauss(0, 5)
                value = max(0, min(100, base + variance))

                if metric_type == MetricType.RESPONSE_TIME:
                    value = max(100, base + random.gauss(0, 100))

                await self.collector.record_metric(
                    metric_type, value, {"source": "simulation"}
                )

            await asyncio.sleep(self.dashboard_config["refresh_rate_seconds"])

    async def get_dashboard_data(self) -> Dict[str, Any]:
        """Get complete dashboard data"""

        live_metrics = {}
        predictions = {}

        for metric_type in MetricType:
            if metric_type == MetricType.AGENT_PERFORMANCE:
                continue

            live_metrics[metric_type.value] = {
                "current": self.collector.current_metrics[metric_type],
                "history": [
                    asdict(dp)
                    for dp in self.collector.get_metric_history(
                        metric_type, limit=self.dashboard_config["chart_history_points"]
                    )
                ],
            }

            if self.dashboard_config["show_predictions"]:
                trend = await self.analytics.predict_trend(metric_type)
                predictions[metric_type.value] = asdict(trend)

        alerts = []
        if self.dashboard_config["show_alerts"]:
            alerts = [asdict(alert) for alert in self.collector.get_active_alerts()]

        return {
            "timestamp": datetime.now().isoformat(),
            "theme": self.dashboard_config["theme"],
            "live_metrics": live_metrics,
            "predictions": predictions,
            "alerts": alerts,
            "system_status": self._calculate_system_status(),
            "config": self.dashboard_config,
        }

    def _calculate_system_status(self) -> Dict[str, Any]:
        """Calculate overall system status"""

        critical_alerts = len(
            [
                a
                for a in self.collector.get_active_alerts()
                if a.level == AlertLevel.CRITICAL
            ]
        )
        warning_alerts = len(
            [
                a
                for a in self.collector.get_active_alerts()
                if a.level == AlertLevel.WARNING
            ]
        )

        if critical_alerts > 0:
            status = "critical"
            emoji = "🔴"
        elif warning_alerts > 0:
            status = "warning"
            emoji = "🟡"
        else:
            status = "healthy"
            emoji = "🟢"

        avg_health = sum(self.collector.current_metrics.values()) / len(
            self.collector.current_metrics
        )

        return {
            "status": status,
            "emoji": emoji,
            "average_health": round(avg_health, 2),
            "critical_alerts": critical_alerts,
            "warning_alerts": warning_alerts,
        }

    async def generate_html_dashboard(self) -> str:
        """Generate futuristic HTML dashboard"""

        data = await self.get_dashboard_data()

        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🚀 Master Sommelier - Live Metrics Dashboard</title>
    <style>
        :root {{
            --bg-primary: #0a0e27;
            --bg-secondary: #151933;
            --bg-card: #1e2139;
            --text-primary: #e4e7ff;
            --text-secondary: #a3a8c3;
            --accent-blue: #00d4ff;
            --accent-purple: #b24bf3;
            --accent-green: #00ff88;
            --accent-red: #ff4757;
            --accent-yellow: #ffd93d;
        }}

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background: linear-gradient(135deg, var(--bg-primary) 0%, #1a1f3a 100%);
            color: var(--text-primary);
            min-height: 100vh;
            padding: 20px;
        }}

        .dashboard-container {{
            max-width: 1400px;
            margin: 0 auto;
        }}

        .header {{
            text-align: center;
            margin-bottom: 40px;
            padding: 30px;
            background: linear-gradient(135deg, var(--accent-purple) 0%, var(--accent-blue) 100%);
            border-radius: 20px;
            box-shadow: 0 10px 40px rgba(178, 75, 243, 0.3);
        }}

        .header h1 {{
            font-size: 3em;
            font-weight: 800;
            margin-bottom: 10px;
            text-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
        }}

        .system-status {{
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 20px;
            margin-top: 20px;
            font-size: 1.2em;
        }}

        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }}

        .metric-card {{
            background: var(--bg-card);
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 5px 20px rgba(0, 0, 0, 0.3);
            border: 1px solid rgba(255, 255, 255, 0.05);
            transition: transform 0.3s, box-shadow 0.3s;
        }}

        .metric-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 10px 30px rgba(0, 212, 255, 0.2);
        }}

        .metric-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }}

        .metric-title {{
            font-size: 0.9em;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 1px;
        }}

        .metric-value {{
            font-size: 3em;
            font-weight: 700;
            background: linear-gradient(135deg, var(--accent-blue), var(--accent-green));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 10px;
        }}

        .prediction-badge {{
            display: inline-block;
            padding: 5px 15px;
            background: rgba(0, 212, 255, 0.1);
            border: 1px solid var(--accent-blue);
            border-radius: 20px;
            font-size: 0.85em;
            margin-top: 10px;
        }}

        .alerts-section {{
            background: var(--bg-card);
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 40px;
        }}

        .alert-item {{
            padding: 15px;
            margin-bottom: 15px;
            border-radius: 10px;
            border-left: 4px solid;
        }}

        .alert-critical {{
            background: rgba(255, 71, 87, 0.1);
            border-color: var(--accent-red);
        }}

        .alert-warning {{
            background: rgba(255, 217, 61, 0.1);
            border-color: var(--accent-yellow);
        }}

        .trend-icon {{
            font-size: 1.5em;
        }}

        @keyframes pulse {{
            0%, 100% {{ opacity: 1; }}
            50% {{ opacity: 0.6; }}
        }}

        .live-indicator {{
            display: inline-block;
            width: 10px;
            height: 10px;
            background: var(--accent-green);
            border-radius: 50%;
            animation: pulse 2s infinite;
            margin-right: 10px;
        }}
    </style>
</head>
<body>
    <div class="dashboard-container">
        <div class="header">
            <h1>🚀 Master Sommelier Dashboard</h1>
            <div class="system-status">
                <span class="live-indicator"></span>
                <span>LIVE</span>
                <span>{data['system_status']['emoji']}</span>
                <span>{data['system_status']['status'].upper()}</span>
            </div>
        </div>

        <div class="metrics-grid">
"""

        for metric_name, metric_data in data["live_metrics"].items():
            prediction = data["predictions"].get(metric_name, {})
            current = metric_data["current"]

            trend_emoji = ""
            if prediction:
                direction = prediction.get("trend_direction", "stable")
                if direction == "up":
                    trend_emoji = "📈"
                elif direction == "down":
                    trend_emoji = "📉"
                else:
                    trend_emoji = "➡️"

            html += f"""
            <div class="metric-card">
                <div class="metric-header">
                    <span class="metric-title">{metric_name.replace('_', ' ').title()}</span>
                    <span class="trend-icon">{trend_emoji}</span>
                </div>
                <div class="metric-value">{current:.1f}%</div>
"""

            if prediction:
                predicted = prediction.get("predicted_value", 0)
                confidence = prediction.get("confidence", 0) * 100
                html += f"""
                <div class="prediction-badge">
                    📊 Predicted: {predicted:.1f}% (Confidence: {confidence:.0f}%)
                </div>
"""

            html += """
            </div>
"""

        html += """
        </div>

        <div class="alerts-section">
            <h2 style="margin-bottom: 20px;">🚨 Active Alerts</h2>
"""

        if data["alerts"]:
            for alert in data["alerts"]:
                alert_class = (
                    "alert-critical"
                    if alert["level"] == "critical"
                    else "alert-warning"
                )
                html += f"""
            <div class="alert-item {alert_class}">
                <strong>{alert['title']}</strong><br>
                <span style="color: var(--text-secondary);">{alert['message']}</span>
            </div>
"""
        else:
            html += """
            <p style="color: var(--text-secondary); text-align: center; padding: 20px;">
                ✅ No active alerts. System operating normally.
            </p>
"""

        html += """
        </div>

        <script>
            setInterval(() => {
                location.reload();
            }, 5000);
        </script>
    </div>
</body>
</html>
"""

        return html


dashboard = DynamicMetricsDashboard()


if __name__ == "__main__":
    import asyncio

    async def test_dashboard():
        """Test dashboard"""

        print("🚀 Starting Dynamic Metrics Dashboard...")

        await dashboard.start_live_monitoring()

        await asyncio.sleep(15)

        data = await dashboard.get_dashboard_data()
        print("\n📊 Dashboard Data:")
        print(json.dumps(data, indent=2, default=str))

        html = await dashboard.generate_html_dashboard()

        output_path = Path("dashboard_preview.html")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)

        print(f"\n✅ Dashboard HTML saved to: {output_path}")
        print(f"🌐 Open in browser: file://{output_path.absolute()}")

        await dashboard.stop_live_monitoring()

    asyncio.run(test_dashboard())
