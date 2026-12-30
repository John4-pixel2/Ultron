#!/usr/bin/env python3
"""
🔮 Micro-Fidelity Prediction ("microfis")
Simple, interpretable prediction layer for bootstrap simulation
"""

import math
from typing import Dict, List
from .world_state import WorldState, ResourceType


class MicroFISPredictor:
    """
    "Micro-fidelity simulation" predictor
    - Uses simple statistical models (no heavy ML)
    - Runs on CPU, works offline
    - Outputs interpretable probabilities
    """
    
    def __init__(self, history_window: int = 20):
        self.history_window = history_window
        self.outcome_history: List[bool] = []  # success/failure
        self.feature_weights = {
            "trust_level": 0.4,
            "knowledge_depth": 0.3, 
            "task_complexity": -0.2,  # Negative: harder tasks = lower success
            "agent_count": 0.1,
            "resource_availability": 0.2
        }
        self.prediction_history: List[Dict] = []
    
    def predict_success_probability(
        self, 
        world_state: WorldState,
        task_features: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Predict likelihood of task success given current world state
        Returns interpretable probabilities + confidence
        """
        # Simple linear model (no training needed for bootstrap)
        score = sum(
            self.feature_weights.get(feature, 0) * value
            for feature, value in task_features.items()
        )
        
        # Add world state influence
        score += (
            0.3 * world_state.resources[ResourceType.TRUST] +
            0.2 * world_state.resources[ResourceType.KNOWLEDGE] +
            0.1 * world_state.resources[ResourceType.COMPUTE]
        )
        
        # Convert to probability (sigmoid-like, but simple)
        probability = 1 / (1 + math.exp(-score))
        
        # Estimate confidence from history consistency
        confidence = self._estimate_confidence()
        
        # Generate explanation
        key_factors = self._explain_prediction(world_state, task_features)
        
        # Store prediction for learning
        prediction_record = {
            "tick": world_state.tick,
            "probability": probability,
            "confidence": confidence,
            "features": task_features.copy(),
            "world_state": world_state.get_resource_summary()
        }
        self.prediction_history.append(prediction_record)
        
        # Keep history bounded
        if len(self.prediction_history) > self.history_window * 2:
            self.prediction_history = self.prediction_history[-self.history_window:]
        
        return {
            "success_probability": float(probability),
            "confidence": confidence,
            "key_factors": key_factors,
            "prediction_id": f"pred_{world_state.tick}"
        }
    
    def _estimate_confidence(self) -> float:
        """Higher confidence if recent predictions were consistent"""
        if len(self.outcome_history) < 5:
            return 0.5  # Low confidence with little data
        
        recent = self.outcome_history[-self.history_window:]
        # Simple consistency metric
        if len(recent) == 0:
            return 0.5
        
        success_rate = sum(recent) / len(recent)
        # Confidence higher when success rate is consistent (not 50/50)
        return 0.5 + 0.5 * abs(success_rate - 0.5)
    
    def _explain_prediction(
        self, 
        world_state: WorldState, 
        task_features: Dict[str, float]
    ) -> List[str]:
        """Return human-readable factors influencing prediction"""
        explanations = []
        
        # Trust level explanations
        trust = world_state.resources[ResourceType.TRUST]
        if trust > 0.8:
            explanations.append("✅ High trust environment")
        elif trust < 0.4:
            explanations.append("⚠️ Low trust may hinder collaboration")
        
        # Knowledge level explanations
        knowledge = world_state.resources[ResourceType.KNOWLEDGE]
        if knowledge > 0.8:
            explanations.append("🧠 Strong knowledge base")
        elif knowledge < 0.4:
            explanations.append("📚 Limited knowledge may impact success")
        
        # Task complexity explanations
        complexity = task_features.get("task_complexity", 0.5)
        if complexity > 0.7:
            explanations.append("⚠️ High complexity increases failure risk")
        elif complexity < 0.3:
            explanations.append("✅ Low complexity favors success")
        
        # Resource availability
        compute = world_state.resources[ResourceType.COMPUTE]
        if compute < 0.3:
            explanations.append("💻 Limited compute resources")
        
        return explanations if explanations else ["🎯 Baseline conditions"]
    
    def record_outcome(self, prediction_id: str, predicted: float, actual: bool):
        """Learn from real outcomes to improve future predictions"""
        self.outcome_history.append(actual)
        
        # Keep history bounded
        if len(self.outcome_history) > self.history_window * 2:
            self.outcome_history = self.outcome_history[-self.history_window:]
        
        # Simple weight adjustment based on outcome
        error = actual - predicted
        if abs(error) > 0.3:  # Significant prediction error
            # Adjust feature weights slightly (very simple learning)
            adjustment = 0.01 * error
            for feature in self.feature_weights:
                self.feature_weights[feature] += adjustment
                # Keep weights in reasonable range
                self.feature_weights[feature] = max(-1.0, min(1.0, self.feature_weights[feature]))
    
    def get_prediction_accuracy(self) -> Dict[str, float]:
        """Calculate prediction accuracy metrics"""
        if len(self.outcome_history) < 5:
            return {"accuracy": 0.5, "confidence": 0.5}
        
        # Match predictions with outcomes
        matched_count = min(len(self.prediction_history), len(self.outcome_history))
        if matched_count == 0:
            return {"accuracy": 0.5, "confidence": 0.5}
        
        correct_predictions = 0
        for i in range(matched_count):
            pred = self.prediction_history[-(i+1)]
            actual = self.outcome_history[-(i+1)]
            predicted_binary = pred["probability"] > 0.5
            if predicted_binary == actual:
                correct_predictions += 1
        
        accuracy = correct_predictions / matched_count
        confidence = self._estimate_confidence()
        
        return {
            "accuracy": accuracy,
            "confidence": confidence,
            "sample_size": matched_count
        }
    
    def get_insights(self) -> Dict[str, any]:
        """Generate insights from prediction history"""
        if not self.prediction_history:
            return {"message": "No predictions yet"}
        
        recent_probs = [p["probability"] for p in self.prediction_history[-10:]]
        avg_confidence = sum(p["confidence"] for p in self.prediction_history[-10:]) / len(self.prediction_history[-10:]) if self.prediction_history[-10:] else 0.5
        
        return {
            "recent_avg_probability": sum(recent_probs) / len(recent_probs) if recent_probs else 0.5,
            "recent_avg_confidence": avg_confidence,
            "total_predictions": len(self.prediction_history),
            "feature_importance": sorted(
                self.feature_weights.items(), 
                key=lambda x: abs(x[1]), 
                reverse=True
            )
        }
