#!/usr/bin/env python3
"""
🍷 Master Sommelier Question Template System
RAG-aktiviertes Question-Template für strategische Vorbereitung
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
import sys
sys.path.insert(0, str(PROJECT_ROOT))

from src.tools.rag_interface import SommelierRAGInterface

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class QuestionContext:
    """Kontext für Master Sommelier Fragen"""
    rag_context: str
    objective: str
    agent_list: List[str]
    risk_assessment: Dict[str, Any]
    priority: str = "medium"
    validation_required: bool = True
    min_trust_score: float = 0.8


@dataclass
class ValidationResult:
    """Ergebnis der Question-Validation"""
    is_valid: bool
    trust_score: float
    confidence: float
    recommendations: List[str]
    enhanced_question: str


class MasterSommelierQuestionTemplate:
    """
    RAG-aktiviertes Question-Template System
    Erweitert Fragen mit Kontext und validiert vor der Ausführung
    """
    
    def __init__(self, rag_interface: Optional[SommelierRAGInterface] = None):
        self.rag_interface = rag_interface
        self.question_history: List[Dict] = []
        logger.info("🍷 Master Sommelier Question Template initialized")
        
    def _load_rag_context(self, objective: str, sources: List[str] = None) -> str:
        """
        Lädt RAG-Kontext für das Objective
        
        Args:
            objective: Das ursprüngliche Objective
            sources: Optionale Quellen für RAG-Suche
            
        Returns:
            RAG-Kontext als String
        """
        if not self.rag_interface:
            return "Kein RAG-Kontext verfügbar"
        
        try:
            if sources is None:
                sources = ['domain_facts', 'knowledge_base', 'project_context']
            
            retrieval_result = self.rag_interface.retrieve_knowledge(
                query=objective,
                sources=sources,
                limit=5,
                similarity_threshold=0.75
            )
            
            if retrieval_result.retrieved_knowledge:
                context_items = [
                    f"- {item.content[:150]}..." 
                    for item in retrieval_result.retrieved_knowledge[:3]
                ]
                return "\n".join(context_items)
            else:
                return "Kein relevanter RAG-Kontext gefunden"
                
        except Exception as e:
            logger.warning(f"⚠️ RAG Kontext-Ladung fehlgeschlagen: {e}")
            return "RAG-Kontext-Ladung fehlgeschlagen"
    
    def _assess_risks(self, objective: str) -> Dict[str, Any]:
        """
        Einfache Risiko-Assessment für das Objective
        
        Args:
            objective: Das zu bewertende Objective
            
        Returns:
            Risiko-Assessment Dictionary
        """
        risk_patterns = {
            "complex_objective": len(objective) > 200,
            "ambiguous_scope": any(word in objective.lower() for word in ["etc", "various", "some"]),
            "tight_deadline": any(word in objective.lower() for word in ["urgent", "asap", "quickly"]),
            "unknown_technology": any(word in objective.lower() for word in ["integrate", "new framework"])
        }
        
        risk_level = "high" if sum(risk_patterns.values()) >= 2 else "medium" if sum(risk_patterns.values()) == 1 else "low"
        
        return {
            "risk_level": risk_level,
            "patterns": risk_patterns,
            "recommendation": self._get_risk_recommendation(risk_level)
        }
    
    def _get_risk_recommendation(self, risk_level: str) -> str:
        """Gibt Empfehlung basierend auf Risiko-Level"""
        recommendations = {
            "high": "Aufgabe in kleinere Sub-Tasks aufteilen und Research-Phase hinzufügen",
            "medium": "Klare Deliverables definieren und Timeline prüfen",
            "low": "Direkte Ausführung möglich"
        }
        return recommendations.get(risk_level, "Unbekanntes Risiko-Level")
    
    def _select_agents(self, objective: str) -> List[str]:
        """
        Wählt passende Agenten basierend auf dem Objective
        
        Args:
            objective: Das zu analysierende Objective
            
        Returns:
            Liste von Agent-Namen
        """
        objective_lower = objective.lower()
        
        # Agent-Selection Logic
        agents = []
        
        if any(word in objective_lower for word in ["analyse", "research", "untersuche", "studiere"]):
            agents.append("ContextualRetrieverAgent")
        
        if any(word in objective_lower for word in ["plan", "design", "architektur", "strategie"]):
            agents.append("ArchitectAgent")
        
        if any(word in objective_lower for word in ["code", "implement", "entwickeln", "baue"]):
            agents.append("CodeAuditorAgent")
        
        if any(word in objective_lower for word in ["test", "validiere", "prüfe"]):
            agents.append("TruthValidatorAgent")
        
        if any(word in objective_lower for word in ["shadow", "sommelier", "liora", "qualität"]):
            agents.append("ShadowSommelierAgent")
        
        # Default: Alle Core-Agenten
        if not agents:
            agents = ["ContextualRetrieverAgent", "ArchitectAgent", "CodeAuditorAgent"]
        
        return agents
    
    def craft_enhanced_question(self, objective: str, **kwargs) -> str:
        """
        Erstellt eine RAG-aktivierte, erweiterte Frage
        
        Args:
            objective: Das ursprüngliche Objective
            **kwargs: Optionale Parameter (priority, validation_required, etc.)
            
        Returns:
            Erweiterte Frage mit Kontext
        """
        # RAG-Kontext laden
        rag_context = self._load_rag_context(objective)
        
        # Risiko-Assessment
        risk_assessment = self._assess_risks(objective)
        
        # Agent-Selection
        agent_list = self._select_agents(objective)
        
        # Question Context erstellen
        context = QuestionContext(
            rag_context=rag_context,
            objective=objective,
            agent_list=agent_list,
            risk_assessment=risk_assessment,
            priority=kwargs.get("priority", "medium"),
            validation_required=kwargs.get("validation_required", True),
            min_trust_score=kwargs.get("min_trust_score", 0.8)
        )
        
        # Enhanced Question Template
        enhanced_question = f"""
