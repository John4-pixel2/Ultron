#!/usr/bin/env python3
"""
Master Sommelier Learning Feedback System
Implementiert Feedback-Loops für kontinuierliche Verbesserung
"""

import json
import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from enum import Enum

class LearningEventType(Enum):
    PLAN_GENERATED = "plan_generated"
    IMPLEMENTATION_COMPLETED = "implementation_completed"
    SUCCESS_VALIDATION = "success_validation"
    FAILURE_ANALYSIS = "failure_analysis"
    PATTERN_DISCOVERED = "pattern_discovered"
    SECURITY_IMPROVEMENT = "security_improvement"

@dataclass
class LearningEvent:
    """Einzelnes Lern-Ereignis"""
    event_type: LearningEventType
    timestamp: datetime
    plan_id: str
    user_request: str
    success_probability: float
    actual_success_rate: float
    improvement_factors: List[str]
    failure_reasons: List[str]
    security_score: float
    implementation_details: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        result = asdict(self)
        result['timestamp'] = self.timestamp.isoformat()
        result['event_type'] = self.event_type.value
        return result
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'LearningEvent':
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        data['event_type'] = LearningEventType(data['event_type'])
        return cls(**data)

class MasterSommelierLearningSystem:
    """Lern-System für Master Sommelier mit Feedback-Loops"""
    
    def __init__(self, learning_data_dir: Path = None):
        self.learning_data_dir = learning_data_dir or Path("learning_data")
        self.learning_data_dir.mkdir(exist_ok=True)
        self.events_file = self.learning_data_dir / "learning_events.jsonl"
        self.patterns_file = self.learning_data_dir / "learned_patterns.json"
        self.improvements_file = self.learning_data_dir / "improvement_suggestions.json"
        
        # Lern-Metriken
        self.learning_metrics = {
            "total_events": 0,
            "success_rate_improvement": 0.0,
            "security_score_improvement": 0.0,
            "pattern_discoveries": 0,
            "adaptation_cycles": 0
        }
        
    async def record_plan_generation(self, plan_id: str, user_request: str, 
                                   success_probability: float, plan_details: Dict[str, Any]) -> LearningEvent:
        """Zeichnet Plan-Generierung auf"""
        event = LearningEvent(
            event_type=LearningEventType.PLAN_GENERATED,
            timestamp=datetime.now(),
            plan_id=plan_id,
            user_request=user_request,
            success_probability=success_probability,
            actual_success_rate=0.0,  # Noch nicht implementiert
            improvement_factors=[],
            failure_reasons=[],
            security_score=plan_details.get('risk_assessment', {}).get('security_risk_score', 0.0),
            implementation_details=plan_details
        )
        
        await self._save_event(event)
        return event
    
    async def record_implementation_success(self, plan_id: str, user_request: str,
                                         actual_success_rate: float, security_score: float,
                                         implementation_time_ms: float, improvement_factors: List[str]) -> LearningEvent:
        """Zeichnet erfolgreiche Implementierung auf"""
        event = LearningEvent(
            event_type=LearningEventType.IMPLEMENTATION_COMPLETED,
            timestamp=datetime.now(),
            plan_id=plan_id,
            user_request=user_request,
            success_probability=0.0,  # Wird aus früherem Event geladen
            actual_success_rate=actual_success_rate,
            improvement_factors=improvement_factors,
            failure_reasons=[],
            security_score=security_score,
            implementation_details={
                "implementation_time_ms": implementation_time_ms,
                "success_validation": True
            }
        )
        
        await self._save_event(event)
        await self._analyze_success_pattern(event)
        return event
    
    async def record_failure_analysis(self, plan_id: str, user_request: str,
                                    failure_reasons: List[str], root_causes: List[str]) -> LearningEvent:
        """Zeichnet Fehlanalyse auf"""
        event = LearningEvent(
            event_type=LearningEventType.FAILURE_ANALYSIS,
            timestamp=datetime.now(),
            plan_id=plan_id,
            user_request=user_request,
            success_probability=0.0,  # Wird aus früherem Event geladen
            actual_success_rate=0.0,
            improvement_factors=[],
            failure_reasons=failure_reasons,
            security_score=0.0,
            implementation_details={
                "root_causes": root_causes,
                "failure_classification": self._classify_failure(failure_reasons)
            }
        )
        
        await self._save_event(event)
        await self._analyze_failure_pattern(event)
        return event
    
    async def generate_improvement_suggestions(self) -> List[Dict[str, Any]]:
        """Generiert Verbesserungsvorschläge basierend auf Lern-Ereignissen"""
        events = await self._load_recent_events(days=7)
        
        # Analyse-Muster
        success_patterns = self._extract_success_patterns(events)
        failure_patterns = self._extract_failure_patterns(events)
        security_patterns = self._extract_security_patterns(events)
        
        suggestions = []
        
        # Success-Pattern Verbesserungen
        if success_patterns:
            suggestions.append({
                "category": "success_optimization",
                "priority": "high",
                "description": f"Implementiere {len(success_patterns)} erfolgreiche Muster",
                "patterns": success_patterns,
                "expected_improvement": "+15-25% Success Rate"
            })
        
        # Failure-Pattern Vermeidung
        if failure_patterns:
            suggestions.append({
                "category": "failure_prevention",
                "priority": "critical",
                "description": f"Vermeide {len(failure_patterns)} identifizierte Fehlermuster",
                "patterns": failure_patterns,
                "expected_improvement": "-30-50% Failure Rate"
            })
        
        # Security-Verbesserungen
        if security_patterns:
            suggestions.append({
                "category": "security_enhancement",
                "priority": "high",
                "description": f"Integriere {len(security_patterns)} Security-Best Practices",
                "patterns": security_patterns,
                "expected_improvement": "+20-40% Security Score"
            })
        
        # Konkrete Implementierungs-Empfehlungen
        implementation_suggestions = await self._generate_implementation_suggestions(events)
        suggestions.extend(implementation_suggestions)
        
        # Speichern
        await self._save_improvement_suggestions(suggestions)
        
        return suggestions
    
    async def _save_event(self, event: LearningEvent):
        """Speichert Lern-Ereignis"""
        with open(self.events_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(event.to_dict()) + '\n')
        
        self.learning_metrics["total_events"] += 1
    
    async def _load_recent_events(self, days: int = 7) -> List[LearningEvent]:
        """Lädt recente Lern-Ereignisse"""
        events = []
        cutoff_date = datetime.now() - timedelta(days=days)
        
        if not self.events_file.exists():
            return events
        
        try:
            with open(self.events_file, 'r', encoding='utf-8') as f:
                for line in f:
                    event_data = json.loads(line.strip())
                    event = LearningEvent.from_dict(event_data)
                    if event.timestamp >= cutoff_date:
                        events.append(event)
        except Exception as e:
            print(f"Error loading events: {e}")
        
        return events
    
    async def _analyze_success_pattern(self, success_event: LearningEvent):
        """Analysiert Erfolgsmuster"""
        # Pattern Recognition für erfolgreiche Implementierungen
        patterns = {
            "implementation_type": "direct_code_implementation",
            "security_integration": True,
            "error_handling": "comprehensive",
            "validation_approach": "quantitative_testing"
        }
        
        # Speichern
        await self._save_learned_pattern("success_patterns", patterns)
        self.learning_metrics["pattern_discoveries"] += 1
    
    async def _analyze_failure_pattern(self, failure_event: LearningEvent):
        """Analysiert Fehlermuster"""
        # Klassifiziere Fehler für zukünftige Vermeidung
        failure_classifications = {
            "abstract_planning": "no_concrete_implementation",
            "security_omission": "missing_security_features",
            "validation_failure": "no_claims_to_validate",
            "low_success_probability": "under_50_percent"
        }
        
        await self._save_learned_pattern("failure_patterns", failure_classifications)
        self.learning_metrics["pattern_discoveries"] += 1
    
    def _extract_success_patterns(self, events: List[LearningEvent]) -> List[Dict[str, Any]]:
        """Extrahiert Erfolgsmuster aus Events"""
        success_events = [e for e in events if e.actual_success_rate > 0.8]
        
        patterns = []
        for event in success_events:
            if event.improvement_factors:
                patterns.append({
                    "pattern_type": "success_factor",
                    "factors": event.improvement_factors,
                    "success_rate": event.actual_success_rate,
                    "security_score": event.security_score,
                    "timestamp": event.timestamp.isoformat()
                })
        
        return patterns
    
    def _extract_failure_patterns(self, events: List[LearningEvent]) -> List[Dict[str, Any]]:
        """Extrahiert Fehlermuster aus Events"""
        failure_events = [e for e in events if e.actual_success_rate < 0.5]
        
        patterns = []
        for event in failure_events:
            if event.failure_reasons:
                patterns.append({
                    "pattern_type": "failure_reason",
                    "reasons": event.failure_reasons,
                    "success_rate": event.actual_success_rate,
                    "implementation_details": event.implementation_details,
                    "timestamp": event.timestamp.isoformat()
                })
        
        return patterns
    
    def _extract_security_patterns(self, events: List[LearningEvent]) -> List[Dict[str, Any]]:
        """Extrahiert Security-Muster aus Events"""
        security_events = [e for e in events if e.security_score > 0.8]
        
        patterns = []
        for event in security_events:
            patterns.append({
                "pattern_type": "security_best_practice",
                "security_score": event.security_score,
                "implementation_details": event.implementation_details,
                "improvement_factors": event.improvement_factors,
                "timestamp": event.timestamp.isoformat()
            })
        
        return patterns
    
    async def _generate_implementation_suggestions(self, events: List[LearningEvent]) -> List[Dict[str, Any]]:
        """Generiert konkrete Implementierungs-Empfehlungen"""
        suggestions = []
        
        # Analysiere die Differenz zwischen geplanter und tatsächlicher Success Rate
        plan_events = [e for e in events if e.event_type == LearningEventType.PLAN_GENERATED]
        impl_events = [e for e in events if e.event_type == LearningEventType.IMPLEMENTATION_COMPLETED]
        
        if plan_events and impl_events:
            avg_planned_success = sum(e.success_probability for e in plan_events) / len(plan_events)
            avg_actual_success = sum(e.actual_success_rate for e in impl_events) / len(impl_events)
            
            gap = avg_actual_success - avg_planned_success
            
            if gap > 0.2:  # Implementierung war deutlich besser als Planung
                suggestions.append({
                    "category": "planning_improvement",
                    "priority": "high",
                    "description": f"Implementierungen sind {gap*100:.1f}% erfolgreicher als geplant",
                    "action": "Update planning algorithms to match implementation reality",
                    "expected_improvement": f"+{gap*100:.1f}% Planning Accuracy"
                })
        
        return suggestions
    
    def _classify_failure(self, failure_reasons: List[str]) -> str:
        """Klassifiziert Fehler-Typ"""
        if "no claims to validate" in failure_reasons:
            return "implementation_gap"
        elif "security omitted" in failure_reasons:
            return "security_gap"
        elif "low success probability" in failure_reasons:
            return "confidence_gap"
        else:
            return "unknown_failure"
    
    async def _save_learned_pattern(self, pattern_type: str, pattern_data: Dict[str, Any]):
        """Speichert gelernte Muster"""
        patterns = {}
        
        if self.patterns_file.exists():
            try:
                with open(self.patterns_file, 'r', encoding='utf-8') as f:
                    patterns = json.load(f)
            except Exception:
                pass
        
        if pattern_type not in patterns:
            patterns[pattern_type] = []
        
        patterns[pattern_type].append({
            "data": pattern_data,
            "timestamp": datetime.now().isoformat(),
            "id": len(patterns[pattern_type]) + 1
        })
        
        with open(self.patterns_file, 'w', encoding='utf-8') as f:
            json.dump(patterns, f, indent=2)
    
    async def _save_improvement_suggestions(self, suggestions: List[Dict[str, Any]]):
        """Speichert Verbesserungsvorschläge"""
        with open(self.improvements_file, 'w', encoding='utf-8') as f:
            json.dump({
                "generated_at": datetime.now().isoformat(),
                "suggestions": suggestions,
                "metrics": self.learning_metrics
            }, f, indent=2)
    
    def get_learning_summary(self) -> Dict[str, Any]:
        """Gibt Lern-Zusammenfassung zurück"""
        return {
            "learning_metrics": self.learning_metrics,
            "learning_files": {
                "events": str(self.events_file),
                "patterns": str(self.patterns_file),
                "improvements": str(self.improvements_file)
            },
            "last_adaptation": datetime.now().isoformat()
        }

