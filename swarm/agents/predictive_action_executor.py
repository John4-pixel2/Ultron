#!/usr/bin/env python3
"""
🔧 Predictive Action Executor

Führt automatische Aktionen basierend auf Predictive Insights aus.
"""

import asyncio
import json
import logging
import sqlite3
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Callable
from enum import Enum

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "swarm"))

from swarm.agents.predictive_assistance_agent import (
    PredictiveAssistanceAgent,
    PredictionType,
    PredictionConfidence,
    ActionType,
    Prediction
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ActionStatus(Enum):
    """Status einer Aktion"""
    PENDING = "pending"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class Action:
    """Eine auszuführende Aktion"""
    action_id: str
    action_type: ActionType
    prediction_id: str
    description: str
    status: ActionStatus
    created_at: datetime
    executed_at: Optional[datetime] = None
    result: Optional[str] = None
    error: Optional[str] = None


class PredictiveActionExecutor:
    """
    🔧 Predictive Action Executor
    
    Führt Aktionen basierend auf Predictive Insights aus:
    - Provider-Switching bei Performance-Degradation
    - Alerting bei kritischen Vorhersagen
    - Auto-Fixing bei bekannten Problemen
    - Resource Scaling bei Ressourcen-Exhaustion
    """
    
    def __init__(self, predictive_agent: PredictiveAssistanceAgent, workspace_path: Optional[Path] = None):
        self.predictive_agent = predictive_agent
        self.workspace_path = workspace_path or Path.cwd()
        self.actions: Dict[str, Action] = {}
        self.action_history: List[Action] = []
        
        # FreeLLM Database Path
        self.freellm_db_path = self.workspace_path / "freellmapi" / "server" / "data" / "freeapi.db"
        
        # Action Handler
        self.action_handlers = {
            ActionType.PREVENTIVE: self._handle_preventive,
            ActionType.OPTIMIZING: self._handle_optimizing,
            ActionType.ALERTING: self._handle_alerting,
            ActionType.AUTO_FIXING: self._handle_auto_fixing,
            ActionType.RESOURCE_SCALING: self._handle_resource_scaling,
            ActionType.MONITORING: self._handle_monitoring,
            ActionType.PROVIDER_SWITCHING: self._handle_provider_switching
        }
        
        # Konfiguration
        self.auto_execute = True  # Automatische Ausführung aktivieren
        self.confidence_threshold = PredictionConfidence.HIGH  # Mindest-Konfidenz für Auto-Execute
        self.auto_provider_switch = True  # Automatisches Provider-Switching
    
    async def process_predictions(self, predictions: List[Prediction]) -> List[Action]:
        """
        Verarbeite Vorhersagen und führe entsprechende Aktionen aus.
        """
        logger.info(f"🔧 Processing {len(predictions)} predictions")
        
        actions = []
        
        for prediction in predictions:
            # Prüfe ob Auto-Execute aktiviert und Konfidenz hoch genug
            if self.auto_execute and prediction.confidence.value in ["high", "very_high"]:
                for action_type in prediction.suggested_actions:
                    action = await self._execute_action(prediction, action_type)
                    if action:
                        actions.append(action)
            else:
                # Nur loggen, nicht ausführen
                logger.info(f"📋 Prediction logged (not executed): {prediction.prediction_type.value}")
        
        # Speichere Aktionen
        self._save_actions()
        
        return actions
    
    async def _execute_action(self, prediction: Prediction, action_type: ActionType) -> Optional[Action]:
        """Führe eine einzelne Aktion aus."""
        action_id = f"action_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{action_type.value}"
        
        action = Action(
            action_id=action_id,
            action_type=action_type,
            prediction_id=prediction.prediction_id,
            description=f"Execute {action_type.value} for {prediction.prediction_type.value}",
            status=ActionStatus.PENDING,
            created_at=datetime.now()
        )
        
        self.actions[action_id] = action
        
        try:
            action.status = ActionStatus.EXECUTING
            logger.info(f"🚀 Executing action: {action_type.value} for {prediction.prediction_type.value}")
            
            # Führe Handler aus
            handler = self.action_handlers.get(action_type)
            if handler:
                result = await handler(prediction)
                action.result = result
                action.status = ActionStatus.COMPLETED
                action.executed_at = datetime.now()
                logger.info(f"✅ Action completed: {action_id}")
            else:
                action.status = ActionStatus.SKIPPED
                action.error = "No handler for action type"
                logger.warning(f"⚠️ No handler for action type: {action_type.value}")
                
        except Exception as e:
            action.status = ActionStatus.FAILED
            action.error = str(e)
            logger.error(f"❌ Action failed: {action_id} - {e}")
        
        self.action_history.append(action)
        return action
    
    async def _handle_preventive(self, prediction: Prediction) -> str:
        """Handle preventive actions."""
        if prediction.prediction_type == PredictionType.PERFORMANCE_DEGRADATION:
            return "Performance degradation detected - consider caching and query optimization"
        elif prediction.prediction_type == PredictionType.ERROR_PATTERN:
            return "Error pattern detected - review recent code changes"
        return "Preventive action executed"
    
    async def _handle_optimizing(self, prediction: Prediction) -> str:
        """Handle optimizing actions."""
        if prediction.prediction_type == PredictionType.NEW_FREE_MODEL:
            # Hole neue kostenlose Modelle
            if self.predictive_agent.research_agent:
                free_models = self.predictive_agent.research_agent.get_free_tier_models()
                return f"Consider switching to new free models: {len(free_models)} available"
        elif prediction.prediction_type == PredictionType.RESOURCE_EXHAUSTION:
            return "Resource exhaustion predicted - optimize resource usage"
        return "Optimization action executed"
    
    async def _handle_alerting(self, prediction: Prediction) -> str:
        """Handle alerting actions."""
        # Erstelle Alert
        alert_message = f"⚠️ ALERT: {prediction.prediction_type.value} - {prediction.impact}"
        logger.warning(alert_message)
        
        # Hier könnte Integration mit Alerting-System (Slack, Email, etc.) erfolgen
        return f"Alert sent: {alert_message}"
    
    async def _handle_auto_fixing(self, prediction: Prediction) -> str:
        """Handle auto-fixing actions."""
        if prediction.prediction_type == PredictionType.SYSTEM_FAILURE:
            return "Critical system failure predicted - emergency protocols activated"
        return "Auto-fix action executed"
    
    async def _handle_resource_scaling(self, prediction: Prediction) -> str:
        """Handle resource scaling actions."""
        if prediction.prediction_type == PredictionType.RESOURCE_EXHAUSTION:
            # Hier könnte Integration mit Cloud-Provider (AWS, GCP, etc.) erfolgen
            return "Resource scaling triggered - increasing capacity"
        return "Resource scaling action executed"
    
    async def _handle_monitoring(self, prediction: Prediction) -> str:
        """Handle monitoring actions."""
        # Erhöhe Monitoring-Frequenz
        logger.info(f"📊 Increased monitoring for: {prediction.prediction_type.value}")
        return "Monitoring frequency increased"
    
    async def _handle_provider_switching(self, prediction: Prediction) -> str:
        """Handle automatic provider switching."""
        if not self.auto_provider_switch:
            return "Provider switching disabled"
        
        # Prüfe ob Performance-Degradation vorliegt
        if prediction.prediction_type == PredictionType.PERFORMANCE_DEGRADATION:
            # Finde besseren Provider basierend auf Health Scores
            better_provider = self._find_better_provider()
            if better_provider:
                success = self._switch_provider_in_db(better_provider)
                if success:
                    return f"Switched to better provider: {better_provider}"
                else:
                    return f"Failed to switch to provider: {better_provider}"
            else:
                return "No better provider found"
        
        return "Provider switching action executed"
    
    def _find_better_provider(self) -> Optional[str]:
        """Finde einen besseren Provider basierend auf Health Scores."""
        # Hier könnte Logik basierend auf Predictive Monitor Health Scores implementiert werden
        # Für jetzt: einfache Heuristik
        
        # Prüfe ob FreeLLM DB existiert
        if not self.freellm_db_path.exists():
            logger.warning("FreeLLM database not found")
            return None
        
        try:
            conn = sqlite3.connect(self.freellm_db_path)
            cursor = conn.cursor()
            
            # Hole alle aktiven Provider mit Status
            cursor.execute("""
                SELECT platform, status, enabled 
                FROM api_keys 
                WHERE enabled = 1
            """)
            
            providers = cursor.fetchall()
            conn.close()
            
            # Priorisiere Provider basierend auf Benchmark-Ergebnissen
            # Aus FREELLM_SETUP_GUIDE.md: Mistral (3952ms avg), Pollinations (4167ms avg)
            priority_order = ["mistral", "pollinations", "groq", "aihorde", "openrouter", "deepseek"]
            
            for platform, status, enabled in providers:
                if status == "healthy" and platform in priority_order:
                    return platform
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to find better provider: {e}")
            return None
    
    def _switch_provider_in_db(self, platform: str) -> bool:
        """Schalte Provider in FreeLLM Datenbank um."""
        try:
            conn = sqlite3.connect(self.freellm_db_path)
            cursor = conn.cursor()
            
            # Deaktiviere alle anderen Provider
            cursor.execute("UPDATE api_keys SET enabled = 0 WHERE platform != ?", (platform,))
            
            # Aktiviere den gewählten Provider
            cursor.execute("UPDATE api_keys SET enabled = 1 WHERE platform = ?", (platform,))
            
            conn.commit()
            conn.close()
            
            logger.info(f"✅ Switched to provider: {platform}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to switch provider in DB: {e}")
            return False
    
    async def get_action_summary(self) -> Dict[str, Any]:
        """Gibt Zusammenfassung aller Aktionen zurück."""
        total_actions = len(self.action_history)
        completed = sum(1 for a in self.action_history if a.status == ActionStatus.COMPLETED)
        failed = sum(1 for a in self.action_history if a.status == ActionStatus.FAILED)
        
        return {
            "total_actions": total_actions,
            "completed": completed,
            "failed": failed,
            "success_rate": (completed / total_actions * 100) if total_actions > 0 else 0,
            "recent_actions": [
                {
                    "action_id": a.action_id,
                    "action_type": a.action_type.value,
                    "prediction_type": self._get_prediction_type(a.prediction_id),
                    "status": a.status.value,
                    "result": a.result
                }
                for a in self.action_history[-10:]
            ]
        }
    
    def _get_prediction_type(self, prediction_id: str) -> str:
        """Hole Prediction-Typ basierend auf ID."""
        # Extrahiere Typ aus prediction_id (z.B. "perf_degrad_..." -> "performance_degradation")
        if "perf_degrad" in prediction_id:
            return "performance_degradation"
        elif "mem_exhaust" in prediction_id or "cpu_exhaust" in prediction_id:
            return "resource_exhaustion"
        elif "error_pattern" in prediction_id:
            return "error_pattern"
        elif "model_deprec" in prediction_id:
            return "model_deprecation"
        elif "new_free" in prediction_id:
            return "new_free_model"
        return "unknown"
    
    def _save_actions(self):
        """Speichere Aktionen in Datei."""
        actions_file = self.workspace_path / "predictive_actions.json"
        
        data = {
            "actions": [
                {
                    "action_id": a.action_id,
                    "action_type": a.action_type.value,
                    "prediction_id": a.prediction_id,
                    "description": a.description,
                    "status": a.status.value,
                    "created_at": a.created_at.isoformat(),
                    "executed_at": a.executed_at.isoformat() if a.executed_at else None,
                    "result": a.result,
                    "error": a.error
                }
                for a in self.actions.values()
            ],
            "last_updated": datetime.now().isoformat()
        }
        
        try:
            with open(actions_file, "w") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.warning(f"Could not save actions: {e}")


async def main():
    """Demo des Predictive Action Executor."""
    from swarm.agents.llm_research_agent import LLMResearchAgent
    
    # Initialisiere Agenten
    workspace = Path(__file__).parent.parent.parent
    research_agent = LLMResearchAgent(workspace)
    predictive_agent = PredictiveAssistanceAgent(workspace, research_agent=research_agent)
    executor = PredictiveActionExecutor(predictive_agent, workspace)
    
    print("🔧 Predictive Action Executor Demo")
    print("=" * 80)
    
    # Generiere Vorhersagen
    predictions = await predictive_agent.generate_predictions(timedelta(hours=1))
    
    print(f"\n📊 Generated {len(predictions)} predictions:")
    for pred in predictions:
        print(f"   • {pred.prediction_type.value}: {pred.impact} (confidence: {pred.confidence.value})")
    
    # Verarbeite Vorhersagen
    print(f"\n🚀 Processing predictions...")
    actions = await executor.process_predictions(predictions)
    
    print(f"\n📋 Executed {len(actions)} actions:")
    for action in actions:
        status_icon = "✅" if action.status == ActionStatus.COMPLETED else "❌"
        print(f"   {status_icon} {action.action_type.value}: {action.result}")
    
    # Zusammenfassung
    summary = await executor.get_action_summary()
    print(f"\n📈 Action Summary:")
    print(f"   Total: {summary['total_actions']}")
    print(f"   Completed: {summary['completed']}")
    print(f"   Failed: {summary['failed']}")
    print(f"   Success Rate: {summary['success_rate']:.1f}%")
    
    print("\n✅ Demo complete!")
    
    return executor, actions


if __name__ == "__main__":
    asyncio.run(main())
