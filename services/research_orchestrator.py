"""
🍷 Layer 3: Adaptive Research Orchestrator

Plant und führt gezielte Nachforschung durch — basierend auf erkannten Lücken.

Part of the Research Loop Architecture for Master Sommelier.
"""

import asyncio
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime

from services.content_ingestor import ProcessedContent, ResearchNeed, MultiModalIngestor
from services.knowledge_gap_detector import GapAnalysisResult


@dataclass
class ResearchFinding:
    """Ergebnis einer einzelnen Recherche"""
    gap: ResearchNeed
    synthesized_content: Dict[str, Any]
    sources_used: List[str]
    confidence: float
    remaining_uncertainties: List[str]
    search_queries: List[str] = field(default_factory=list)
    found_at: datetime = field(default_factory=datetime.now)


@dataclass
class ResearchResult:
    """Gesamtergebnis der Recherche"""
    findings: List[ResearchFinding]
    overall_confidence: float
    research_duration_ms: int
    sources_consulted: int
    gaps_resolved: int
    gaps_remaining: int
    synthesized_answer: Optional[str] = None


@dataclass
class SourceRank:
    """Bewertung einer potenziellen Quelle"""
    url: str
    type: str  # web, api, github, doc
    relevance_score: float
    trust_score: float
    estimated_quality: float
    priority: int


class SourceRanker:
    """Rangiert Quellen basierend auf Gap-Typ und User-Präferenzen"""
    
    # Trust-Scores für verschiedene Quellen
    SOURCE_TRUST = {
        "official_docs": 0.95,
        "github": 0.90,
        "stackoverflow": 0.85,
        "tutorial_site": 0.75,
        "blog": 0.60,
        "forum": 0.55
    }
    
    def rank_sources(
        self, 
        gap: ResearchNeed, 
        user_preferences: Dict[str, Any]
    ) -> List[SourceRank]:
        """Rangiere Quellen für ein spezifisches Gap"""
        
        suggested = gap.suggested_sources
        ranked = []
        
        for source_type in suggested:
            sources = self._get_sources_for_type(source_type, gap)
            for url in sources:
                relevance = self._calculate_relevance(url, gap)
                trust = self.SOURCE_TRUST.get(source_type, 0.5)
                
                ranked.append(SourceRank(
                    url=url,
                    type=source_type,
                    relevance_score=relevance,
                    trust_score=trust,
                    estimated_quality=(relevance + trust) / 2,
                    priority=self._calculate_priority(gap)
                ))
        
        # Sortiere nach geschätzter Qualität
        ranked.sort(key=lambda s: s.estimated_quality, reverse=True)
        return ranked
    
    def _get_sources_for_type(self, source_type: str, gap: ResearchNeed) -> List[str]:
        """Generiere URLs für Quellentyp"""
        concept = gap.concept.replace(" ", "+")
        
        source_patterns = {
            "official docs": [
                f"https://docs.python.org/3/search.html?q={concept}",
                f"https://developer.mozilla.org/en-US/search?q={concept}"
            ],
            "GitHub": [
                f"https://github.com/search?q={concept}+language:python&type=repositories",
                f"https://github.com/search?q={concept}&type=code"
            ],
            "StackOverflow": [
                f"https://stackoverflow.com/search?q={concept}+[python]",
                f"https://stackoverflow.com/questions/tagged/{concept}"
            ],
            "tutorial": [
                f"https://realpython.com/search?q={concept}",
                f"https://www.pythoncheatsheet.org/search?query={concept}"
            ],
            "API documentation": [
                f"https://api.python.langchain.com/search?q={concept}",
                f"https://fastapi.tiangolo.com/search?q={concept}"
            ]
        }
        
        return source_patterns.get(source_type, [f"https://duckduckgo.com/?q={concept}"])
    
    def _calculate_relevance(self, url: str, gap: ResearchNeed) -> float:
        """Berechne Relevanz-Score"""
        score = 0.5
        
        # Bonus für offizielle Dokumentation
        if "docs." in url or "documentation" in url:
            score += 0.2
        
        # Bonus für Code-Beispiele bei praktischen Gaps
        if gap.type == "missing_practical_example":
            if "github" in url or "stackoverflow" in url:
                score += 0.2
        
        # Bonus für Tutorials bei Lern-Gaps
        if gap.type in ["missing_concept", "insufficient_tutorial_depth"]:
            if "tutorial" in url or "guide" in url:
                score += 0.2
        
        return min(1.0, score)
    
    def _calculate_priority(self, gap: ResearchNeed) -> int:
        """Berechne Priorität (niedriger = wichtiger)"""
        priority_map = {"high": 1, "medium": 2, "low": 3}
        return priority_map.get(gap.priority, 2)


