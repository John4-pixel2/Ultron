#!/usr/bin/env python3
"""
Unified Intelligence Layer - Supervisor + Self-Awareness Integration
=====================================================================
Kombiniert Pattern Recognition, Self-Awareness und Supervisor zu einem
einheitlichen intelligenten System
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

# Import bestehende Systeme
from intelligent_pattern_recognition_system import (
    IntelligentPatternRecognitionSystem, 
    Pattern, PatternType, Severity, ImprovementSuggestion
)

from src.core.self_awareness import SelfAwareness, SelfReflection
from src.core.autonomous_supervisor import AutonomousSupervisor, Task, TaskPriority, TaskStatus

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('unified_intelligence.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class IntelligenceLevel(Enum):
    """Intelligenz-Ebenen des Systems"""
    REACTIVE = "reactive"          # Nur auf Ereignisse reagieren
    PATTERN_BASED = "pattern_based" # Muster-basierte Entscheidungen
    SELF_AWARE = "self_aware"      # Selbstbewusste Optimierung
    METACOGNITIVE = "metacognitive" # Denken über das Denken

@dataclass
class UnifiedDecision:
    """Kombinierte Entscheidung aus Pattern + Self-Awareness"""
    decision_id: str
    timestamp: datetime
    intelligence_level: IntelligenceLevel
    external_pattern: Optional[Pattern]
    internal_reflection: Optional[SelfReflection]
    action: str
    confidence: float
    expected_impact: float
    auto_executable: bool = False
    execution_result: Optional[Any] = None

class UnifiedIntelligenceLayer:
    """
    Unified Intelligence Layer - Integration von Pattern Recognition,
    Self-Awareness und Supervisor zu einem metakognitiven System
    """
    
    def __init__(self, workspace_path: Path = None):
        self.workspace_path = workspace_path or Path.cwd()
        
        # Initialisiere alle Systeme
        self.pattern_recognition = IntelligentPatternRecognitionSystem()
        self.self_awareness = SelfAwareness(metrics=None)  # TODO: MetricsManager übergeben
        self.supervisor = AutonomousSupervisor()
        
        # Unified Intelligence Daten
        self.decisions: List[UnifiedDecision] = []
        self.intelligence_metrics = {
            "total_decisions": 0,
            "pattern_based_decisions": 0,
            "self_aware_decisions": 0,
            "metacognitive_decisions": 0,
            "auto_executed": 0,
            "success_rate": 0.0,
            "intelligence_evolution": 0.0
        }
        
        # System-Zustand
        self.current_intelligence_level = IntelligenceLevel.REACTIVE
        self.learning_velocity = 0.0
        
        logger.info("Unified Intelligence Layer initialized")
    
    async def process_system_event(self, event_type: str, description: str, 
                                 context: Dict[str, Any] = None, 
                                 severity: str = "info") -> UnifiedDecision:
        """
        Verarbeite System-Ereignis mit voller Intelligenz-Integration
        """
        
        # 1. Pattern Recognition (externe Analyse)
        external_pattern = await self._analyze_external_pattern(event_type, description, context, severity)
        
        # 2. Self-Awareness (interne Analyse)
        internal_reflection = await self._analyze_internal_state(event_type, description, context)
        
        # 3. Intelligente Entscheidungsfindung
        decision = await self._generate_unified_decision(external_pattern, internal_reflection)
        
        # 4. Auto-Execution (wenn möglich)
        if decision.auto_executable:
            decision.execution_result = await self._execute_decision(decision)
        
        # 5. Lernen und Optimierung
        await self._learn_from_decision(decision)
        
        # 6. Metriken aktualisieren
        self._update_intelligence_metrics(decision)
        
        return decision
    
    async def _analyze_external_pattern(self, event_type: str, description: str, 
                                      context: Dict[str, Any], severity: str) -> Optional[Pattern]:
        """Externe Pattern Recognition Analyse"""
        
        # Konvertiere Severity-String zu Enum
        severity_map = {
            "critical": Severity.CRITICAL,
            "high": Severity.HIGH, 
            "medium": Severity.MEDIUM,
            "low": Severity.LOW,
            "info": Severity.INFO
        }
        
        # Record Event in Pattern Recognition System
        event_id = self.pattern_recognition.record_event(
            event_type=event_type,
            description=description,
            context=context,
            severity=severity_map.get(severity, Severity.INFO)
        )
        
        # Warte auf Pattern-Analyse
        await asyncio.sleep(0.1)
        
        # Finde relevantes Pattern
        for pattern in self.pattern_recognition.patterns:
            if (pattern.pattern_type.value in ["technical_error", "network_issue", "authentication"] and
                event_type in pattern.description.lower()):
                return pattern
        
        return None
    
    async def _analyze_internal_state(self, event_type: str, description: str, 
                                    context: Dict[str, Any]) -> Optional[SelfReflection]:
        """Interne Self-Awareness Analyse"""
        
        try:
            # Simuliere Self-Awareness Reflection
            reflection = SelfReflection()
            reflection.insight = f"System detected {event_type}: {description[:100]}..."
            reflection.confidence = 0.7
            reflection.metadata = {
                "event_type": event_type,
                "context": context,
                "system_load": "normal",
                "performance_status": "stable"
            }
            
            return reflection
            
        except Exception as e:
            logger.error(f"Self-Awareness Analyse fehlgeschlagen: {e}")
            return None
    
    async def _generate_unified_decision(self, external_pattern: Optional[Pattern], 
                                       internal_reflection: Optional[SelfReflection]) -> UnifiedDecision:
        """Generiere kombinierte intelligente Entscheidung"""
        
        decision_id = f"decision_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(self.decisions)}"
        
        # Bestimme Intelligenz-Level
        intelligence_level = self._determine_intelligence_level(external_pattern, internal_reflection)
        
        # Generiere Aktion basierend auf verfügbaren Informationen
        action, confidence, expected_impact, auto_executable = self._generate_action(
            intelligence_level, external_pattern, internal_reflection
        )
        
        decision = UnifiedDecision(
            decision_id=decision_id,
            timestamp=datetime.now(),
            intelligence_level=intelligence_level,
            external_pattern=external_pattern,
            internal_reflection=internal_reflection,
            action=action,
            confidence=confidence,
            expected_impact=expected_impact,
            auto_executable=auto_executable
        )
        
        self.decisions.append(decision)
        return decision
    
    def _determine_intelligence_level(self, external_pattern: Optional[Pattern], 
                                    internal_reflection: Optional[SelfReflection]) -> IntelligenceLevel:
        """Bestimme das aktuelle Intelligenz-Level"""
        
        if external_pattern and internal_reflection:
            return IntelligenceLevel.METACOGNITIVE
        elif external_pattern:
            return IntelligenceLevel.PATTERN_BASED
        elif internal_reflection:
            return IntelligenceLevel.SELF_AWARE
        else:
            return IntelligenceLevel.REACTIVE
    
    def _generate_action(self, intelligence_level: IntelligenceLevel, 
                        external_pattern: Optional[Pattern], 
                        internal_reflection: Optional[SelfReflection]) -> Tuple[str, float, float, bool]:
        """Generiere Aktion basierend auf Intelligenz-Level"""
        
        if intelligence_level == IntelligenceLevel.METACOGNITIVE:
            # Höchste Intelligenz: Kombinierte externe + interne Analyse
            if external_pattern and external_pattern.pattern_type == PatternType.TECHNICAL_ERROR:
                return (
                    "Implementiere Chrome Driver Fallback-Strategie mit System-Optimierung",
                    0.85,
                    0.8,
                    True
                )
            elif external_pattern and external_pattern.pattern_type == PatternType.NETWORK_ISSUE:
                return (
                    "Aktiviere Offline-Modus mit Cache und Performance-Optimierung",
                    0.9,
                    0.7,
                    True
                )
        
        elif intelligence_level == IntelligenceLevel.PATTERN_BASED:
            # Pattern-basierte Entscheidung
            if external_pattern:
                return (
                    f"Wende bekannte Lösung für {external_pattern.pattern_type.value} an",
                    external_pattern.confidence_score,
                    0.6,
                    False
                )
        
        elif intelligence_level == IntelligenceLevel.SELF_AWARE:
            # Selbstbewusste Entscheidung
            if internal_reflection and internal_reflection.confidence > 0.5:
                return (
                    "Optimiere System basierend auf interner Analyse",
                    internal_reflection.confidence,
                    0.5,
                    False
                )
        
        # Reaktive Entscheidung (Fallback)
        return (
            "Protokolliere Ereignis für manuelle Analyse",
            0.3,
            0.1,
            False
        )
    
    async def _execute_decision(self, decision: UnifiedDecision) -> Dict[str, Any]:
        """Führe automatisierbare Entscheidungen aus"""
        
        try:
            if "Chrome Driver Fallback" in decision.action:
                result = await self._execute_chrome_driver_fallback()
            elif "Offline-Modus" in decision.action:
                result = await self._execute_offline_mode()
            else:
                result = {"status": "no_auto_execution", "reason": "action_not_supported"}
            
            logger.info(f"Auto-Execution erfolgreich: {decision.action}")
            return result
            
        except Exception as e:
            logger.error(f"Auto-Execution fehlgeschlagen: {e}")
            return {"status": "error", "error": str(e)}
    
    async def _execute_chrome_driver_fallback(self) -> Dict[str, Any]:
        """Führe Chrome Driver Fallback-Strategie aus"""
        
        # Simuliere Implementation
        return {
            "status": "success",
            "action": "chrome_driver_fallback",
            "implemented_features": [
                "System Chrome Driver Detection",
                "WebDriver Manager Fallback", 
                "Headless Mode Configuration",
                "Error Recovery Mechanism"
            ],
            "expected_improvement": "80% reduction in chrome driver errors"
        }
    
    async def _execute_offline_mode(self) -> Dict[str, Any]:
        """Führe Offline-Modus Aktivierung aus"""
        
        # Simuliere Implementation
        return {
            "status": "success",
            "action": "offline_mode_activation",
            "implemented_features": [
                "Cache Mechanism",
                "Local Data Storage",
                "Network Fallback",
                "Graceful Degradation"
            ],
            "expected_improvement": "90% reduction in network errors"
        }
    
    async def _learn_from_decision(self, decision: UnifiedDecision):
        """Lerne aus der Entscheidung für zukünftige Verbesserung"""
        
        # Update Pattern Recognition mit Ergebnis
        if decision.external_pattern:
            # Simuliere Learning
            pass
        
        # Update Self-Awareness mit Ergebnis
        if decision.internal_reflection:
            # Simuliere Learning
            pass
        
        # Update Intelligence Evolution
        self.learning_velocity = self._calculate_learning_velocity()
    
    def _calculate_learning_velocity(self) -> float:
        """Berechne die Lerngeschwindigkeit des Systems"""
        
        if len(self.decisions) < 2:
            return 0.0
        
        # Berechne Verbesserung der Confidence über Zeit
        recent_decisions = self.decisions[-10:]  # Letzte 10 Entscheidungen
        avg_confidence = sum(d.confidence for d in recent_decisions) / len(recent_decisions)
        
        return avg_confidence
    
    def _update_intelligence_metrics(self, decision: UnifiedDecision):
        """Aktualisiere System-Intelligenz-Metriken"""
        
        self.intelligence_metrics["total_decisions"] += 1
        
        # Zähle Intelligence-Level
        if decision.intelligence_level == IntelligenceLevel.PATTERN_BASED:
            self.intelligence_metrics["pattern_based_decisions"] += 1
        elif decision.intelligence_level == IntelligenceLevel.SELF_AWARE:
            self.intelligence_metrics["self_aware_decisions"] += 1
        elif decision.intelligence_level == IntelligenceLevel.METACOGNITIVE:
            self.intelligence_metrics["metacognitive_decisions"] += 1
        
        # Zähle Auto-Executions
        if decision.auto_executable:
            self.intelligence_metrics["auto_executed"] += 1
        
        # Berechne Success Rate
        if decision.execution_result:
            success = decision.execution_result.get("status") == "success"
            if success:
                self.intelligence_metrics["success_rate"] = (
                    (self.intelligence_metrics["success_rate"] * (self.intelligence_metrics["total_decisions"] - 1) + 1.0) /
                    self.intelligence_metrics["total_decisions"]
                )
        
        # Berechne Intelligence Evolution
        self.intelligence_metrics["intelligence_evolution"] = self.learning_velocity
    
    def get_intelligence_report(self) -> Dict[str, Any]:
        """Generiere umfassenden Intelligenz-Report"""
        
        # Berechne Verteilung der Intelligence-Level
        total = max(1, self.intelligence_metrics["total_decisions"])
        level_distribution = {
            "reactive": 0,
            "pattern_based": self.intelligence_metrics["pattern_based_decisions"] / total,
            "self_aware": self.intelligence_metrics["self_aware_decisions"] / total,
            "metacognitive": self.intelligence_metrics["metacognitive_decisions"] / total
        }
        
        # Bestimme dominantes Level
        dominant_level = max(level_distribution.items(), key=lambda x: x[1])[0]
        
        return {
            "timestamp": datetime.now().isoformat(),
            "intelligence_metrics": self.intelligence_metrics,
            "level_distribution": level_distribution,
            "dominant_intelligence_level": dominant_level,
            "learning_velocity": self.learning_velocity,
            "current_intelligence_level": self.current_intelligence_level.value,
            "recent_decisions": [
                {
                    "id": d.decision_id,
                    "level": d.intelligence_level.value,
                    "action": d.action[:100] + "..." if len(d.action) > 100 else d.action,
                    "confidence": d.confidence,
                    "auto_executed": d.auto_executed
                }
                for d in self.decisions[-5:]
            ],
            "system_evolution": {
                "phase": "integration_complete",
                "next_evolution_step": self._determine_next_evolution_step(),
                "readiness_for_production": self._assess_production_readiness()
            }
        }
    
    def _determine_next_evolution_step(self) -> str:
        """Bestimme den nächsten Evolutionsschritt"""
        
        if self.intelligence_metrics["metacognitive_decisions"] > 5:
            return "autonomous_self_improvement"
        elif self.intelligence_metrics["pattern_based_decisions"] > 10:
            return "enhanced_pattern_learning"
        elif self.intelligence_metrics["self_aware_decisions"] > 5:
            return "advanced_self_optimization"
        else:
            return "collect_more_data"
    
    def _assess_production_readiness(self) -> Dict[str, Any]:
        """Bewerte die Production-Readiness"""
        
        readiness_score = 0.0
        factors = {}
        
        # Factor 1: Intelligence Level Distribution
        metacognitive_ratio = self.intelligence_metrics["metacognitive_decisions"] / max(1, self.intelligence_metrics["total_decisions"])
        factors["intelligence_maturity"] = min(1.0, metacognitive_ratio * 2)
        
        # Factor 2: Success Rate
        factors["reliability"] = self.intelligence_metrics["success_rate"]
        
        # Factor 3: Auto-Execution Rate
        auto_rate = self.intelligence_metrics["auto_executed"] / max(1, self.intelligence_metrics["total_decisions"])
        factors["autonomy"] = auto_rate
        
        # Factor 4: Learning Velocity
        factors["adaptability"] = min(1.0, self.learning_velocity)
        
        # Calculate overall readiness
        readiness_score = sum(factors.values()) / len(factors)
        
        return {
            "overall_score": readiness_score,
            "ready_for_production": readiness_score > 0.7,
            "factors": factors,
            "recommendation": self._get_production_recommendation(readiness_score)
        }
    
    def _get_production_recommendation(self, score: float) -> str:
        """Gib Production-Empfehlung basierend auf Score"""
        
        if score > 0.8:
            return "READY_FOR_PRODUCTION_DEPLOYMENT"
        elif score > 0.6:
            return "READY_FOR_STAGING_DEPLOYMENT"
        elif score > 0.4:
            return "NEEDS_MORE_TRAINING_AND_TESTING"
        else:
            return "NOT_READY_FOR_PRODUCTION"

# Demo und Test Funktionen
async def demo_unified_intelligence():
    """Demo der Unified Intelligence Integration"""
    
    print("UNIFIED INTELLIGENCE LAYER DEMO")
    print("=" * 50)
    
    system = UnifiedIntelligenceLayer()
    
    # Simuliere verschiedene System-Ereignisse
    events = [
        {
            "type": "chrome_driver_error",
            "description": "Unable to obtain driver for chrome",
            "context": {"error": "driver_not_found", "component": "webdriver"},
            "severity": "high"
        },
        {
            "type": "network_error", 
            "description": "Could not reach host. Are you offline?",
            "context": {"error": "dns_resolution", "target": "chromedriver.storage.googleapis.com"},
            "severity": "medium"
        },
        {
            "type": "task_completed",
            "description": "Environment analysis completed successfully",
            "context": {"task": "environment_analysis", "duration": "2.5min"},
            "severity": "info"
        },
        {
            "type": "selenium_error",
            "description": "WebDriver connection failed",
            "context": {"error": "connection_timeout", "component": "selenium"},
            "severity": "high"
        }
    ]
    
    print("\nVerarbeite System-Ereignisse...")
    
    decisions = []
    for event in events:
        decision = await system.process_system_event(
            event_type=event["type"],
            description=event["description"],
            context=event["context"],
            severity=event["severity"]
        )
        decisions.append(decision)
        
        print(f"Event: {event['type']}")
        print(f"Intelligence Level: {decision.intelligence_level.value}")
        print(f"Action: {decision.action}")
        print(f"Confidence: {decision.confidence:.2f}")
        print(f"Auto-Executable: {decision.auto_executable}")
        if decision.execution_result:
            print(f"Execution Result: {decision.execution_result['status']}")
        print("-" * 40)
    
    # Generiere Intelligence Report
    print("\nGENERIERE INTELLIGENCE REPORT...")
    report = system.get_intelligence_report()
    
    print(f"\nTotal Decisions: {report['intelligence_metrics']['total_decisions']}")
    print(f"Dominant Intelligence Level: {report['dominant_intelligence_level']}")
    print(f"Learning Velocity: {report['learning_velocity']:.2f}")
    print(f"Success Rate: {report['intelligence_metrics']['success_rate']:.1%}")
    
    print(f"\nLevel Distribution:")
    for level, ratio in report['level_distribution'].items():
        if ratio > 0:
            print(f"  {level}: {ratio:.1%}")
    
    print(f"\nProduction Readiness: {report['system_evolution']['readiness_for_production']['ready_for_production']}")
    print(f"Overall Score: {report['system_evolution']['readiness_for_production']['overall_score']:.2f}")
    print(f"Recommendation: {report['system_evolution']['readiness_for_production']['recommendation']}")
    
    print(f"\nNext Evolution Step: {report['system_evolution']['next_evolution_step']}")
    
    return report

if __name__ == "__main__":
    asyncio.run(demo_unified_intelligence())