**🍷 Master Sommelier Enhanced Question**

**Original Objective:**
{objective}

**RAG-Kontext:**
{rag_context}

**Risiko-Assessment:**
- Level: {risk_assessment['risk_level']}
- Empfehlung: {risk_assessment['recommendation']}

**Beteiligte Agenten:**
{', '.join(agent_list)}

**Priority:** {context.priority}
**Validation Required:** {context.validation_required}
**Min Trust Score:** {context.min_trust_score}

**Aufgabe:**
Bitte analysiere das Objective unter Berücksichtigung des RAG-Kontextes und der Risiko-Empfehlung.
Koordiniere die angegebenen Agenten für eine effiziente Ausführung.
Berücksichtige die Priority und Validation-Requirements.

**Erwartete Ausgabe:**
1. Detaillierte Analyse
2. Konkrete Ausführungsschritte
3. Agent-Koordination-Plan
4. Risk-Mitigation-Maßnahmen
"""
        
        # In History speichern
        self.question_history.append({
            "timestamp": datetime.now().isoformat(),
            "objective": objective,
            "enhanced_question": enhanced_question,
            "context": context
        })
        
        logger.info(f"✅ Enhanced question crafted for: {objective[:50]}...")
        return enhanced_question
    
    def validate_question(self, question: str) -> ValidationResult:
        """
        Validiert eine Frage vor der Ausführung
        
        Args:
            question: Die zu validierende Frage
            
        Returns:
            ValidationResult mit Trust Score und Empfehlungen
        """
        # Einfache Validation-Logik
        confidence = 0.8
        
        # Länge-Check
        if len(question) < 50:
            confidence -= 0.2
            recommendations = ["Frage zu kurz - mehr Details benötigt"]
        elif len(question) > 2000:
            confidence -= 0.1
            recommendations = ["Frage sehr lang - könnte präziser sein"]
        else:
            recommendations = ["Frage-Länge angemessen"]
        
        # Kontext-Check
        if "RAG-Kontext" in question or "Kontext" in question:
            confidence += 0.1
            recommendations.append("Kontext vorhanden - gut")
        else:
            recommendations.append("Kein expliziter Kontext - könnte verbessert werden")
        
        # Risiko-Check
        if "Risiko" in question or "Risk" in question:
            confidence += 0.1
            recommendations.append("Risiko-Berücksichtigung vorhanden - gut")
        
        # Agent-Check
        if "Agent" in question:
            confidence += 0.1
            recommendations.append("Agent-Koordination berücksichtigt - gut")
        
        # Trust Score berechnen
        trust_score = min(1.0, max(0.0, confidence))
        
        is_valid = trust_score >= 0.7
        
        return ValidationResult(
            is_valid=is_valid,
            trust_score=trust_score,
            confidence=confidence,
            recommendations=recommendations,
            enhanced_question=question
        )
    
    def get_question_history(self, limit: int = 10) -> List[Dict]:
        """
        Gibt die Frage-Historie zurück
        
        Args:
            limit: Maximale Anzahl an Einträgen
            
        Returns:
            Liste von Frage-Historie-Einträgen
        """
        return self.question_history[-limit:]


# Convenience Functions
def create_enhanced_question(objective: str, rag_interface: Optional[SommelierRAGInterface] = None, **kwargs) -> str:
    """
    Convenience-Funktion für schnelle Frage-Erstellung
    
    Args:
        objective: Das ursprüngliche Objective
        rag_interface: Optionale RAG-Interface
        **kwargs: Optionale Parameter
        
    Returns:
        Erweiterte Frage
    """
    template = MasterSommelierQuestionTemplate(rag_interface)
    return template.craft_enhanced_question(objective, **kwargs)


def validate_question(question: str) -> ValidationResult:
    """
    Convenience-Funktion für schnelle Validation
    
    Args:
        question: Die zu validierende Frage
        
    Returns:
        ValidationResult
    """
    template = MasterSommelierQuestionTemplate()
    return template.validate_question(question)


# Example Usage
if __name__ == "__main__":
    # Beispiel ohne RAG
    template = MasterSommelierQuestionTemplate()
    
    example_objective = "Analysiere die aktuelle Swarm-Orchestrator Implementierung und schlage Verbesserungen für natürliche Sprache vor"
    
    enhanced = template.craft_enhanced_question(example_objective, priority="high")
    print("=" * 80)
    print(enhanced)
    print("=" * 80)
    
    validation = template.validate_question(enhanced)
    print(f"\n✅ Validation Result:")
    print(f"   Valid: {validation.is_valid}")
    print(f"   Trust Score: {validation.trust_score:.2f}")
    print(f"   Recommendations: {', '.join(validation.recommendations)}")