class ResearchOrchestrator:
    """
    Adaptive Research Orchestrator
    
    Für jede Lücke:
    1. Wähle beste Quelle
    2. Extrahiere parallel
    3. Validiere + Synthetisiere
    4. Berechne Confidence
    """
    
    def __init__(self, llm_client=None, max_parallel_fetch=3):
        self.llm_client = llm_client
        self.ingestor = MultiModalIngestor(llm_client)
        self.source_ranker = SourceRanker()
        self.max_parallel_fetch = max_parallel_fetch
        self.research_history: List[ResearchResult] = []
    
    async def research(
        self, 
        gaps: List[ResearchNeed], 
        context: Dict[str, Any]
    ) -> ResearchResult:
        """
        Hauptmethode: Führe gezielte Recherche durch
        
        Args:
            gaps: Liste der zu füllenden Wissenslücken
            context: User-Kontext (goals, preferences, etc.)
        
        Returns:
            ResearchResult mit allen Findings
        """
        start_time = datetime.now()
        findings = []
        sources_consulted = 0
        
        for gap in gaps:
            # 1. Source Selection
            ranked_sources = self.source_ranker.rank_sources(
                gap, 
                context.get("user_preferences", {})
            )
            
            # 2. Parallel Fetch + Extract (limitiert)
            sources_to_fetch = ranked_sources[:self.max_parallel_fetch]
            tasks = [
                self._fetch_and_extract(source, gap) 
                for source in sources_to_fetch
            ]
            
            fetched = await asyncio.gather(*tasks, return_exceptions=True)
            sources_consulted += len(sources_to_fetch)
            
            # Filtere erfolgreiche Fetches
            successful_fetches = [
                f for f in fetched 
                if not isinstance(f, Exception) and f.get("success", False)
            ]
            
            # 3. Cross-Validate + Synthesize
            if successful_fetches:
                synthesized = await self._synthesize_findings(successful_fetches, gap)
                
                # 4. Confidence Scoring
                confidence = self._calculate_confidence(successful_fetches, synthesized)
                
                findings.append(ResearchFinding(
                    gap=gap,
                    synthesized_content=synthesized,
                    sources_used=[f.get("url") for f in successful_fetches],
                    confidence=confidence,
                    remaining_uncertainties=synthesized.get("remaining_questions", []),
                    search_queries=[s.url for s in sources_to_fetch]
                ))
            else:
                # Keine erfolgreichen Fetches
                findings.append(ResearchFinding(
                    gap=gap,
                    synthesized_content={"error": "No sources could be fetched"},
                    sources_used=[],
                    confidence=0.0,
                    remaining_uncertainties=[f"Could not research: {gap.concept}"]
                ))
        
        # Berechne Gesamtergebnis
        duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        overall_confidence = self._aggregate_confidence(findings)
        
        gaps_resolved = len([f for f in findings if f.confidence > 0.7])
        gaps_remaining = len([f for f in findings if f.confidence < 0.5])
        
        result = ResearchResult(
            findings=findings,
            overall_confidence=overall_confidence,
            research_duration_ms=duration_ms,
            sources_consulted=sources_consulted,
            gaps_resolved=gaps_resolved,
            gaps_remaining=gaps_remaining,
            synthesized_answer=self._generate_synthesized_answer(findings)
        )
        
        self.research_history.append(result)
        return result
    
    async def _fetch_and_extract(self, source: SourceRank, gap: ResearchNeed) -> Dict[str, Any]:
        """Fetche und extrahiere von einer einzelnen Quelle"""
        try:
            if source.type in ["web", "official docs", "tutorial"]:
                content = await self.ingestor.ingest({
                    "type": "webpage",
                    "url": source.url,
                    "context": {"user_goal": gap.concept}
                })
                
                return {
                    "success": content.confidence > 0,
                    "url": source.url,
                    "content": content,
                    "type": source.type,
                    "confidence": content.confidence
                }
            
            elif source.type == "github":
                # TODO: Implement GitHub-specific fetching
                return {
                    "success": False,
                    "url": source.url,
                    "error": "GitHub fetching not yet implemented"
                }
            
            else:
                return {
                    "success": False,
                    "url": source.url,
                    "error": f"Unknown source type: {source.type}"
                }
                
        except Exception as e:
            return {
                "success": False,
                "url": source.url,
                "error": str(e)
            }
    
    async def _synthesize_findings(
        self, 
        fetched: List[Dict[str, Any]], 
        gap: ResearchNeed
    ) -> Dict[str, Any]:
        """Synthetisiere Ergebnisse aus mehreren Quellen"""
        
        # Extrahiere Inhalte
        contents = []
        for f in fetched:
            content = f.get("content")
            if isinstance(content, ProcessedContent):
                contents.append({
                    "source": content.source,
                    "structured": content.structured_data,
                    "confidence": content.confidence
                })
        
        # LLM-basierte Synthese (falls verfügbar)
        if self.llm_client and len(contents) > 1:
            try:
                synthesis_prompt = f"""
                Synthetisiere Information aus {len(contents)} Quellen für:
                Concept: {gap.concept}
                Gap Type: {gap.type}
                
                Quellen:
                {chr(10).join([f"- {c['source']}: {c['structured']}" for c in contents])}
                
                Erstelle:
                1. Zusammenfassung (summary)
                2. Schlüsselpunkte (key_points) - Liste
                3. Code-Beispiele (code_examples) - Liste falls relevant
                4. Verbleibende Fragen (remaining_questions) - Liste
                5. Gesamt-Confidence 0.0-1.0 (confidence)
                
                Return JSON.
                """
                
                response = await self.llm_client.get_json_response(
                    system_prompt="You are a research synthesis expert.",
                    user_prompt=synthesis_prompt
                )
                
                if response.get("success"):
                    return response.get("data", {})
                    
            except Exception:
                pass  # Fallback
        
        # Fallback: Simple Synthese
        all_concepts = set()
        all_examples = []
        
        for c in contents:
            structured = c.get("structured", {})
            all_concepts.update(structured.get("key_concepts", []))
            all_examples.extend(structured.get("code_examples", []))
        
        return {
            "summary": f"Synthesized {len(contents)} sources for {gap.concept}",
            "key_points": list(all_concepts),
            "code_examples": all_examples[:5],  # Max 5
            "remaining_questions": ["Synthesis from multiple sources may have gaps"],
            "confidence": sum(c.get("confidence", 0) for c in contents) / len(contents) if contents else 0
        }
    
    def _calculate_confidence(
        self, 
        fetched: List[Dict[str, Any]], 
        synthesized: Dict[str, Any]
    ) -> float:
        """Berechne Confidence für ein Finding"""
        
        # Basis: Durchschnittliche Source-Confidence
        source_confidences = [f.get("confidence", 0) for f in fetched]
        avg_source_conf = sum(source_confidences) / len(source_confidences) if source_confidences else 0
        
        # Bonus für Synthese-Confidence
        synth_conf = synthesized.get("confidence", 0.5)
        
        # Bonus für mehrere Quellen
        multi_source_bonus = min(0.1 * (len(fetched) - 1), 0.2)
        
        final_confidence = (avg_source_conf * 0.6) + (synth_conf * 0.4) + multi_source_bonus
        return min(1.0, round(final_confidence, 2))
    
    def _aggregate_confidence(self, findings: List[ResearchFinding]) -> float:
        """Aggregiere Confidence über alle Findings"""
        if not findings:
            return 0.0
        
        confidences = [f.confidence for f in findings]
        # Gewichtung: Niedrigste Confidence zählt stark
        min_conf = min(confidences)
        avg_conf = sum(confidences) / len(confidences)
        
        return round((min_conf * 0.4) + (avg_conf * 0.6), 2)
    
    def _generate_synthesized_answer(self, findings: List[ResearchFinding]) -> str:
        """Generiere menschenlesbare Zusammenfassung"""
        if not findings:
            return "No research conducted."
        
        parts = []
        parts.append(f"🔍 Research completed: {len(findings)} knowledge gaps investigated")
        
        for finding in findings:
            status = "✅" if finding.confidence > 0.7 else "⚠️" if finding.confidence > 0.4 else "❌"
            parts.append(f"  {status} {finding.gap.concept} (confidence: {finding.confidence})")
            
            if finding.sources_used:
                parts.append(f"     Sources: {', '.join(finding.sources_used[:2])}")
        
        return "\n".join(parts)


# Convenience function
async def conduct_research(
    gaps: List[ResearchNeed],
    context: Dict[str, Any],
    llm_client=None
) -> ResearchResult:
    """Quick research function"""
    orchestrator = ResearchOrchestrator(llm_client)
    return await orchestrator.research(gaps, context)
