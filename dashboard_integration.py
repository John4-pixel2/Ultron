#!/usr/bin/env python3
"""
AI Command Center Dashboard Integration
Provides real-time monitoring and control of autonomous QA systems.

Features:
- Real-time QA metrics and insights
- Interactive system control
- Data visualization with charts
- Central monitoring hub
"""

import asyncio
import json
import os
import statistics

# Import our core systems
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).parent.parent))

from autonomous_qa_system import AutonomousQASystem
from github_integration import GitHubIntegration
from predictive_analytics import PredictiveAnalytics
from runtime.windsurf_core import WindsurfCore
from user_psychology_simulator import UserPsychologySimulator


@dataclass
class DashboardMetrics:
    """Dashboard metrics data structure."""

    timestamp: datetime = field(default_factory=datetime.now)
    qa_metrics: Dict[str, Any] = field(default_factory=dict)
    psychology_metrics: Dict[str, Any] = field(default_factory=dict)
    runtime_metrics: Dict[str, Any] = field(default_factory=dict)
    github_metrics: Dict[str, Any] = field(default_factory=dict)
    predictive_metrics: Dict[str, Any] = field(default_factory=dict)
    system_health: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AlertData:
    """Alert data structure."""

    alert_type: str
    severity: str
    message: str
    timestamp: datetime = field(default_factory=datetime.now)
    resolved: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


