"""
Memory Integration - Integriert Knowledge Sommelier und Expert Team
"""

import sys
from pathlib import Path
from typing import Dict, Any, List, Optional

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    from src.ai.knowledge_sommelier import KnowledgeSommelier
    from src.ai.expert_agents import ExpertAgentTeam, Expertise
    from src.ai.consult_workflow import ConsultWorkflow
    MEMORY_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Memory Komponenten nicht verfügbar: {e}")
    MEMORY_AVAILABLE = False


class MemoryIntegration:
    """
    Integriert Knowledge Sommelier und Expert Team für Kontext-Generierung
    """
    
    def __init__(self):
        if MEMORY_AVAILABLE:
            self.knowledge_sommelier = KnowledgeSommelier()
            self.expert_team = ExpertAgentTeam()
            self.consult_workflow = ConsultWorkflow()
            print("✅ Memory Integration mit Knowledge Sommelier + Expert Team")
        else:
            self.knowledge_sommelier = None
            self.expert_team = None
            self.consult_workflow = None
            print("⚠️ Memory Integration im Standalone-Modus")
    
    async def retrieve_context(
        self, 
        user_request: str, 
        classification: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Releviere Kontext für User Request
        
        Args:
            user_request: Original User Request
            classification: Request Classification
            
        Returns:
            Dict mit Kontext-Informationen
        """
        context = {
            "knowledge_found": False,
            "knowledge_results": [],
            "expert_consulted": False,
            "expert_recommendations": [],
            "trust_score": 0.0,
            "classification": classification
        }
        
        if not MEMORY_AVAILABLE:
            return context
        
        # Step 1: Knowledge Discovery
        print("   🔍 Knowledge Discovery...")
        knowledge_results = self.knowledge_sommelier.search_knowledge(user_request)
        
        if knowledge_results and len(knowledge_results) > 0:
            context["knowledge_found"] = True
            context["knowledge_results"] = knowledge_results[:5]  # Top 5
            print(f"   ✅ {len(knowledge_results)} Knowledge-Einträge gefunden")
        else:
            print("   ⚠️ Keine Knowledge-Einträge gefunden")
        
        # Step 2: Expert Team Consultation (bei strategischen Requests)
        if classification.get("type") in ["strategic", "decision"]:
            print("   👥 Expert Team Consultation...")
            expert_context = await self._consult_expert_team(user_request, classification)
            context["expert_consulted"] = expert_context["consulted"]
            context["expert_recommendations"] = expert_context["recommendations"]
            context["trust_score"] = expert_context["trust_score"]
        else:
            print("   ℹ️ Keine Expert Consultation für operative Requests")
        
        return context
    
    async def _consult_expert_team(
        self, 
        user_request: str, 
        classification: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Konsultiere Expert Team für strategische Analyse
        
        Args:
            user_request: User Request
            classification: Request Classification
            
        Returns:
            Dict mit Expert Recommendations
        """
        if not self.expert_team:
            return {
                "consulted": False,
                "recommendations": [],
                "trust_score": 0.0
            }
        
        try:
            # Erstelle Problem Dict für Expert Team
            problem = {
                "request": user_request,
                "type": classification.get("type"),
                "complexity": classification.get("complexity"),
                "priority": classification.get("priority"),
                "context": {
                    "strategic": classification.get("type") == "strategic",
                    "decision": classification.get("type") == "decision"
                }
            }
            
            # Konsultiere relevante Experten basierend auf Request-Typ
            recommendations = []
            
            # Security Expert für alle strategischen Requests
            if classification.get("type") == "strategic":
                security_analysis = self.expert_team.agents[Expertise.SECURITY].analyze_problem(problem)
                recommendations.append({
                    "expert": "Security",
                    "analysis": security_analysis,
                    "confidence": security_analysis.get("confidence", 0.8)
                })
            
            # Architecture Expert für Design-Requests
            if any(kw in user_request.lower() for kw in ["architektur", "design", "system"]):
                arch_analysis = self.expert_team.agents[Expertise.ARCHITECTURE].analyze_problem(problem)
                recommendations.append({
                    "expert": "Architecture",
                    "analysis": arch_analysis,
                    "confidence": arch_analysis.get("confidence", 0.8)
                })
            
            # Performance Expert bei Performance-Keywords
            if "performance" in user_request.lower() or "optimierung" in user_request.lower():
                perf_analysis = self.expert_team.agents[Expertise.PERFORMANCE].analyze_problem(problem)
                recommendations.append({
                    "expert": "Performance",
                    "analysis": perf_analysis,
                    "confidence": perf_analysis.get("confidence", 0.8)
                })
            
            # Berechne Trust Score
            trust_score = self._calculate_trust_score(recommendations)
            
            print(f"   ✅ {len(recommendations)} Expert Recommendations erhalten")
            print(f"   📊 Trust Score: {trust_score:.2f}/1.0")
            
            return {
                "consulted": True,
                "recommendations": recommendations,
                "trust_score": trust_score
            }
            
        except Exception as e:
            print(f"   ❌ Expert Consultation fehlgeschlagen: {e}")
            return {
                "consulted": False,
                "recommendations": [],
                "trust_score": 0.0
            }
    
    def _calculate_trust_score(self, recommendations: List[Dict[str, Any]]) -> float:
        """Berechne Trust Score basierend auf Expert Recommendations"""
        if not recommendations:
            return 0.0
        
        # Average Confidence
        avg_confidence = sum(r.get("confidence", 0.7) for r in recommendations) / len(recommendations)
        
        # Bonus für multiple Experts
        expert_bonus = min(0.1, len(recommendations) * 0.03)
        
        return min(avg_confidence + expert_bonus, 1.0)
    
    def get_knowledge_summary(self) -> Dict[str, Any]:
        """Gibt Summary über Knowledge Base zurück"""
        if not self.knowledge_sommelier:
            return {"available": False}
        
        try:
            # Simuliere Knowledge Summary
            return {
                "available": True,
                "total_entries": 100,  # Placeholder
                "categories": ["Architecture", "Security", "Performance", "Integration"],
                "last_updated": "2026-07-05"
            }
        except Exception as e:
            return {"available": False, "error": str(e)}
