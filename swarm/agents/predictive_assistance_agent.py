#!/usr/bin/env python3
"""
🔮 Predictive Assistance Agent
Proaktive Unterstützung basierend auf Mustern und Vorhersagen
"""

import asyncio
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import statistics


class PredictionType(Enum):
    """Arten von Vorhersagen"""
    PERFORMANCE_DEGRADATION = "performance_degradation"
    RESOURCE_EXHAUSTION = "resource_exhaustion"
    ERROR_PATTERN = "error_pattern"
    USER_BEHAVIOR = "user_behavior"
    SYSTEM_FAILURE = "system_failure"
    BOTTLENECK = "bottleneck"
    SECURITY_THREAT = "security_threat"
    MODEL_DEPRECATION = "model_deprecation"
    NEW_FREE_MODEL = "new_free_model"
    CAPABILITY_GAP = "capability_gap"


class PredictionConfidence(Enum):
    """Konfidenz-Level für Vorhersagen"""
    VERY_LOW = "very_low"  # < 20%
    LOW = "low"  # 20-40%
    MEDIUM = "medium"  # 40-60%
    HIGH = "high"  # 60-80%
    VERY_HIGH = "very_high"  # > 80%


class ActionType(Enum):
    """Aktionen basierend auf Vorhersagen"""
    PREVENTIVE = "preventive"
    OPTIMIZING = "optimizing"
    ALERTING = "alerting"
    AUTO_FIXING = "auto_fixing"
    RESOURCE_SCALING = "resource_scaling"
    MONITORING = "monitoring"
    PROVIDER_SWITCHING = "provider_switching"


@dataclass
class Prediction:
    """Vorhersage mit Metadaten"""
    prediction_id: str
    prediction_type: PredictionType
    confidence: PredictionConfidence
    timeframe: timedelta  # Wann wird es eintreten?
    impact: str  # Auswirkungen
    probability: float  # Wahrscheinlichkeit 0-1
    context: Dict[str, Any]
    suggested_actions: List[ActionType]
    created_at: datetime
    expires_at: datetime


@dataclass
class HistoricalData:
    """Historische Daten für Mustererkennung"""
    timestamp: datetime
    metrics: Dict[str, float]
    events: List[str]
    system_state: Dict[str, Any]
    user_activity: Dict[str, Any]