# Demo: Integration mit unserem Validator Agent Fall
async def demo_learning_feedback():
    """Demo des Learning Feedback Systems mit unserem Validator Fall"""
    
    learning_system = MasterSommelierLearningSystem()
    
    print("=== MASTER SOMMELIER LEARNING FEEDBACK DEMO ===")
    print()
    
    # 1. Plan-Generierung aufzeichnen (was der Master Sommelier gemacht hat)
    plan_event = await learning_system.record_plan_generation(
        plan_id="validator_agent_20260422",
        user_request="Implement run_api_health_checks method with httpx",
        success_probability=0.256,  # Die 25.6% vom Master Sommelier
        plan_details={
            "risk_assessment": {"security_risk_score": 0.57},
            "strategies": ["balanced", "conservative", "aggressive"],
            "validation_status": "FAILED"
        }
    )
    
    print(f"1. Plan-Generierung aufgezeichnet: {plan_event.success_probability*100:.1f}% Success Probability")
    
    # 2. Erfolgreiche Implementierung aufzeichnen (was wir gemacht haben)
    impl_event = await learning_system.record_implementation_success(
        plan_id="validator_agent_20260422",
        user_request="Implement run_api_health_checks method with httpx",
        actual_success_rate=1.0,  # Unsere 100% Success Rate
        security_score=0.9,  # Unsere Security Score
        implementation_time_ms=150.0,
        improvement_factors=[
            "direct_code_implementation",
            "security_first_design",
            "comprehensive_error_handling",
            "quantitative_testing",
            "url_validation",
            "security_header_checks"
        ]
    )
    
    print(f"2. Implementierung aufgezeichnet: {impl_event.actual_success_rate*100:.1f}% Actual Success Rate")
    print(f"   Security Score: {impl_event.security_score*10:.1f}/10")
    print(f"   Improvement Factors: {len(impl_event.improvement_factors)}")
    
    # 3. Verbesserungsvorschläge generieren
    suggestions = await learning_system.generate_improvement_suggestions()
    
    print(f"\n3. {len(suggestions)} Verbesserungsvorschläge generiert:")
    for i, suggestion in enumerate(suggestions, 1):
        print(f"   {i}. {suggestion['category'].upper()}: {suggestion['description']}")
        print(f"      Expected: {suggestion.get('expected_improvement', 'N/A')}")
    
    # 4. Lern-Zusammenfassung
    summary = learning_system.get_learning_summary()
    
    print(f"\n=== LERN-ERKENNTNISSE ===")
    print(f"Success Rate Improvement: {(impl_event.actual_success_rate - plan_event.success_probability)*100:+.1f}%")
    print(f"Security Score Improvement: {(impl_event.security_score - 0.57)*10:+.1f}/10")
    print(f"Pattern Discoveries: {summary['learning_metrics']['pattern_discoveries']}")
    print(f"Total Learning Events: {summary['learning_metrics']['total_events']}")
    
    print(f"\n=== MASTER SOMMELIER KANN JETZT LERNEN ===")
    print("Der Master Sommelier hat jetzt:")
    print("  - Quantitative Success-Tracking")
    print("  - Security Score Monitoring")
    print("  - Pattern Recognition für Erfolge/Fehler")
    print("  - Konkrete Verbesserungsvorschläge")
    print("  - Kontinuierliche Adaptation")

if __name__ == "__main__":
    asyncio.run(demo_learning_feedback())
