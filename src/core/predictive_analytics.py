"""
Predictive Analytics

Predicts future trends based on historical metrics data.
"""

from typing import Dict, List, Optional
from collections import deque
from datetime import datetime
import statistics


class PredictiveAnalytics:
    """
    Predictive analytics for metrics forecasting.
    Uses simple statistical methods for trend prediction.
    """
    
    def __init__(self, history_size: int = 100):
        self.history_size = history_size
        self.trust_score_history: deque = deque(maxlen=history_size)
        self.response_time_history: deque = deque(maxlen=history_size)
        self.success_rate_history: deque = deque(maxlen=history_size)
        
    def add_trust_score(self, score: float):
        """Add trust score data point"""
        self.trust_score_history.append({
            "timestamp": datetime.now().isoformat(),
            "value": score
        })
        
    def add_response_time(self, time_ms: float):
        """Add response time data point"""
        self.response_time_history.append({
            "timestamp": datetime.now().isoformat(),
            "value": time_ms
        })
        
    def add_success_rate(self, rate: float):
        """Add success rate data point"""
        self.success_rate_history.append({
            "timestamp": datetime.now().isoformat(),
            "value": rate
        })
        
    def predict_next_trust_score(self) -> Optional[float]:
        """Predict next trust score using linear regression"""
        values = [point["value"] for point in self.trust_score_history]
        if len(values) < 3:
            return None
        return self._linear_regression_predict(values)
        
    def predict_next_response_time(self) -> Optional[float]:
        """Predict next response time using linear regression"""
        values = [point["value"] for point in self.response_time_history]
        if len(values) < 3:
            return None
        return self._linear_regression_predict(values)
        
    def predict_next_success_rate(self) -> Optional[float]:
        """Predict next success rate using linear regression"""
        values = [point["value"] for point in self.success_rate_history]
        if len(values) < 3:
            return None
        return self._linear_regression_predict(values)
        
    def _linear_regression_predict(self, values: List[float]) -> float:
        """Simple linear regression prediction"""
        n = len(values)
        x = list(range(n))
        
        # Calculate slope and intercept
        sum_x = sum(x)
        sum_y = sum(values)
        sum_xy = sum(xi * yi for xi, yi in zip(x, values))
        sum_x2 = sum(xi * xi for xi in x)
        
        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
        intercept = (sum_y - slope * sum_x) / n
        
        # Predict next value
        return slope * n + intercept
        
    def get_predictions(self) -> Dict:
        """Get all predictions"""
        return {
            "trust_score_prediction": self.predict_next_trust_score(),
            "response_time_prediction": self.predict_next_response_time(),
            "success_rate_prediction": self.predict_next_success_rate(),
        }


# Singleton instance
predictive_analytics = PredictiveAnalytics()
