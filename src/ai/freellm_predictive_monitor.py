#!/usr/bin/env python3
"""
FreeLLM Predictive Monitor

Integriert den PredictiveAssistanceAgent mit dem FreeLLM Provider Validator
für kontrolliertes Predictive Monitoring der Provider Performance.
"""

import asyncio
import json
import logging
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "swarm"))

from swarm.agents.predictive_assistance_agent import (
    PredictiveAssistanceAgent,
    PredictionType,
    PredictionConfidence,
    ActionType
)
from swarm.agents.llm_research_agent import LLMResearchAgent
from src.ai.freellm_provider_validator import (
    FreeLLMProviderValidator,
    TestResult,
    ProviderStatus
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FreeLLMPredictiveMonitor:
    """
    Kombiniert Provider Validation mit Predictive Assistance.
    
    Features:
    - Kontinuierliches Provider Monitoring
    - Vorhersage von Performance-Degradation
    - Automatische Provider-Empfehlungen
    - Proaktive Warnungen vor Ausfällen
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path(__file__).parent.parent.parent
        
        # Initialize Research Agent first
        self.research_agent = LLMResearchAgent(workspace_path)
        
        # Initialize Predictive Agent with Research Agent
        self.predictive_agent = PredictiveAssistanceAgent(workspace_path, research_agent=self.research_agent)
        
        self.validator = FreeLLMProviderValidator()
        
        # Provider-spezifische Metriken
        self.provider_metrics: Dict[str, List[Dict[str, float]]] = {}
        
        # Monitoring-Intervall
        self.monitoring_interval = timedelta(minutes=5)
        self.is_monitoring = False
    
    async def collect_provider_metrics(self, test_results: List[TestResult]) -> None:
        """
        Sammelt Provider-Metriken und speichert sie im Predictive Agent.
        """
        for result in test_results:
            provider_name = result.provider_name
            
            # Initialisiere Provider-Metriken
            if provider_name not in self.provider_metrics:
                self.provider_metrics[provider_name] = []
            
            # Extrahiere Metriken
            metrics = {
                "response_time": result.response_time_ms,
                "success": 1 if result.success else 0,
                "tokens_used": result.tokens_used or 0
            }
            
            self.provider_metrics[provider_name].append(metrics)
            
            # Behalte nur letzte 100 Messungen
            if len(self.provider_metrics[provider_name]) > 100:
                self.provider_metrics[provider_name] = self.provider_metrics[provider_name][-100:]
        
        # Übergebe an Predictive Agent
        for provider_name, metrics_list in self.provider_metrics.items():
            if metrics_list:
                latest_metrics = metrics_list[-1]
                avg_response_time = sum(m["response_time"] for m in metrics_list) / len(metrics_list)
                success_rate = sum(m["success"] for m in metrics_list) / len(metrics_list)
                
                await self.predictive_agent.collect_metrics(
                    metrics={
                        "response_time": avg_response_time,
                        "success_rate": success_rate,
                        "memory_usage": 0.5,  # Placeholder
                        "cpu_usage": 0.3  # Placeholder
                    },
                    events=["provider_test"],
                    system_state={"active_providers": len(self.provider_metrics)},
                    user_activity={"requests": len(metrics_list)}
                )
    
    async def run_validation_with_prediction(self) -> Dict[str, Any]:
        """
        Führt Provider-Validation durch und generiert Vorhersagen.
        """
        logger.info("🔬 Running Provider Validation with Prediction")
        
        # Führe Validation durch
        test_prompt = "Was ist 2+2?"
        results = await self.validator.test_all_providers_parallel(test_prompt)
        
        # Sammle Metriken
        await self.collect_provider_metrics(results)
        
        # Generiere Vorhersagen
        predictions = await self.predictive_agent.generate_predictions(
            time_horizon=timedelta(hours=1)
        )
        
        # Kombiniere Ergebnisse
        report = {
            "timestamp": datetime.now().isoformat(),
            "validation_results": [
                {
                    "provider": r.provider_name,
                    "status": r.status.value,
                    "response_time_ms": r.response_time_ms,
                    "success": r.success
                }
                for r in results
            ],
            "predictions": [
                {
                    "type": p.prediction_type.value,
                    "confidence": p.confidence.value,
                    "impact": p.impact,
                    "probability": p.probability,
                    "suggested_actions": [a.value for a in p.suggested_actions]
                }
                for p in predictions
            ],
            "predictive_insights": await self.predictive_agent.get_predictive_insights()
        }
        
        return report
    
    async def get_provider_health_score(self, provider_name: str) -> float:
        """
        Berechnet Health-Score für einen Provider (0-100).
        """
        if provider_name not in self.provider_metrics or not self.provider_metrics[provider_name]:
            return 50.0  # Neutral
        
        metrics = self.provider_metrics[provider_name][-10:]  # Letzte 10 Messungen
        
        if not metrics:
            return 50.0
        
        # Berechne Score basierend auf Response Time und Success Rate
        avg_response_time = sum(m["response_time"] for m in metrics) / len(metrics)
        success_rate = sum(m["success"] for m in metrics) / len(metrics)
        
        # Response Time Score (besser bei niedriger Zeit)
        time_score = max(0, 100 - (avg_response_time / 100))  # 100ms = 90 Punkte
        
        # Success Rate Score
        success_score = success_rate * 100
        
        # Gewichteter Durchschnitt
        health_score = (time_score * 0.4) + (success_score * 0.6)
        
        return round(health_score, 2)
    
    async def get_provider_recommendations(self) -> List[Dict[str, Any]]:
        """
        Generiert Provider-Empfehlungen basierend auf Health Scores und Vorhersagen.
        """
        recommendations = []
        
        for provider_name in self.provider_metrics.keys():
            health_score = await self.get_provider_health_score(provider_name)
            
            if health_score > 80:
                recommendations.append({
                    "provider": provider_name,
                    "action": "use",
                    "reason": f"High health score ({health_score:.0f}/100)",
                    "priority": "high"
                })
            elif health_score > 60:
                recommendations.append({
                    "provider": provider_name,
                    "action": "monitor",
                    "reason": f"Medium health score ({health_score:.0f}/100)",
                    "priority": "medium"
                })
            else:
                recommendations.append({
                    "provider": provider_name,
                    "action": "avoid",
                    "reason": f"Low health score ({health_score:.0f}/100)",
                    "priority": "low"
                })
        
        # Sortiere nach Priority
        priority_order = {"high": 0, "medium": 1, "low": 2}
        recommendations.sort(key=lambda x: priority_order[x["priority"]])
        
        return recommendations
    
    async def start_continuous_monitoring(self, duration_minutes: int = 60):
        """
        Startet kontinuierliches Monitoring für angegebene Dauer.
        """
        logger.info(f"🚀 Starting continuous monitoring for {duration_minutes} minutes")
        self.is_monitoring = True
        
        end_time = datetime.now() + timedelta(minutes=duration_minutes)
        
        while datetime.now() < end_time and self.is_monitoring:
            # Führe Validation mit Prediction durch
            report = await self.run_validation_with_prediction()
            
            # Log Ergebnisse
            logger.info(f"📊 Health Scores:")
            for provider in self.provider_metrics.keys():
                score = await self.get_provider_health_score(provider)
                logger.info(f"   {provider}: {score:.0f}/100")
            
            # Prüfe auf kritische Vorhersagen
            insights = report["predictive_insights"]
            if insights["high_risk_predictions"]:
                logger.warning(f"⚠️ High risk predictions: {len(insights['high_risk_predictions'])}")
                for pred in insights["high_risk_predictions"]:
                    logger.warning(f"   - {pred['type']}: {pred['impact']}")
            
            # Warte bis zum nächsten Intervall
            await asyncio.sleep(self.monitoring_interval.total_seconds())
        
        self.is_monitoring = False
        logger.info("✅ Continuous monitoring stopped")
    
    def stop_monitoring(self):
        """Stoppt kontinuierliches Monitoring."""
        self.is_monitoring = False
        logger.info("🛑 Monitoring stopped")
    
    async def get_comprehensive_report(self) -> Dict[str, Any]:
        """
        Generiert umfassenden Bericht mit Validation, Vorhersagen und Empfehlungen.
        """
        # Führe Validation durch
        report = await self.run_validation_with_prediction()
        
        # Health Scores
        health_scores = {}
        for provider_name in self.provider_metrics.keys():
            health_scores[provider_name] = await self.get_provider_health_score(provider_name)
        
        # Empfehlungen
        recommendations = await self.get_provider_recommendations()
        
        # Kombiniere alles
        comprehensive_report = {
            **report,
            "health_scores": health_scores,
            "provider_recommendations": recommendations,
            "monitoring_status": "active" if self.is_monitoring else "inactive"
        }
        
        return comprehensive_report
    
    def save_report(self, report: Dict[str, Any], output_path: Optional[Path] = None):
        """Speichere den umfassenden Bericht."""
        if output_path is None:
            output_path = self.workspace_path / "data" / "freellm_predictive_report.json"
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Konvertiere Prediction-Objekte zu Dictionaries
        if "predictive_insights" in report:
            insights = report["predictive_insights"]
            if "high_risk_predictions" in insights:
                insights["high_risk_predictions"] = [
                    {
                        "type": p.prediction_type.value,
                        "confidence": p.confidence.value,
                        "impact": p.impact,
                        "probability": p.probability
                    }
                    for p in insights["high_risk_predictions"]
                ]
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"💾 Comprehensive report saved to {output_path}")


async def main():
    """Demo der Predictive Monitor Integration."""
    monitor = FreeLLMPredictiveMonitor()
    
    print("🔬 FreeLLM Predictive Monitor Demo")
    print("=" * 80)
    
    # Führe umfassenden Bericht durch
    report = await monitor.get_comprehensive_report()
    
    print("\n📊 PROVIDER HEALTH SCORES")
    print("-" * 80)
    for provider, score in report["health_scores"].items():
        status = "✅" if score > 80 else "⚠️" if score > 60 else "❌"
        print(f"{status} {provider}: {score:.0f}/100")
    
    print("\n💡 PROVIDER RECOMMENDATIONS")
    print("-" * 80)
    for rec in report["provider_recommendations"]:
        icon = "🎯" if rec["priority"] == "high" else "👀" if rec["priority"] == "medium" else "⏭️"
        print(f"{icon} {rec['provider']}: {rec['action']} - {rec['reason']}")
    
    print("\n🔮 PREDICTIONS")
    print("-" * 80)
    for pred in report["predictions"]:
        print(f"• {pred['type']}: {pred['impact']} (confidence: {pred['confidence']})")
    
    print("\n💾 Saving report...")
    monitor.save_report(report)
    
    print("\n✅ Demo complete!")
    
    return monitor, report


if __name__ == "__main__":
    asyncio.run(main())
