#!/usr/bin/env python3
"""
Decision Validator - Validiert Agenten-Empfehlungen für Entscheidungsfragen

Integriert TruthValidatorAgent für konsistente Validierung aller
Entscheidungsfragen im System.
"""

import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.truth_validator_agent import TruthValidatorAgent


class DecisionValidator:
    """
    Validiert Agenten-Empfehlungen für Entscheidungsfragen
    
    Workflow:
    1. Agenten konsultieren
    2. TruthValidatorAgent validiert Empfehlungen
    3. Trust Report generieren
    4. User entscheidet basierend auf validierten Empfehlungen
    """
    
    def __init__(self):
        self.truth_validator = TruthValidatorAgent()
        self.decision_history = []
        print("🛡️ DecisionValidator initialisiert mit TruthValidatorAgent")
    
    def validate_decision(
        self,
        question_id: int,
        question_text: str,
        agent_recommendations: List[Dict[str, Any]],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Validiert Agenten-Empfehlungen für eine Entscheidungsfrage
        
        Args:
            question_id: ID der Entscheidungsfrage (1-8)
            question_text: Text der Frage
            agent_recommendations: Liste von Agenten-Empfehlungen
            context: Zusätzlicher Kontext für Validierung
            
        Returns:
            Dict mit validierten Empfehlungen und Trust Report
        """
        context = context or {}
        context["question_id"] = question_id
        context["question_text"] = question_text
        
        # Truth Validation
        print(f"\n🔍 Validiere {len(agent_recommendations)} Agenten-Empfehlungen...")
        trust_report = self.truth_validator.generate_trust_report(agent_recommendations)
        
        # Decision Result
        decision_result = {
            "question_id": question_id,
            "question_text": question_text,
            "agent_recommendations": agent_recommendations,
            "trust_report": trust_report,
            "validation_timestamp": datetime.now().isoformat(),
            "overall_recommendation": self._generate_overall_recommendation(
                trust_report, agent_recommendations
            )
        }
        
        # Speichere in History
        self.decision_history.append(decision_result)
        
        return decision_result
    
    def _generate_overall_recommendation(
        self,
        trust_report: Dict[str, Any],
        agent_recommendations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generiert overall Empfehlung basierend auf Trust Report
        """
        trust_score = trust_report["trust_score"]
        
        if trust_score > 0.8:
            recommendation = {
                "action": "PROCEED",
                "confidence": "HIGH",
                "message": "Empfehlungen sind zuverlässig - User kann sicher entscheiden",
                "suggested_approach": self._suggest_approach(agent_recommendations)
            }
        elif trust_score > 0.6:
            recommendation = {
                "action": "PROCEED_WITH_CAUTION",
                "confidence": "MEDIUM",
                "message": "Empfehlungen sind plausibel, aber Überprüfung empfohlen",
                "suggested_approach": self._suggest_approach(agent_recommendations)
            }
        else:
            recommendation = {
                "action": "REVIEW_REQUIRED",
                "confidence": "LOW",
                "message": "Empfehlungen sind fragwürdig - zusätzliche Validierung erforderlich",
                "suggested_approach": "Zusätzliche Experten konsultieren"
            }
        
        return recommendation
    
    def _suggest_approach(self, agent_recommendations: List[Dict[str, Any]]) -> str:
        """
        Schlägt Ansatz basierend auf Agenten-Empfehlungen vor
        """
        # Zähle Optionen
        option_counts = {}
        for rec in agent_recommendations:
            option = rec.get("option", "unknown")
            option_counts[option] = option_counts.get(option, 0) + 1
        
        # Finde häufigste Option
        if option_counts:
            most_common = max(option_counts.items(), key=lambda x: x[1])
            return f"Meistgewählte Option: {most_common[0]} ({most_common[1]} Stimmen)"
        
        return "Keine klare Mehrheit - User muss entscheiden"
    
    def get_decision_summary(self) -> Dict[str, Any]:
        """
        Gibt Zusammenfassung aller Entscheidungen zurück
        """
        if not self.decision_history:
            return {"message": "Keine Entscheidungen vorhanden"}
        
        total_decisions = len(self.decision_history)
        avg_trust_score = sum(
            d["trust_report"]["trust_score"] for d in self.decision_history
        ) / total_decisions
        
        return {
            "total_decisions": total_decisions,
            "average_trust_score": avg_trust_score,
            "decision_ids": [d["question_id"] for d in self.decision_history],
            "last_decision": self.decision_history[-1]["validation_timestamp"]
        }
    
    def format_decision_result(self, decision_result: Dict[str, Any]) -> str:
        """
        Formatiert Decision Result für User-Präsentation
        """
        lines = []
        lines.append("=" * 80)
        lines.append(f"📋 FRAGE {decision_result['question_id']}")
        lines.append("=" * 80)
        lines.append(f"\n{decision_result['question_text']}")
        lines.append("\n" + "-" * 80)
        lines.append("👥 AGENTEN-EMPFEHLUNGEN")
        lines.append("-" * 80)
        
        for i, rec in enumerate(decision_result["agent_recommendations"], 1):
            lines.append(f"\n{i}. {rec.get('agent', 'Unknown')} ({rec.get('expertise', 'N/A')})")
            lines.append(f"   Option: {rec.get('option', 'N/A')}")
            lines.append(f"   Confidence: {rec.get('confidence', 0):.2f}")
            lines.append(f"   Empfehlung: {rec.get('recommendation', 'N/A')}")
        
        lines.append("\n" + "-" * 80)
        lines.append("🛡️ VALIDIERUNG")
        lines.append("-" * 80)
        
        trust_report = decision_result["trust_report"]
        lines.append(f"\nTrust Score: {trust_report['trust_score']:.2f}/1.0")
        
        if trust_report['trust_score'] > 0.8:
            lines.append("✅ HIGH TRUST - Empfehlungen sind zuverlässig")
        elif trust_report['trust_score'] > 0.6:
            lines.append("⚠️ MEDIUM TRUST - Empfehlungen benötigen Überprüfung")
        else:
            lines.append("❌ LOW TRUST - Empfehlungen sind fragwürdig")
        
        lines.append(f"\nIssues Found: {trust_report['summary']['issues_found']}")
        lines.append(f"Validations: {trust_report['summary']['total_validations']}")
        
        lines.append("\n" + "-" * 80)
        lines.append("💡 OVERALL EMPFEHLUNG")
        lines.append("-" * 80)
        
        overall = decision_result["overall_recommendation"]
        lines.append(f"\nAction: {overall['action']}")
        lines.append(f"Confidence: {overall['confidence']}")
        lines.append(f"Message: {overall['message']}")
        lines.append(f"Approach: {overall['suggested_approach']}")
        
        lines.append("\n" + "=" * 80)
        
        return "\n".join(lines)


# Convenience Functions
def create_decision_validator() -> DecisionValidator:
    """Erstellt DecisionValidator Instanz"""
    return DecisionValidator()


if __name__ == "__main__":
    # Test
    print("🧪 DecisionValidator Test")
    
    validator = create_decision_validator()
    
    # Mock Empfehlungen
    mock_recommendations = [
        {
            "agent": "Test Agent 1",
            "expertise": "Testing",
            "recommendation": "Test recommendation",
            "confidence": 0.85,
            "option": "A"
        },
        {
            "agent": "Test Agent 2",
            "expertise": "Testing",
            "recommendation": "Another test recommendation",
            "confidence": 0.90,
            "option": "B"
        }
    ]
    
    result = validator.validate_decision(
        question_id=1,
        question_text="Test question",
        agent_recommendations=mock_recommendations
    )
    
    print(validator.format_decision_result(result))
