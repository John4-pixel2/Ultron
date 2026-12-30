"""
Dynamic Metrics Dashboard

Real-time dashboard for monitoring system metrics:
- Trust Score (from QnA Validation Engine)
- Response Time
- Task Success Rate
- Resource Utilization
"""

from datetime import datetime
from typing import Dict, List, Optional
from collections import deque
import time
from dataclasses import dataclass
import asyncio


@dataclass
class ProactiveInsight:
    """Proactive insight from Master Sommelier"""
    type: str
    title: str
    description: str
    confidence: float
    action_items: List[str]
    priority: str
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


class MetricsDashboard:
    """
    Real-time metrics dashboard with historical tracking and Master Sommelier integration.
    """
    
    def __init__(self, history_size: int = 100):
        self.history_size = history_size
        self.trust_score_history: deque = deque(maxlen=history_size)
        self.response_time_history: deque = deque(maxlen=history_size)
        self.success_rate_history: deque = deque(maxlen=history_size)
        
        self.current_trust_score: float = 0.0
        self.current_response_time_ms: float = 0.0
        self.current_success_rate: float = 0.0
        self.total_tasks: int = 0
        self.successful_tasks: int = 0
        
        # Master Sommelier integration
        self.proactive_insights: List[ProactiveInsight] = []
        self.sommelier_last_update: Optional[datetime] = None
        
        # Real-time monitoring
        self.monitoring_active = False
        self.monitoring_task: Optional[asyncio.Task] = None
        self.monitoring_interval = 5.0  # seconds
        
    def update_trust_score(self, score: float):
        """Update trust score from QnA Validation Engine"""
        self.current_trust_score = score
        self.trust_score_history.append({
            "timestamp": datetime.now().isoformat(),
            "value": score
        })
        
    def update_response_time(self, time_ms: float):
        """Update response time"""
        self.current_response_time_ms = time_ms
        self.response_time_history.append({
            "timestamp": datetime.now().isoformat(),
            "value": time_ms
        })
        
    def record_task_completion(self, success: bool):
        """Record task completion and update success rate"""
        self.total_tasks += 1
        if success:
            self.successful_tasks += 1
        
        self.current_success_rate = self.successful_tasks / max(self.total_tasks, 1)
        self.success_rate_history.append({
            "timestamp": datetime.now().isoformat(),
            "value": self.current_success_rate
        })
        
    def add_proactive_insight(self, insight: ProactiveInsight):
        """Add proactive insight from Master Sommelier"""
        self.proactive_insights.append(insight)
        self.sommelier_last_update = datetime.now()
        
        # Keep only last 50 insights
        if len(self.proactive_insights) > 50:
            self.proactive_insights = self.proactive_insights[-50:]
    
    def get_dashboard_data(self) -> Dict:
        """Get current dashboard data for UI"""
        return {
            "trust_score": self.current_trust_score,
            "response_time_ms": self.current_response_time_ms,
            "success_rate": self.current_success_rate,
            "total_tasks": self.total_tasks,
            "successful_tasks": self.successful_tasks,
            "trust_trend": self._calculate_trend(self.trust_score_history),
            "response_trend": self._calculate_trend(
                self.response_time_history,
                lower_is_better=True,
            ),
            "success_trend": self._calculate_trend(self.success_rate_history),
            "proactive_insights": self._get_top_insights(5),
            "sommelier_last_update": self.sommelier_last_update.isoformat() if self.sommelier_last_update else None,
        }
        
    def _get_top_insights(self, limit: int) -> List[Dict]:
        """Get top N proactive insights sorted by priority and confidence"""
        priority_order = {"high": 0, "medium": 1, "low": 2}
        sorted_insights = sorted(
            self.proactive_insights,
            key=lambda x: (priority_order.get(x.priority, 99), -x.confidence)
        )
        
        return [
            {
                "type": insight.type,
                "title": insight.title,
                "description": insight.description,
                "confidence": insight.confidence,
                "action_items": insight.action_items,
                "priority": insight.priority,
                "timestamp": insight.timestamp.isoformat()
            }
            for insight in sorted_insights[:limit]
        ]
    
    async def start_monitoring(self):
        """Start real-time monitoring background task"""
        if self.monitoring_active:
            return
        
        self.monitoring_active = True
        self.monitoring_task = asyncio.create_task(self._monitoring_loop())
    
    async def stop_monitoring(self):
        """Stop real-time monitoring"""
        self.monitoring_active = False
        if self.monitoring_task:
            self.monitoring_task.cancel()
            try:
                await self.monitoring_task
            except asyncio.CancelledError:
                pass
    
    async def _monitoring_loop(self):
        """Background monitoring loop"""
        while self.monitoring_active:
            # Simulate metric updates (in real system, these would come from actual sources)
            await self._simulate_metric_updates()
            await asyncio.sleep(self.monitoring_interval)
    
    async def _simulate_metric_updates(self):
        """Simulate metric updates for demonstration"""
        # In production, this would fetch real metrics from the system
        pass
        
    def get_historical_data(self, metric: str) -> List[Dict]:
        """Get historical data for a specific metric"""
        if metric == "trust_score":
            return list(self.trust_score_history)
        elif metric == "response_time":
            return list(self.response_time_history)
        elif metric == "success_rate":
            return list(self.success_rate_history)
        return []
        
    def _calculate_trend(
        self,
        history: deque,
        lower_is_better: bool = False,
    ) -> str:
        """Calculate trend direction from history"""
        if len(history) < 2:
            return "stable"
        
        recent = list(history)[-10:]  # Last 10 points
        values = [point["value"] for point in recent]
        
        if values[-1] == values[0]:
            return "stable"

        if lower_is_better:
            return "improving" if values[-1] < values[0] else "declining"

        if values[-1] > values[0]:
            return "improving"

        return "declining"


# Singleton instance
dashboard = MetricsDashboard()