class AIDashboardIntegration:
    """
    AI Command Center dashboard integration.

    Provides real-time monitoring, control, and visualization
    for all autonomous QA systems.
    """

    def __init__(self, project_path: str):
        self.project_path = Path(project_path).resolve()

        # Ensure required directories exist
        try:
            (self.project_path / ".mission_data").mkdir(parents=True, exist_ok=True)
        except PermissionError:
            print(
                f"⚠️  Permission denied for {self.project_path}, using current directory"
            )
            self.project_path = Path.cwd()
            (self.project_path / ".mission_data").mkdir(parents=True, exist_ok=True)

        # Initialize all systems with error handling
        try:
            self.windsurf_core = WindsurfCore(str(project_path))
        except Exception as e:
            print(f"⚠️  Failed to initialize Windsurf Core: {e}")
            self.windsurf_core = None

        try:
            self.qa_system = AutonomousQASystem(Path(project_path))
        except Exception as e:
            print(f"⚠️  Failed to initialize QA System: {e}")
            self.qa_system = None

        try:
            self.psychology_simulator = UserPsychologySimulator(Path(project_path))
        except Exception as e:
            print(f"⚠️  Failed to initialize Psychology Simulator: {e}")
            self.psychology_simulator = None

        try:
            self.github_integration = GitHubIntegration(str(project_path))
        except Exception as e:
            print(f"⚠️  Failed to initialize GitHub Integration: {e}")
            self.github_integration = None

        try:
            self.predictive_analytics = PredictiveAnalytics(str(project_path))
        except Exception as e:
            print(f"⚠️  Failed to initialize Predictive Analytics: {e}")
            self.predictive_analytics = None

        # Dashboard data
        self.metrics_history: List[DashboardMetrics] = []
        self.alerts: List[AlertData] = []
        self.dashboard_config_path = self.project_path / ".dashboard_config.json"

        # Configuration
        self.config = self._load_dashboard_config()

        # Real-time monitoring
        self.monitoring_active = False
        self.monitoring_interval = self.config.get("monitoring_interval", 60)  # seconds

        print("🎛️  AI Command Center Dashboard initialized")
        print(f"   Monitoring interval: {self.monitoring_interval}s")
        print(f"   Historical metrics: {len(self.metrics_history)}")
        print(f"   Active alerts: {len(self.alerts)}")

    def _load_dashboard_config(self) -> Dict[str, Any]:
        """Load dashboard configuration."""
        default_config = {
            "monitoring_interval": 60,
            "alert_thresholds": {
                "critical_issues": 5,
                "high_risk_score": 0.7,
                "ux_frustration_level": 0.8,
            },
            "chart_settings": {
                "max_data_points": 100,
                "refresh_rate": 30,
                "auto_scale": True,
            },
            "notifications": {"email": False, "slack": False, "in_app": True},
            "display_settings": {
                "theme": "dark",
                "compact_mode": False,
                "show_advanced": True,
            },
        }

        if self.dashboard_config_path.exists():
            try:
                with open(self.dashboard_config_path, "r") as f:
                    config = json.load(f)
                    # Merge with defaults
                    default_config.update(config)
            except Exception as e:
                print(f"⚠️  Error loading dashboard config: {e}")

        # Save config if it didn't exist
        if not self.dashboard_config_path.exists():
            with open(self.dashboard_config_path, "w") as f:
                json.dump(default_config, f, indent=2)

        return default_config

    async def collect_metrics(self) -> DashboardMetrics:
        """Collect metrics from all systems."""
        print("📊 Collecting dashboard metrics...")

        metrics = DashboardMetrics()

        # QA System Metrics
        try:
            if self.windsurf_core:
                qa_status = self.windsurf_core.get_system_status()
                metrics.qa_metrics = {
                    "system_status": "active",
                    "indexed_files": qa_status.get("indexed_files", 0),
                    "memory_entries": qa_status.get("memory_stats", {}).get(
                        "project_entries", 0
                    ),
                    "active_rules": qa_status.get("active_rules", 0),
                    "registered_flows": qa_status.get("registered_flows", 0),
                    "last_run": datetime.now().isoformat(),
                }
            else:
                metrics.qa_metrics = {"system_status": "not_initialized"}
        except Exception as e:
            metrics.qa_metrics = {"system_status": "error", "error": str(e)}

        # Psychology Simulator Metrics
        try:
            if self.psychology_simulator:
                # Simulate a quick psychology analysis
                sample_file = self.project_path / "autonomous_qa_system.py"
                if sample_file.exists():
                    psychology_results = (
                        await self.psychology_simulator.simulate_user_interactions(
                            sample_file
                        )
                    )
                    metrics.psychology_metrics = {
                        "system_status": "active",
                        "total_ux_issues": len(
                            psychology_results.get("all_issues", [])
                        ),
                        "user_types_tested": len(
                            psychology_results.get("issues_by_user_type", {})
                        ),
                        "critical_frustration": psychology_results.get(
                            "summary", {}
                        ).get("critical_frustration_count", 0),
                        "last_analysis": datetime.now().isoformat(),
                    }
                else:
                    metrics.psychology_metrics = {"system_status": "no_data"}
            else:
                metrics.psychology_metrics = {"system_status": "not_initialized"}
        except Exception as e:
            metrics.psychology_metrics = {"system_status": "error", "error": str(e)}

        # Runtime Metrics
        try:
            if self.windsurf_core:
                runtime_status = self.windsurf_core.get_system_status()
                metrics.runtime_metrics = {
                    "system_status": "active",
                    "project_path": str(self.project_path),
                    "indexed_files": runtime_status.get("indexed_files", 0),
                    "memory_stats": runtime_status.get("memory_stats", {}),
                    "active_flows": runtime_status.get("active_flows", 0),
                    "governance_rules": runtime_status.get("active_rules", 0),
                }
            else:
                metrics.runtime_metrics = {"system_status": "not_initialized"}
        except Exception as e:
            metrics.runtime_metrics = {"system_status": "error", "error": str(e)}

        # GitHub Integration Metrics
        try:
            if self.github_integration:
                github_config = self.github_integration.config
                metrics.github_metrics = {
                    "system_status": "active",
                    "webhook_configured": bool(github_config.get("test_on_pr")),
                    "auto_comment": github_config.get("auto_comment", False),
                    "block_merge_on_critical": github_config.get(
                        "block_merge_on_critical", False
                    ),
                    "last_webhook": "no_recent_activity",
                }
            else:
                metrics.github_metrics = {"system_status": "not_initialized"}
        except Exception as e:
            metrics.github_metrics = {"system_status": "error", "error": str(e)}

        # Predictive Analytics Metrics
        try:
            if self.predictive_analytics:
                predictive_insights = (
                    self.predictive_analytics.get_predictive_insights()
                )
                metrics.predictive_metrics = {
                    "system_status": "active",
                    "historical_records": predictive_insights.get(
                        "historical_records", 0
                    ),
                    "known_patterns": predictive_insights.get("known_patterns", 0),
                    "model_trained": predictive_insights.get("model_trained", False),
                    "high_risk_patterns": len(
                        predictive_insights.get("high_risk_patterns", [])
                    ),
                    "recent_trends": predictive_insights.get("recent_trends", {}),
                }
            else:
                metrics.predictive_metrics = {"system_status": "not_initialized"}
        except Exception as e:
            metrics.predictive_metrics = {"system_status": "error", "error": str(e)}

        # System Health
        metrics.system_health = self._calculate_system_health(metrics)

        # Store in history
        self.metrics_history.append(metrics)

        # Keep only recent history
        max_history = self.config["chart_settings"]["max_data_points"]
        if len(self.metrics_history) > max_history:
            self.metrics_history = self.metrics_history[-max_history:]

        # Check for alerts
        await self._check_alerts(metrics)

        return metrics

    def _calculate_system_health(self, metrics: DashboardMetrics) -> Dict[str, Any]:
        """Calculate overall system health."""
        health_score = 0
        max_score = 0
        issues = []

        # QA System Health
        if metrics.qa_metrics.get("system_status") == "active":
            health_score += 25
            if metrics.qa_metrics.get("indexed_files", 0) > 0:
                health_score += 5
        else:
            issues.append("QA System not active")
        max_score += 30

        # Psychology Simulator Health
        if metrics.psychology_metrics.get("system_status") == "active":
            health_score += 20
        else:
            issues.append("Psychology Simulator not active")
        max_score += 20

        # Runtime Health
        if metrics.runtime_metrics.get("system_status") == "active":
            health_score += 25
        else:
            issues.append("Runtime System not active")
        max_score += 25

        # GitHub Integration Health
        if metrics.github_metrics.get("system_status") == "active":
            health_score += 15
        else:
            issues.append("GitHub Integration not active")
        max_score += 15

        # Predictive Analytics Health
        if metrics.predictive_metrics.get("system_status") == "active":
            health_score += 10
        else:
            issues.append("Predictive Analytics not active")
        max_score += 10

        overall_health = (health_score / max_score) * 100 if max_score > 0 else 0

        return {
            "overall_score": overall_health,
            "status": (
                "healthy"
                if overall_health >= 80
                else "degraded" if overall_health >= 60 else "critical"
            ),
            "issues": issues,
            "last_check": datetime.now().isoformat(),
        }

    async def _check_alerts(self, metrics: DashboardMetrics):
        """Check for alert conditions."""
        thresholds = self.config["alert_thresholds"]

        # Check QA alerts
        if metrics.qa_metrics.get("system_status") != "active":
            self._create_alert("qa_system", "critical", "QA System is not active")

        # Check psychology alerts
        critical_frustration = metrics.psychology_metrics.get("critical_frustration", 0)
        if critical_frustration > thresholds["critical_issues"]:
            self._create_alert(
                "psychology", "high", f"High frustration level: {critical_frustration}"
            )

        # Check predictive alerts
        predictive_insights = metrics.predictive_metrics
        if (
            predictive_insights.get("model_trained")
            and predictive_insights.get("recent_trends", {}).get("trend")
            == "increasing"
        ):
            self._create_alert(
                "predictive",
                "high",
                "Predictive analytics indicates an increasing trend in issues.",
            )

        high_risk_patterns_count = predictive_insights.get("high_risk_patterns", 0)
        if high_risk_patterns_count > 3:
            self._create_alert(
                "predictive",
                "medium",
                f"Predictive analytics detected {high_risk_patterns_count} high-risk patterns.",
            )

        # Check system health alerts
        health_score = metrics.system_health.get("overall_score", 100)
        if health_score < 60:
            self._create_alert(
                "system_health",
                "critical",
                f"System health degraded: {health_score:.1f}%",
            )
        elif health_score < 80:
            self._create_alert(
                "system_health",
                "medium",
                f"System health degraded: {health_score:.1f}%",
            )

    def _create_alert(self, alert_type: str, severity: str, message: str):
        """Create a new alert."""
        # Check if similar alert already exists
        for alert in self.alerts:
            if (
                alert.alert_type == alert_type
                and alert.severity == severity
                and alert.message == message
                and not alert.resolved
            ):
                return  # Duplicate alert

        alert = AlertData(alert_type=alert_type, severity=severity, message=message)

        self.alerts.append(alert)

        # Keep only recent alerts
        if len(self.alerts) > 50:
            self.alerts = self.alerts[-50:]

        print(f"🚨 Alert created: {severity.upper()} - {message}")

    async def start_monitoring(self):
        """Start real-time monitoring."""
        if self.monitoring_active:
            print("⚠️  Monitoring already active")
            return

        self.monitoring_active = True
        print(
            f"🔄 Starting real-time monitoring (interval: {self.monitoring_interval}s)"
        )

        while self.monitoring_active:
            try:
                await self.collect_metrics()
                await asyncio.sleep(self.monitoring_interval)
            except Exception as e:
                print(f"❌ Monitoring error: {e}")
                await asyncio.sleep(10)  # Wait before retrying

    def stop_monitoring(self):
        """Stop real-time monitoring."""
        self.monitoring_active = False
        print("⏹️  Monitoring stopped")

    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get complete dashboard data for frontend."""
        latest_metrics = self.metrics_history[-1] if self.metrics_history else None

        return {
            "current_metrics": latest_metrics.__dict__ if latest_metrics else None,
            "metrics_history": [
                m.__dict__ for m in self.metrics_history[-20:]
            ],  # Last 20 entries
            "alerts": [a.__dict__ for a in self.alerts if not a.resolved],
            "system_status": {
                "monitoring_active": self.monitoring_active,
                "last_update": datetime.now().isoformat(),
                "config": self.config,
            },
            "charts_data": self._prepare_charts_data(),
        }

    def _prepare_charts_data(self) -> Dict[str, Any]:
        """Prepare data for charts."""
        if not self.metrics_history:
            return {}

        # Time series data
        timestamps = [m.timestamp.isoformat() for m in self.metrics_history]

        # QA metrics over time
        qa_files = [m.qa_metrics.get("indexed_files", 0) for m in self.metrics_history]

        # Psychology metrics over time
        ux_issues = [
            m.psychology_metrics.get("total_ux_issues", 0) for m in self.metrics_history
        ]

        # System health over time
        health_scores = [
            m.system_health.get("overall_score", 0) for m in self.metrics_history
        ]

        return {
            "time_series": {
                "timestamps": timestamps,
                "qa_files": qa_files,
                "ux_issues": ux_issues,
                "health_scores": health_scores,
            },
            "current_status": {
                "total_alerts": len([a for a in self.alerts if not a.resolved]),
                "critical_alerts": len(
                    [
                        a
                        for a in self.alerts
                        if not a.resolved and a.severity == "critical"
                    ]
                ),
                "system_health": (
                    self.metrics_history[-1].system_health
                    if self.metrics_history
                    else {"overall_score": 0}
                ),
            },
            "predictions": {
                "trend": (
                    "stable"
                    if len(health_scores) < 2
                    else (
                        "improving"
                        if health_scores[-1] > health_scores[-2]
                        else "degrading"
                    )
                )
            },
        }

    async def run_quick_analysis(self) -> Dict[str, Any]:
        """Run quick analysis for dashboard."""
        print("🚀 Running quick dashboard analysis...")

        # Collect current metrics
        metrics = await self.collect_metrics()

        # Generate insights
        insights = {
            "summary": {
                "system_health": metrics.system_health.get("overall_score", 0),
                "active_systems": sum(
                    [
                        1
                        for system in [
                            metrics.qa_metrics,
                            metrics.psychology_metrics,
                            metrics.runtime_metrics,
                            metrics.github_metrics,
                            metrics.predictive_metrics,
                        ]
                        if system.get("system_status") == "active"
                    ]
                ),
                "total_alerts": len([a for a in self.alerts if not a.resolved]),
                "last_update": datetime.now().isoformat(),
            },
            "recommendations": self._generate_dashboard_recommendations(metrics),
            "key_metrics": {
                "qa_files_indexed": metrics.qa_metrics.get("indexed_files", 0),
                "ux_issues_found": metrics.psychology_metrics.get("total_ux_issues", 0),
                "risk_patterns": metrics.predictive_metrics.get(
                    "high_risk_patterns", 0
                ),
                "system_health_score": metrics.system_health.get("overall_score", 0),
            },
        }

        return insights

    def _generate_dashboard_recommendations(
        self, metrics: DashboardMetrics
    ) -> List[str]:
        """Generate dashboard recommendations."""
        recommendations = []

        # System health recommendations
        health_score = metrics.system_health.get("overall_score", 100)
        if health_score < 80:
            recommendations.append("🔍 Investigate system health issues")

        # QA recommendations
        if metrics.qa_metrics.get("system_status") != "active":
            recommendations.append("🤖 Restart QA System")

        # Psychology recommendations
        if metrics.psychology_metrics.get("critical_frustration", 0) > 0:
            recommendations.append("🧠 Address user experience issues")

        # Predictive recommendations
        predictive_insights = metrics.predictive_metrics
        if not predictive_insights.get("model_trained", False):
            recommendations.append(
                "🧠 Train predictive model with historical data for better predictions"
            )

        if predictive_insights.get("recent_trends", {}).get("trend") == "increasing":
            recommendations.append(
                "📈 Predictive analytics suggests an increasing trend in issues. Investigate recent changes."
            )

        if predictive_insights.get("high_risk_patterns", 0) > 0:
            recommendations.append(
                "🔍 Review files associated with high-risk patterns identified by predictive analytics."
            )

        # GitHub recommendations
        if not metrics.github_metrics.get("webhook_configured", False):
            recommendations.append(
                "🔗 Configure GitHub webhooks for automated testing and feedback"
            )

        return recommendations

    def resolve_alert(self, alert_index: int):
        """Resolve an alert."""
        if 0 <= alert_index < len(self.alerts):
            self.alerts[alert_index].resolved = True
            print(f"✅ Alert resolved: {self.alerts[alert_index].message}")

    def get_system_summary(self) -> Dict[str, Any]:
        """Get system summary for quick overview."""
        latest_metrics = self.metrics_history[-1] if self.metrics_history else None

        if not latest_metrics:
            return {"status": "no_data", "message": "No metrics collected yet"}

        return {
            "status": "active",
            "system_health": latest_metrics.system_health.get("overall_score", 0),
            "active_systems": sum(
                [
                    1
                    for system in [
                        latest_metrics.qa_metrics,
                        latest_metrics.psychology_metrics,
                        latest_metrics.runtime_metrics,
                        latest_metrics.github_metrics,
                        latest_metrics.predictive_metrics,
                    ]
                    if system.get("system_status") == "active"
                ]
            ),
            "total_alerts": len([a for a in self.alerts if not a.resolved]),
            "last_update": latest_metrics.timestamp.isoformat(),
            "key_insights": {
                "qa_files": latest_metrics.qa_metrics.get("indexed_files", 0),
                "ux_issues": latest_metrics.psychology_metrics.get(
                    "total_ux_issues", 0
                ),
                "risk_patterns": latest_metrics.predictive_metrics.get(
                    "high_risk_patterns", 0
                ),
            },
        }


# Usage example
if __name__ == "__main__":

    async def demo():
        # Initialize dashboard
        dashboard = AIDashboardIntegration(
            "/Users/johanneschreiber/PycharmProjects/PythonProject10"
        )

        print("🎛️  AI Command Center Dashboard Demo")
        print("=" * 50)

        # Run quick analysis
        analysis = await dashboard.run_quick_analysis()
        print(f"📊 System Analysis:")
        print(f"   System Health: {analysis['summary']['system_health']:.1f}%")
        print(f"   Active Systems: {analysis['summary']['active_systems']}/5")
        print(f"   Active Alerts: {analysis['summary']['total_alerts']}")
        print(f"   Last Update: {analysis['summary']['last_update']}")

        # Key metrics
        print(f"\n🔑 Key Metrics:")
        for key, value in analysis["key_metrics"].items():
            print(f"   {key}: {value}")

        # Recommendations
        print(f"\n💡 Recommendations:")
        for rec in analysis["recommendations"]:
            print(f"   {rec}")

        # Dashboard data
        dashboard_data = dashboard.get_dashboard_data()
        print(f"\n📈 Dashboard Data Ready:")
        print(f"   Metrics History: {len(dashboard_data['metrics_history'])} entries")
        print(f"   Active Alerts: {len(dashboard_data['alerts'])}")
        print(f"   Charts Data: {len(dashboard_data['charts_data'])} datasets")

        # System summary
        summary = dashboard.get_system_summary()
        print(f"\n📋 System Summary:")
        for key, value in summary.items():
            print(f"   {key}: {value}")

        # Start monitoring for a few seconds (demo)
        print(f"\n🔄 Starting monitoring demo (10 seconds)...")
        monitoring_task = asyncio.create_task(dashboard.start_monitoring())

        await asyncio.sleep(10)
        dashboard.stop_monitoring()

        print(f"✅ Dashboard demo complete!")

    asyncio.run(demo())
