#!/usr/bin/env python3
"""
💰 Revenue Simulator
Track monetization potential without real transactions
"""

from dataclasses import dataclass, field
from typing import Dict, List
from .world_state import WorldState, ResourceType


@dataclass
class ValueSignal:
    time_saved_hours: float = 0.0
    decisions_improved: int = 0
    errors_prevented: int = 0
    user_satisfaction: float = 0.0  # 0-1 scale
    tasks_completed: int = 0
    trust_built: float = 0.0


class RevenueSimulator:
    """
    Simulate monetization pathways without real transactions
    Helps validate business model before building payment infrastructure
    """
    
    def __init__(self):
        self.value_signals = ValueSignal()
        self.pricing_model = {
            "time_value_per_hour": 50,  # $50/hr proxy for professional time
            "decision_value": 10,        # $10 per improved decision
            "error_prevention_value": 25, # $25 per prevented error
            "trust_multiplier": 2.0       # Trust doubles value
        }
        self.revenue_history: List[Dict] = []
    
    def estimate_value_created(self, simulation_result: Dict) -> Dict:
        """
        Estimate economic value from agent performance
        All hypothetical — for planning, not billing
        """
        actual_success = simulation_result.get("actual_success", False)
        task_complexity = simulation_result.get("task_features", {}).get("task_complexity", 0.5)
        trust_level = simulation_result.get("world_state", {}).get("trust", 0.5)
        
        if actual_success:
            # Update value signals based on success
            self.value_signals.tasks_completed += 1
            self.value_signals.time_saved_hours += 0.5 * task_complexity
            self.value_signals.decisions_improved += 1
            self.value_signals.trust_built += 0.1 * task_complexity
            
            # Higher complexity tasks prevent more potential errors
            if task_complexity > 0.7:
                self.value_signals.errors_prevented += 1
            
            # User satisfaction improves with success and trust
            self.value_signals.user_satisfaction = min(1.0, 
                self.value_signals.user_satisfaction + 0.05 * task_complexity
            )
        else:
            # Failure reduces satisfaction and trust slightly
            self.value_signals.user_satisfaction = max(0.0, 
                self.value_signals.user_satisfaction - 0.02
            )
            self.value_signals.trust_built = max(0.0, 
                self.value_signals.trust_built - 0.05
            )
        
        # Calculate monetary value
        estimated_value_usd = (
            self.value_signals.time_saved_hours * self.pricing_model["time_value_per_hour"] +
            self.value_signals.decisions_improved * self.pricing_model["decision_value"] +
            self.value_signals.errors_prevented * self.pricing_model["error_prevention_value"]
        )
        
        # Apply trust multiplier
        trust_multiplier = 1.0 + (self.value_signals.trust_built * self.pricing_model["trust_multiplier"])
        final_value = estimated_value_usd * trust_multiplier
        
        # Record for tracking
        revenue_record = {
            "tick": simulation_result.get("tick", 0),
            "value_created": final_value,
            "task_success": actual_success,
            "cumulative_signals": {
                "time_saved": self.value_signals.time_saved_hours,
                "decisions": self.value_signals.decisions_improved,
                "errors_prevented": self.value_signals.errors_prevented,
                "satisfaction": self.value_signals.user_satisfaction,
                "trust": self.value_signals.trust_built
            }
        }
        self.revenue_history.append(revenue_record)
        
        return {
            "value_signals": {
                "time_saved_hours": self.value_signals.time_saved_hours,
                "decisions_improved": self.value_signals.decisions_improved,
                "errors_prevented": self.value_signals.errors_prevented,
                "user_satisfaction": self.value_signals.user_satisfaction,
                "trust_built": self.value_signals.trust_built,
                "tasks_completed": self.value_signals.tasks_completed
            },
            "estimated_value_usd": round(final_value, 2),
            "trust_multiplier": trust_multiplier,
            "note": "Hypothetical — for business model validation only"
        }
    
    def get_monetization_insights(self) -> Dict[str, any]:
        """Generate insights for business planning"""
        if not self.revenue_history:
            return {"message": "No revenue simulation data yet"}
        
        recent_records = self.revenue_history[-20:]  # Last 20 records
        
        # Calculate trends
        total_value = sum(r["value_created"] for r in recent_records)
        avg_value_per_task = total_value / len(recent_records) if recent_records else 0
        
        success_rate = sum(1 for r in recent_records if r["task_success"]) / len(recent_records)
        
        # Value growth rate
        if len(recent_records) >= 10:
            early_avg = sum(r["value_created"] for r in recent_records[:10]) / 10
            recent_avg = sum(r["value_created"] for r in recent_records[-10:]) / 10
            growth_rate = (recent_avg - early_avg) / early_avg if early_avg > 0 else 0
        else:
            growth_rate = 0
        
        return {
            "total_simulated_value": round(total_value, 2),
            "avg_value_per_task": round(avg_value_per_task, 2),
            "success_rate": success_rate,
            "value_growth_rate": growth_rate,
            "cumulative_signals": {
                "time_saved_hours": self.value_signals.time_saved_hours,
                "decisions_improved": self.value_signals.decisions_improved,
                "errors_prevented": self.value_signals.errors_prevented,
                "user_satisfaction": self.value_signals.user_satisfaction,
                "trust_built": self.value_signals.trust_built
            },
            "business_model_health": self._assess_business_health()
        }
    
    def _assess_business_health(self) -> str:
        """Simple business model health assessment"""
        signals = self.value_signals
        
        if signals.user_satisfaction > 0.8 and signals.trust_built > 0.5:
            return "EXCELLENT - Ready for monetization"
        elif signals.user_satisfaction > 0.6 and signals.trust_built > 0.3:
            return "GOOD - Approaching monetization readiness"
        elif signals.decisions_improved > 10:
            return "PROMISING - Building value, need more user engagement"
        elif signals.tasks_completed > 5:
            return "DEVELOPING - Early traction, focus on satisfaction"
        else:
            return "EARLY - Build more value before monetization"
    
    def suggest_monetization_strategy(self) -> List[str]:
        """Suggest monetization approaches based on current signals"""
        strategies = []
        signals = self.value_signals
        
        if signals.time_saved_hours > 5:
            strategies.append("Time-saving subscription model")
        
        if signals.decisions_improved > 10:
            strategies.append("Decision support premium tier")
        
        if signals.errors_prevented > 5:
            strategies.append("Error prevention insurance model")
        
        if signals.trust_built > 0.7:
            strategies.append("Trust-based enterprise pricing")
        
        if signals.user_satisfaction > 0.8:
            strategies.append("Satisfaction-guaranteed pricing")
        
        if not strategies:
            strategies.append("Focus on value creation before monetization")
        
        return strategies
