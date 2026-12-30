"""
🍷 Layer 2: Kontextuelle Wissens-Lücke-Erkennung

Erkennt, was das System NICHT versteht — und wo es nachforschen muss.

Part of the Research Loop Architecture for Master Sommelier.
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Set
from datetime import datetime

from services.content_ingestor import ProcessedContent, ResearchNeed


@dataclass
class GapAnalysisResult:
    """Ergebnis der Lücken-Analyse"""
    gaps: List[ResearchNeed]
    overall_confidence: float
    covered_concepts: List[str]
    missing_concepts: List[str]
    recommendations: List[str]
    analyzed_at: datetime = field(default_factory=datetime.now)


class KnowledgeGapDetector:
    """
    Erkennt Wissenslücken durch Vergleich:
    - Was wurde verstanden vs. was wird gebraucht
    - User Intent vs. Content Coverage
    - Confidence-basierte Unsicherheit
    
    Strategie: Transparente Kommunikation von Unsicherheit
    """
    
    def __init__(self, llm_client=None):
        self.llm_client = llm_client
        self.detection_history: List[GapAnalysisResult] = []
    
    async def detect_gaps(
        self, 
        content: ProcessedContent, 
        user_query: str,
        required_confidence: float = 0.7
    ) -> GapAnalysisResult:
        """
        Hauptmethode: Erkenne alle Wissenslücken
        
        Returns:
            GapAnalysisResult mit priorisierten ResearchNeeds
        """
        gaps = []
        
        # 1. Concept Coverage Check
        concept_gaps = await self._check_concept_coverage(content, user_query)
        gaps.extend(concept_gaps)
        
        # 2. Confidence-Based Gap Detection
        if content.confidence < required_confidence:
            gaps.append(ResearchNeed(
                type="low_confidence",
                concept="overall understanding",
                priority="high" if content.confidence < 0.5 else "medium",
                suggested_sources=["alternative explanation", "simplified tutorial", "visual guide"],
                context={"current_confidence": content.confidence, "required": required_confidence}
            ))
        
        # 3. User-Intent Mismatch Detection
        intent_gaps = await self._detect_intent_mismatch(content, user_query)
        gaps.extend(intent_gaps)
        
        # 4. Content Structure Analysis
        structure_gaps = self._analyze_content_structure(content)
        gaps.extend(structure_gaps)
        
        # 5. Priorisiere Gaps
        prioritized_gaps = self._prioritize_gaps(gaps)
        
        # Berechne Gesamt-Confidence
        overall_confidence = self._calculate_overall_confidence(content, prioritized_gaps)
        
        # Generiere Empfehlungen
        recommendations = self._generate_recommendations(prioritized_gaps)
        
        result = GapAnalysisResult(
            gaps=prioritized_gaps,
            overall_confidence=overall_confidence,
            covered_concepts=content.structured_data.get("key_concepts", []),
            missing_concepts=[g.concept for g in prioritized_gaps if g.type == "missing_concept"],
            recommendations=recommendations
        )
        
        self.detection_history.append(result)
        return result
    
    async def _check_concept_coverage(
        self, 
        content: ProcessedContent, 
        user_query: str
    ) -> List[ResearchNeed]:
        """
        Prüfe: Werden alle benötigten Konzepte abgedeckt?
        """
        gaps = []
        
        # Extrahiere benötigte Konzepte aus User Query
        required_concepts = await self._extract_required_concepts(user_query)
        
        # Extrahiere abgedeckte Konzepte aus Content
        covered_concepts = set(content.structured_data.get("key_concepts", []))
        
        # Identifiziere fehlende Konzepte
        missing = set(required_concepts) - covered_concepts
        
        for concept in missing:
            # Prüfe ob es sich um ein wichtiges Konzept handelt
            is_core = await self._is_core_concept(concept, user_query)
            
            gaps.append(ResearchNeed(
                type="missing_concept",
                concept=concept,
                priority="high" if is_core else "medium",
                suggested_sources=self._suggest_sources_for_concept(concept),
                context={
                    "user_query": user_query,
                    "is_core_concept": is_core,
                    "covered": list(covered_concepts)
                }
            ))
        
        return gaps
    
    async def _extract_required_concepts(self, user_query: str) -> List[str]:
        """Extrahiere Konzepte aus User Query mit LLM oder Fallback"""
        
        if self.llm_client:
            try:
                response = await self.llm_client.get_json_response(
                    system_prompt="Extract key technical concepts from queries.",
                    user_prompt=f"""
                    Extract key technical concepts this user needs to understand:
                    
                    Query: {user_query}
                    
                    Return as JSON: {{"concepts": ["concept1", "concept2", ...]}}
                    """
                )
                if response.get("success"):
                    return response.get("data", {}).get("concepts", [])
            except Exception:
                pass  # Fallback
        
        # Fallback: Keyword extraction
        return self._extract_keywords(user_query)
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Simple keyword extraction"""
        # Identifiziere potenzielle technische Begriffe
        tech_patterns = [
            r'\b[A-Z][a-z]+[A-Z][a-zA-Z]*\b',  # CamelCase
            r'\b[A-Z]{2,}\b',  # Acronyms
            r'\b[a-z]+_[a-z_]+\b',  # snake_case
            r'\b\w+\.\w+\b',  # dot.notation
        ]
        
        keywords = set()
        for pattern in tech_patterns:
            matches = re.findall(pattern, text)
            keywords.update(matches)
        
        # Füge wichtige Wörter hinzu
        important_words = [
            "decorator", "async", "await", "class", "function", 
            "api", "database", "authentication", "testing",
            "framework", "library", "module", "package"
        ]
        text_lower = text.lower()
        for word in important_words:
            if word in text_lower:
                keywords.add(word)
        
        return list(keywords)
    
    async def _is_core_concept(self, concept: str, user_query: str) -> bool:
        """Prüfe ob ein Konzept zentral für die Anfrage ist"""
        concept_lower = concept.lower()
        query_lower = user_query.lower()
        
        # Direkte Erwähnung
        if concept_lower in query_lower:
            return True
        
        # Im Titel oder am Anfang der Query
        words = query_lower.split()
        first_words = words[:5]
        if any(concept_lower in w for w in first_words):
            return True
        
        return False
    
    def _suggest_sources_for_concept(self, concept: str) -> List[str]:
        """Schlage Quellen vor basierend auf Konzept-Typ"""
        concept_lower = concept.lower()
        
        # Konzept-spezifische Quellen
        if any(x in concept_lower for x in ["python", "java", "javascript", "typescript"]):
            return ["official docs", "tutorial", "StackOverflow"]
        elif any(x in concept_lower for x in ["api", "rest", "graphql"]):
            return ["API documentation", "Postman examples", "OpenAPI spec"]
        elif any(x in concept_lower for x in ["database", "sql", "postgres"]):
            return ["official docs", "SQL tutorial", "GitHub examples"]
        elif any(x in concept_lower for x in ["test", "pytest", "unittest"]):
            return ["testing guide", "pytest docs", "example repo"]
        else:
            return ["official documentation", "tutorial", "StackOverflow"]
    
    async def _detect_intent_mismatch(
        self, 
        content: ProcessedContent, 
        user_query: str
    ) -> List[ResearchNeed]:
        """
        Erkenne Diskrepanz zwischen User Intent und Content
        """
        gaps = []
        
        user_intent = await self._classify_user_intent(user_query)
        
        # Intent-spezifische Checks
        if user_intent == "solve" and not content.structured_data.get("code_examples"):
            gaps.append(ResearchNeed(
                type="missing_practical_example",
                concept="working code solution",
                priority="high",
                suggested_sources=["GitHub", "Replit", "official examples", "StackOverflow"],
                context={"user_intent": user_intent}
            ))
        
        if user_intent == "learn" and content.confidence < 0.8:
            gaps.append(ResearchNeed(
                type="insufficient_tutorial_depth",
                concept="comprehensive explanation",
                priority="medium",
                suggested_sources=["tutorial series", "documentation", "video guide"],
                context={"user_intent": user_intent}
            ))
        
        if user_intent == "debug" and "error" not in str(content.structured_data).lower():
            gaps.append(ResearchNeed(
                type="missing_error_analysis",
                concept="error handling patterns",
                priority="high",
                suggested_sources=["debugging guide", "StackOverflow", "error documentation"],
                context={"user_intent": user_intent}
            ))
        
        return gaps
    
    async def _classify_user_intent(self, user_query: str) -> str:
        """Klassifiziere User Intent: learn/solve/debug/explain/compare"""
        query_lower = user_query.lower()
        
        # Keyword-basierte Klassifikation
        if any(w in query_lower for w in ["error", "bug", "fix", "broken", "issue", "traceback"]):
            return "debug"
        elif any(w in query_lower for w in ["how to", "implement", "create", "build", "write"]):
            return "solve"
        elif any(w in query_lower for w in ["what is", "explain", "understand", "learn", "how does"]):
            return "learn"
        elif any(w in query_lower for w in ["compare", "difference", "vs", "versus", "better"]):
            return "compare"
        else:
            return "explain"
    
    def _analyze_content_structure(self, content: ProcessedContent) -> List[ResearchNeed]:
        """Analysiere strukturelle Probleme des Contents"""
        gaps = []
        
        structured = content.structured_data
        
        # Check: Hat der Content konkrete Inhalte?
        if not structured.get("key_concepts"):
            gaps.append(ResearchNeed(
                type="empty_content",
                concept="extractable content",
                priority="high",
                suggested_sources=["alternative source", "primary documentation"],
                context={"issue": "No key concepts found in content"}
            ))
        
        # Check: Sind Unsicherheiten dokumentiert?
        uncertainties = structured.get("uncertainties", [])
        if uncertainties:
            for uncertainty in uncertainties[:3]:  # Max 3
                gaps.append(ResearchNeed(
                    type="documented_uncertainty",
                    concept=uncertainty,
                    priority="medium",
                    suggested_sources=["clarification needed", "expert source"],
                    context={"from_content": True}
                ))
        
        return gaps
    
    def _prioritize_gaps(self, gaps: List[ResearchNeed]) -> List[ResearchNeed]:
        """Priorisiere Gaps nach Dringlichkeit"""
        priority_order = {"high": 0, "medium": 1, "low": 2}
        return sorted(gaps, key=lambda g: priority_order.get(g.priority, 3))
    
    def _calculate_overall_confidence(
        self, 
        content: ProcessedContent, 
        gaps: List[ResearchNeed]
    ) -> float:
        """Berechne Gesamt-Confidence basierend auf Content und Gaps"""
        base_confidence = content.confidence
        
        # Reduziere Confidence für jedes high-priority Gap
        high_priority_count = len([g for g in gaps if g.priority == "high"])
        medium_priority_count = len([g for g in gaps if g.priority == "medium"])
        
        penalty = (high_priority_count * 0.2) + (medium_priority_count * 0.1)
        final_confidence = max(0.0, base_confidence - penalty)
        
        return round(final_confidence, 2)
    
    def _generate_recommendations(self, gaps: List[ResearchNeed]) -> List[str]:
        """Generiere menschenlesbare Empfehlungen"""
        recommendations = []
        
        if not gaps:
            recommendations.append("✅ Content appears complete and well-understood")
            return recommendations
        
        high_gaps = [g for g in gaps if g.priority == "high"]
        medium_gaps = [g for g in gaps if g.priority == "medium"]
        
        if high_gaps:
            recommendations.append(
                f"🚨 {len(high_gaps)} critical knowledge gap(s) detected - research required"
            )
        
        if medium_gaps:
            recommendations.append(
                f"⚠️ {len(medium_gaps)} knowledge gap(s) could improve answer quality"
            )
        
        # Spezifische Empfehlungen
        if any(g.type == "missing_practical_example" for g in gaps):
            recommendations.append("💡 Add code examples to improve practical value")
        
        if any(g.type == "low_confidence" for g in gaps):
            recommendations.append("📚 Verify with additional sources before responding")
        
        return recommendations


# Convenience function
async def detect_knowledge_gaps(
    content: ProcessedContent,
    user_query: str,
    llm_client=None,
    required_confidence: float = 0.7
) -> GapAnalysisResult:
    """Quick gap detection function"""
    detector = KnowledgeGapDetector(llm_client)
    return await detector.detect_gaps(content, user_query, required_confidence)