class PredictiveAssistanceAgent:
    """
    🔮 Predictive Assistance Agent
    
    Proaktive Unterstützung durch:
    - Mustererkennung in historischen Daten
    - Vorhersage von Systemproblemen
    - Automatische Präventionsmaßnahmen
    - Ressourcen-Optimierung
    """
    
    def __init__(self, workspace_path: Optional[Path] = None, research_agent=None):
        self.workspace_path = workspace_path or Path.cwd()
        self.historical_data: List[HistoricalData] = []
        self.active_predictions: Dict[str, Prediction] = {}
        self.prediction_history: List[Prediction] = []
        self.research_agent = research_agent  # Optional LLM Research Agent
        
        # Lade historische Daten
        self._load_historical_data()
        
        # Vorhersage-Modelle
        self.prediction_models = {
            PredictionType.PERFORMANCE_DEGRADATION: self._predict_performance_degradation,
            PredictionType.RESOURCE_EXHAUSTION: self._predict_resource_exhaustion,
            PredictionType.ERROR_PATTERN: self._predict_error_patterns,
            PredictionType.USER_BEHAVIOR: self._predict_user_behavior,
            PredictionType.SYSTEM_FAILURE: self._predict_system_failure,
            PredictionType.BOTTLENECK: self._predict_bottleneck,
            PredictionType.SECURITY_THREAT: self._predict_security_threat,
            PredictionType.MODEL_DEPRECATION: self._predict_model_deprecation,
            PredictionType.NEW_FREE_MODEL: self._predict_new_free_models,
            PredictionType.CAPABILITY_GAP: self._predict_capability_gap
        }
    
    async def collect_metrics(
        self,
        metrics: Dict[str, float],
        events: List[str],
        system_state: Dict[str, Any],
        user_activity: Dict[str, Any]
    ) -> None:
        """
        Sammelt aktuelle Metriken und speichert sie
        """
        data_point = HistoricalData(
            timestamp=datetime.now(),
            metrics=metrics,
            events=events,
            system_state=system_state,
            user_activity=user_activity
        )
        
        self.historical_data.append(data_point)
        
        # Behalte nur letzte 1000 Datenpunkte
        if len(self.historical_data) > 1000:
            self.historical_data = self.historical_data[-1000:]
        
        # Speichere periodisch
        if len(self.historical_data) % 10 == 0:
            self._save_historical_data()
    
    async def generate_predictions(self, time_horizon: timedelta = timedelta(hours=24)) -> List[Prediction]:
        """
        Generiert Vorhersagen für den angegebenen Zeithorizont
        """
        predictions = []
        
        for prediction_type, model in self.prediction_models.items():
            try:
                prediction = await model(time_horizon)
                if prediction:
                    predictions.append(prediction)
                    self.active_predictions[prediction.prediction_id] = prediction
            except Exception as e:
                print(f"⚠️ Prediction model {prediction_type.value} failed: {e}")
        
        # Speichere Vorhersagen
        self._save_predictions()
        
        return predictions
    
    async def get_prediction_status(self, prediction_id: str) -> Optional[Prediction]:
        """Gibt Status einer Vorhersage zurück"""
        return self.active_predictions.get(prediction_id)
    
    async def update_prediction(
        self,
        prediction_id: str,
        new_confidence: PredictionConfidence,
        new_probability: float
    ) -> bool:
        """
        Aktualisiert eine Vorhersage mit neuen Daten
        """
        if prediction_id not in self.active_predictions:
            return False
        
        prediction = self.active_predictions[prediction_id]
        prediction.confidence = new_confidence
        prediction.probability = new_probability
        
        # Prüfe ob Vorhersage eingetreten ist
        if new_probability > 0.9:
            await self._mark_prediction_fulfilled(prediction_id)
        
        return True
    
    async def get_predictive_insights(self) -> Dict[str, Any]:
        """
        Gibt proaktive Einblicke basierend auf Vorhersagen
        """
        insights = {
            "active_predictions": len(self.active_predictions),
            "high_risk_predictions": [
                p for p in self.active_predictions.values()
                if p.confidence in [PredictionConfidence.HIGH, PredictionConfidence.VERY_HIGH]
            ],
            "upcoming_issues": [
                {
                    "type": p.prediction_type.value,
                    "timeframe": p.timeframe.total_seconds() / 3600,  # Stunden
                    "impact": p.impact,
                    "confidence": p.confidence.value
                }
                for p in self.active_predictions.values()
                if p.timeframe.total_seconds() < 24 * 3600  # Nächste 24h
            ],
            "trend_analysis": await self._analyze_trends(),
            "recommendations": await self._generate_recommendations()
        }
        
        return insights
    
    # 🆕 PREDICTION MODELS
    
    async def _predict_performance_degradation(
        self, time_horizon: timedelta
    ) -> Optional[Prediction]:
        """Vorhersage von Performance-Degradation"""
        if len(self.historical_data) < 10:
            return None
        
        # Analysiere Performance-Trends
        recent_data = self.historical_data[-20:]
        response_times = [d.metrics.get("response_time", 0) for d in recent_data]
        
        if len(response_times) < 5:
            return None
        
        # Berechne Trend
        avg_recent = statistics.mean(response_times[-5:])
        avg_earlier = statistics.mean(response_times[-10:-5]) if len(response_times) >= 10 else avg_recent
        
        degradation_rate = (avg_recent - avg_earlier) / avg_earlier if avg_earlier > 0 else 0
        
        if degradation_rate > 0.2:  # > 20% Degradation
            confidence = PredictionConfidence.HIGH if degradation_rate > 0.5 else PredictionConfidence.MEDIUM
            probability = min(0.9, degradation_rate * 2)
            
            # Bei starker Degradation auch Provider-Switching vorschlagen
            suggested_actions = [ActionType.OPTIMIZING, ActionType.MONITORING]
            if degradation_rate > 0.5:
                suggested_actions.append(ActionType.PROVIDER_SWITCHING)
            
            return Prediction(
                prediction_id=f"perf_degrad_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                prediction_type=PredictionType.PERFORMANCE_DEGRADATION,
                confidence=confidence,
                timeframe=time_horizon,
                impact=f"Response time increased by {degradation_rate:.1%}",
                probability=probability,
                context={"current_avg": avg_recent, "previous_avg": avg_earlier},
                suggested_actions=suggested_actions,
                created_at=datetime.now(),
                expires_at=datetime.now() + time_horizon
            )
        
        return None
    
    async def _predict_resource_exhaustion(
        self, time_horizon: timedelta
    ) -> Optional[Prediction]:
        """Vorhersage von Ressourcen-Exhaustion"""
        if len(self.historical_data) < 5:
            return None
        
        # Analysiere Memory/CPU Trends
        recent_data = self.historical_data[-10:]
        memory_usage = [d.metrics.get("memory_usage", 0) for d in recent_data]
        cpu_usage = [d.metrics.get("cpu_usage", 0) for d in recent_data]
        
        if not memory_usage or not cpu_usage:
            return None
        
        avg_memory = statistics.mean(memory_usage)
        avg_cpu = statistics.mean(cpu_usage)
        
        # Vorhersage basierend auf aktuellen Werten
        if avg_memory > 0.85:  # > 85% Memory
            confidence = PredictionConfidence.VERY_HIGH if avg_memory > 0.95 else PredictionConfidence.HIGH
            probability = min(0.95, avg_memory * 1.1)
            
            return Prediction(
                prediction_id=f"mem_exhaust_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                prediction_type=PredictionType.RESOURCE_EXHAUSTION,
                confidence=confidence,
                timeframe=time_horizon * 0.5,  # Kürzerer Zeitrahmen
                impact=f"Memory usage at {avg_memory:.1%} - risk of OOM",
                probability=probability,
                context={"current_memory": avg_memory, "current_cpu": avg_cpu},
                suggested_actions=[ActionType.RESOURCE_SCALING, ActionType.ALERTING],
                created_at=datetime.now(),
                expires_at=datetime.now() + time_horizon * 0.5
            )
        
        elif avg_cpu > 0.8:  # > 80% CPU
            confidence = PredictionConfidence.HIGH
            probability = min(0.9, avg_cpu * 1.05)
            
            return Prediction(
                prediction_id=f"cpu_exhaust_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                prediction_type=PredictionType.RESOURCE_EXHAUSTION,
                confidence=confidence,
                timeframe=time_horizon * 0.3,
                impact=f"CPU usage at {avg_cpu:.1%} - performance bottleneck",
                probability=probability,
                context={"current_memory": avg_memory, "current_cpu": avg_cpu},
                suggested_actions=[ActionType.RESOURCE_SCALING, ActionType.OPTIMIZING],
                created_at=datetime.now(),
                expires_at=datetime.now() + time_horizon * 0.3
            )
        
        return None
    
    async def _predict_error_patterns(
        self, time_horizon: timedelta
    ) -> Optional[Prediction]:
        """Vorhersage von Fehler-Mustern"""
        if len(self.historical_data) < 20:
            return None
        
        # Analysiere Fehler-Muster
        recent_data = self.historical_data[-50:]
        error_counts = [len(d.events) for d in recent_data if any("error" in e.lower() for e in d.events)]
        
        if not error_counts:
            return None
        
        avg_errors = statistics.mean(error_counts)
        error_trend = "increasing" if error_counts[-1] > avg_errors else "stable"
        
        if error_trend == "increasing" and avg_errors > 2:
            confidence = PredictionConfidence.MEDIUM
            probability = min(0.8, avg_errors / 10)
            
            return Prediction(
                prediction_id=f"error_pattern_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                prediction_type=PredictionType.ERROR_PATTERN,
                confidence=confidence,
                timeframe=time_horizon,
                impact=f"Error rate increasing: {avg_errors:.1f} errors/hour",
                probability=probability,
                context={"error_trend": error_trend, "avg_errors": avg_errors},
                suggested_actions=[ActionType.PREVENTIVE, ActionType.MONITORING],
                created_at=datetime.now(),
                expires_at=datetime.now() + time_horizon
            )
        
        return None
    
    async def _predict_user_behavior(
        self, time_horizon: timedelta
    ) -> Optional[Prediction]:
        """Vorhersage von User-Verhaltensmustern"""
        if len(self.historical_data) < 10:
            return None
        
        # Analysiere User-Aktivität
        recent_data = self.historical_data[-20:]
        user_activity = [d.user_activity.get("requests", 0) for d in recent_data]
        
        if len(user_activity) < 5:
            return None
        
        # Erkenne Spitzenzeiten
        avg_activity = statistics.mean(user_activity)
        peak_activity = max(user_activity)
        
        if peak_activity > avg_activity * 2:
            confidence = PredictionConfidence.MEDIUM
            probability = 0.7
            
            return Prediction(
                prediction_id=f"user_behavior_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                prediction_type=PredictionType.USER_BEHAVIOR,
                confidence=confidence,
                timeframe=time_horizon,
                impact=f"Peak user activity detected: {peak_activity:.0f} requests vs avg {avg_activity:.0f}",
                probability=probability,
                context={"peak_activity": peak_activity, "avg_activity": avg_activity},
                suggested_actions=[ActionType.RESOURCE_SCALING, ActionType.MONITORING],
                created_at=datetime.now(),
                expires_at=datetime.now() + time_horizon
            )
        
        return None
    
    async def _predict_system_failure(
        self, time_horizon: timedelta
    ) -> Optional[Prediction]:
        """Vorhersage von System-Ausfällen"""
        # Kombiniere multiple Indikatoren
        critical_events = 0
        for data in self.historical_data[-10:]:
            for event in data.events:
                if any(keyword in event.lower() for keyword in ["crash", "failure", "timeout", "oom"]):
                    critical_events += 1
        
        if critical_events > 3:
            confidence = PredictionConfidence.HIGH
            probability = min(0.85, critical_events / 10)
            
            return Prediction(
                prediction_id=f"system_failure_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                prediction_type=PredictionType.SYSTEM_FAILURE,
                confidence=confidence,
                timeframe=time_horizon * 0.2,  # Kurzer Zeitrahmen
                impact=f"Critical events detected: {critical_events} in last 10 periods",
                probability=probability,
                context={"critical_events": critical_events},
                suggested_actions=[ActionType.ALERTING, ActionType.PREVENTIVE],
                created_at=datetime.now(),
                expires_at=datetime.now() + time_horizon * 0.2
            )
        
        return None
    
    async def _predict_bottleneck(
        self, time_horizon: timedelta
    ) -> Optional[Prediction]:
        """Vorhersage von Engpässen"""
        if len(self.historical_data) < 10:
            return None
        
        # Analysiere verschiedene Metriken auf Bottlenecks
        recent_data = self.historical_data[-20:]
        
        bottlenecks = []
        for metric in ["database_connections", "queue_length", "disk_io", "network_latency"]:
            values = [d.metrics.get(metric, 0) for d in recent_data]
            if values and max(values) > statistics.mean(values) * 1.5:
                bottlenecks.append(metric)
        
        if bottlenecks:
            confidence = PredictionConfidence.MEDIUM
            probability = 0.6
            
            return Prediction(
                prediction_id=f"bottleneck_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                prediction_type=PredictionType.BOTTLENECK,
                confidence=confidence,
                timeframe=time_horizon,
                impact=f"Bottlenecks detected: {', '.join(bottlenecks)}",
                probability=probability,
                context={"bottlenecks": bottlenecks},
                suggested_actions=[ActionType.OPTIMIZING, ActionType.RESOURCE_SCALING],
                created_at=datetime.now(),
                expires_at=datetime.now() + time_horizon
            )
        
        return None
    
    async def _predict_security_threat(
        self, time_horizon: timedelta
    ) -> Optional[Prediction]:
        """Vorhersage von Sicherheitsbedrohungen"""
        if len(self.historical_data) < 10:
            return None
        
        # Analysiere Sicherheits-Ereignisse
        recent_data = self.historical_data[-20:]
        security_events = 0
        
        for data in recent_data:
            for event in data.events:
                if any(keyword in event.lower() for keyword in ["unauthorized", "attack", "breach", "suspicious"]):
                    security_events += 1
        
        if security_events > 2:
            confidence = PredictionConfidence.HIGH
            probability = min(0.8, security_events / 10)
            
            return Prediction(
                prediction_id=f"security_threat_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                prediction_type=PredictionType.SECURITY_THREAT,
                confidence=confidence,
                timeframe=time_horizon * 0.5,
                impact=f"Security events increasing: {security_events} in last 20 periods",
                probability=probability,
                context={"security_events": security_events},
                suggested_actions=[ActionType.ALERTING, ActionType.PREVENTIVE],
                created_at=datetime.now(),
                expires_at=datetime.now() + time_horizon * 0.5
            )
        
        return None
    
    async def _predict_model_deprecation(
        self, time_horizon: timedelta
    ) -> Optional[Prediction]:
        """Vorhersage von Model-Deprecation basierend auf Research Agent"""
        if not self.research_agent:
            return None
        
        try:
            deprecated_models = self.research_agent.get_deprecated_models()
            
            if deprecated_models:
                confidence = PredictionConfidence.VERY_HIGH if len(deprecated_models) > 5 else PredictionConfidence.HIGH
                probability = 0.95
                
                model_names = [m.model_id for m in deprecated_models[:5]]
                
                return Prediction(
                    prediction_id=f"model_deprec_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    prediction_type=PredictionType.MODEL_DEPRECATION,
                    confidence=confidence,
                    timeframe=time_horizon,
                    impact=f"{len(deprecated_models)} models deprecated: {', '.join(model_names[:3])}...",
                    probability=probability,
                    context={"deprecated_count": len(deprecated_models), "models": model_names},
                    suggested_actions=[ActionType.ALERTING, ActionType.OPTIMIZING],
                    created_at=datetime.now(),
                    expires_at=datetime.now() + time_horizon
                )
        except Exception as e:
            logger.warning(f"Failed to predict model deprecation: {e}")
        
        return None
    
    async def _predict_new_free_models(
        self, time_horizon: timedelta
    ) -> Optional[Prediction]:
        """Vorhersage von neuen kostenlosen Modellen basierend auf Research Agent"""
        if not self.research_agent:
            return None
        
        try:
            free_models = self.research_agent.get_free_tier_models()
            
            if free_models:
                # Filtere auf neue Modelle (innerhalb der letzten 7 Tage)
                recent_free = [m for m in free_models if (datetime.now() - m.last_updated).days < 7]
                
                if recent_free:
                    confidence = PredictionConfidence.HIGH
                    probability = 0.9
                    
                    model_names = [m.model_id for m in recent_free[:5]]
                    
                    return Prediction(
                        prediction_id=f"new_free_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                        prediction_type=PredictionType.NEW_FREE_MODEL,
                        confidence=confidence,
                        timeframe=time_horizon,
                        impact=f"{len(recent_free)} new free models available: {', '.join(model_names[:3])}...",
                        probability=probability,
                        context={"new_free_count": len(recent_free), "models": model_names},
                        suggested_actions=[ActionType.OPTIMIZING, ActionType.MONITORING],
                        created_at=datetime.now(),
                        expires_at=datetime.now() + time_horizon
                    )
        except Exception as e:
            logger.warning(f"Failed to predict new free models: {e}")
        
        return None
    
    async def _predict_capability_gap(
        self, time_horizon: timedelta
    ) -> Optional[Prediction]:
        """Vorhersage von Capability-Gaps basierend auf Capability Manager"""
        try:
            from swarm.agents.llm_capability_manager import LLMCapabilityManager, Capability
            
            manager = LLMCapabilityManager()
            overview = manager.get_overview()
            
            # Prüfe Vision-Capability
            vision_models = overview.get("vision_models", [])
            if not vision_models:
                return None
            
            # Prüfe ob AIRLLM verfügbar
            airllm_status = overview["systems"].get("airllm", {}).get("status", "unavailable")
            
            if airllm_status == "unavailable":
                confidence = PredictionConfidence.MEDIUM
                probability = 0.7
                
                return Prediction(
                    prediction_id=f"cap_gap_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    prediction_type=PredictionType.CAPABILITY_GAP,
                    confidence=confidence,
                    timeframe=time_horizon,
                    impact="AIRLLM not available - consider installation for local 70B models (4GB GPU)",
                    probability=probability,
                    context={
                        "missing_capability": "local_70b",
                        "vision_models_available": len(vision_models),
                        "system_resources": overview["resources"]
                    },
                    suggested_actions=[ActionType.OPTIMIZING],
                    created_at=datetime.now(),
                    expires_at=datetime.now() + time_horizon
                )
        except Exception as e:
            logger.warning(f"Failed to predict capability gap: {e}")
        
        return None
    
    # 🆕 HELPER METHODS
    
    async def _analyze_trends(self) -> Dict[str, Any]:
        """Analysiert Trends in den Daten"""
        if len(self.historical_data) < 20:
            return {}
        
        recent_data = self.historical_data[-50:]
        
        trends = {}
        for metric_name in ["response_time", "memory_usage", "cpu_usage", "error_rate"]:
            values = [d.metrics.get(metric_name, 0) for d in recent_data if metric_name in d.metrics]
            if len(values) > 5:
                # Einfache Trend-Analyse
                first_half = statistics.mean(values[:len(values)//2])
                second_half = statistics.mean(values[len(values)//2:])
                trend = "increasing" if second_half > first_half * 1.1 else "stable"
                trends[metric_name] = {"trend": trend, "change": (second_half - first_half) / first_half}
        
        return trends
    
    async def _generate_recommendations(self) -> List[str]:
        """Generiert proaktive Empfehlungen"""
        recommendations = []
        
        # Basierend auf aktiven Vorhersagen
        for prediction in self.active_predictions.values():
            if prediction.confidence in [PredictionConfidence.HIGH, PredictionConfidence.VERY_HIGH]:
                if prediction.prediction_type == PredictionType.PERFORMANCE_DEGRADATION:
                    recommendations.append("Consider implementing caching and query optimization")
                elif prediction.prediction_type == PredictionType.RESOURCE_EXHAUSTION:
                    recommendations.append("Scale resources or optimize resource usage")
                elif prediction.prediction_type == PredictionType.ERROR_PATTERN:
                    recommendations.append("Review recent code changes and increase monitoring")
                elif prediction.prediction_type == PredictionType.SECURITY_THREAT:
                    recommendations.append("Enhance security monitoring and review access logs")
        
        return recommendations
    
    async def _mark_prediction_fulfilled(self, prediction_id: str) -> None:
        """Markiert eine Vorhersage als erfüllt"""
        if prediction_id in self.active_predictions:
            prediction = self.active_predictions[prediction_id]
            self.prediction_history.append(prediction)
            del self.active_predictions[prediction_id]
            
            print(f"✅ Prediction {prediction_id} fulfilled: {prediction.prediction_type.value}")
    
    def _load_historical_data(self) -> None:
        """Lädt historische Daten aus Datei"""
        data_file = self.workspace_path / "predictive_data.json"
        if data_file.exists():
            try:
                with open(data_file, "r") as f:
                    data = json.load(f)
                    for item in data.get("historical_data", []):
                        self.historical_data.append(HistoricalData(
                            timestamp=datetime.fromisoformat(item["timestamp"]),
                            metrics=item["metrics"],
                            events=item["events"],
                            system_state=item["system_state"],
                            user_activity=item["user_activity"]
                        ))
            except Exception as e:
                print(f"⚠️ Could not load historical data: {e}")
    
    def _save_historical_data(self) -> None:
        """Speichert historische Daten in Datei"""
        data_file = self.workspace_path / "predictive_data.json"
        
        data = {
            "historical_data": [
                {
                    "timestamp": d.timestamp.isoformat(),
                    "metrics": d.metrics,
                    "events": d.events,
                    "system_state": d.system_state,
                    "user_activity": d.user_activity
                }
                for d in self.historical_data
            ],
            "last_updated": datetime.now().isoformat()
        }
        
        try:
            with open(data_file, "w") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"⚠️ Could not save historical data: {e}")
    
    def _save_predictions(self) -> None:
        """Speichert aktive Vorhersagen"""
        predictions_file = self.workspace_path / "active_predictions.json"
        
        data = {
            "active_predictions": [
                {
                    "prediction_id": p.prediction_id,
                    "prediction_type": p.prediction_type.value,
                    "confidence": p.confidence.value,
                    "timeframe_hours": p.timeframe.total_seconds() / 3600,
                    "impact": p.impact,
                    "probability": p.probability,
                    "context": p.context,
                    "suggested_actions": [a.value for a in p.suggested_actions],
                    "created_at": p.created_at.isoformat(),
                    "expires_at": p.expires_at.isoformat()
                }
                for p in self.active_predictions.values()
            ],
            "last_updated": datetime.now().isoformat()
        }
        
        try:
            with open(predictions_file, "w") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"⚠️ Could not save predictions: {e}")


# ══════════════════════════════════════════════════════════
# Demo / Testing
# ══════════════════════════════════════════════════════════

async def demo_predictive_assistance():
    """Demo der Predictive Assistance Features"""
    agent = PredictiveAssistanceAgent()
    
    print("🔮 Demo 1: Performance Monitoring")
    print("=" * 50)
    
    # Simuliere Performance-Daten
    await agent.collect_metrics(
        metrics={"response_time": 250, "memory_usage": 0.7, "cpu_usage": 0.6},
        events=["api_call", "cache_hit"],
        system_state={"active_connections": 150},
        user_activity={"requests": 45}
    )
    
    # Generiere Vorhersagen
    predictions = await agent.generate_predictions(timedelta(hours=24))
    print(f"✅ Generated {len(predictions)} predictions:")
    
    for prediction in predictions:
        print(f"  - {prediction.prediction_type.value}: {prediction.impact} (confidence: {prediction.confidence.value})")
    
    print("\n" + "=" * 50 + "\n")
    
    print("🔮 Demo 2: Resource Exhaustion Prediction")
    print("=" * 50)
    
    # Simuliere hohe Last
    for i in range(5):
        await agent.collect_metrics(
            metrics={"response_time": 800 + i*100, "memory_usage": 0.9 + i*0.02, "cpu_usage": 0.85 + i*0.03},
            events=["slow_response", "memory_warning"],
            system_state={"active_connections": 300 + i*50},
            user_activity={"requests": 120 + i*20}
        )
    
    # Neue Vorhersagen
    predictions2 = await agent.generate_predictions(timedelta(hours=12))
    print(f"✅ Generated {len(predictions2)} new predictions:")
    
    for prediction in predictions2:
        print(f"  - {prediction.prediction_type.value}: {prediction.impact}")
    
    # Proaktive Einblicke
    insights = await agent.get_predictive_insights()
    print(f"\n📊 Predictive Insights:")
    print(f"  - Active predictions: {insights['active_predictions']}")
    print(f"  - High risk predictions: {len(insights['high_risk_predictions'])}")
    print(f"  - Recommendations: {len(insights['recommendations'])}")
    
    for rec in insights['recommendations'][:3]:
        print(f"    • {rec}")


if __name__ == "__main__":
    asyncio.run(demo_predictive_assistance())
