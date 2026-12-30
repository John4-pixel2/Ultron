"""
🍷 Layer 4: Integrated Understanding Loop - ResearcherAgent

Der Agent, der:
1. Liest → Lücken erkennt → forscht → versteht → anwendet → loggt

Part of the Research Loop Architecture for Master Sommelier.
Integrates with Decision Framework for institutional learning.
"""

import asyncio
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from pathlib import Path
from datetime import datetime

from services.content_ingestor import MultiModalIngestor, ProcessedContent
from services.knowledge_gap_detector import KnowledgeGapDetector, GapAnalysisResult
from services.research_orchestrator import ResearchOrchestrator, ResearchResult
from services.web_search_integration import ResearchWebIntegration
from src.core.decision_framework import DecisionFramework, DecisionRecord, DecisionOutcome


@dataclass
class AgentResponse:
    """Transparente Agent-Antwort mit vollständigem Kontext"""
    answer: str
    sources_cited: List[str]
    confidence: float
    remaining_questions: List[str]
    research_performed: bool
    gaps_detected: int
    gaps_resolved: int
    research_duration_ms: int
    learning_log: Dict[str, Any] = field(default_factory=dict)
    transparency_note: str = ""


class ResearcherAgent:
    """
    ResearcherAgent - Der "Verstehen + Forschen + Anwenden" Loop
    
    Architektur:
    - Liest Content (MultiModalIngestor)
    - Erkennt Lücken (KnowledgeGapDetector)
    - Forscht bei Bedarf (ResearchOrchestrator)
    - Generiert transparente Antwort
    - Loggt Lernfortschritt (DecisionFramework)
    
    Prinzip: "Ehrliche Unsicherheit über falsche Sicherheit"
    """
    
    def __init__(
        self, 
        llm_client=None,
        workspace_path: Optional[Path] = None,
        min_confidence_threshold: float = 0.7
    ):
        self.llm_client = llm_client
        self.workspace_path = workspace_path or Path.cwd()
        self.min_confidence = min_confidence_threshold
        
        # Komponenten
        self.ingestor = MultiModalIngestor(llm_client)
        self.gap_detector = KnowledgeGapDetector(llm_client)
        self.research_orchestrator = ResearchOrchestrator(llm_client)
        self.web_research = ResearchWebIntegration()
        
        # Decision Framework für institutionelles Lernen
        self.decision_framework = DecisionFramework(self.workspace_path)
        
        # Tracking
        self.session_history: List[AgentResponse] = []
    
    async def understand_and_apply(
        self, 
        user_request: str, 
        initial_sources: List[Dict[str, Any]],
        auto_research: bool = True
    ) -> AgentResponse:
        """
        Haupt-Eingang: Verstehe User-Request durch Research Loop
        
        Args:
            user_request: Die User-Anfrage
            initial_sources: Initiale Quellen zum Ingesten
            auto_research: Automatisch recherchieren wenn Lücken erkannt
        
        Returns:
            AgentResponse mit transparenter Antwort und Metadaten
        """
        start_time = datetime.now()
        research_performed = False
        research_duration = 0
        
        # 1. Ingest initial content
        ingested_contents = []
        for source in initial_sources:
            content = await self.ingestor.ingest(source)
            ingested_contents.append(content)
        
        # Verwende ersten Ingested Content als Basis
        primary_content = ingested_contents[0] if ingested_contents else None
        
        if not primary_content:
            return self._create_error_response(
                "No content could be ingested from provided sources",
                start_time
            )
        
        # 2. Detect knowledge gaps
        gap_analysis = await self.gap_detector.detect_gaps(
            primary_content,
            user_request,
            required_confidence=self.min_confidence
        )
        
        gaps_detected = len(gap_analysis.gaps)
        gaps_resolved = 0
        enhanced_content = primary_content
        
        # 3. Research to fill gaps (if needed and enabled)
        if gap_analysis.gaps and auto_research:
            research_result = await self.research_orchestrator.research(
                gap_analysis.gaps,
                context={"user_goal": user_request}
            )
            
            research_performed = True
            research_duration = research_result.research_duration_ms
            gaps_resolved = research_result.gaps_resolved
            
            # 4. Integrate new knowledge
            enhanced_content = self._integrate_research(
                primary_content,
                research_result
            )
        
        # 5. Generate response with transparency
        response = await self._generate_response(
            enhanced_content,
            user_request,
            gap_analysis,
            research_performed,
            research_duration,
            gaps_detected,
            gaps_resolved
        )
        
        # 6. Log learning for institutional memory
        learning_log = await self._log_learning(
            user_request,
            response,
            primary_content,
            gap_analysis
        )
        response.learning_log = learning_log
        
        self.session_history.append(response)
        return response
    
    async def research_only(
        self,
        query: str,
        source_types: List[str] = None,
        use_web_search: bool = True
    ) -> AgentResponse:
        """
        Research-Only Modus: Direkte Recherche mit echter Web-Suche
        """
        start_time = datetime.now()
        
        if use_web_search:
            # Nutze echte Web-Suche
            web_result = await self.web_research.research_query(
                query=query,
                num_results=3,
                extract_content=True
            )
            
            duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
            
            # Extrahiere Synthese
            synthesis = web_result.get('synthesis', {})
            search_results = web_result.get('search_results', [])
            extracted = web_result.get('extracted_contents', [])
            
            # Baue Antwort aus Web-Research
            answer_parts = [
                f"🔍 **Research Results for**: {query}\n",
                "### 📋 Key Findings\n"
            ]
            
            # Füge relevante Snippets hinzu
            snippets = synthesis.get('relevant_snippets', [])
            for i, snippet in enumerate(snippets[:3], 1):
                answer_parts.append(f"{i}. {snippet[:300]}...\n")
            
            # Füge Quellen hinzu
            answer_parts.append("\n### 📚 Sources")
            for result in search_results[:3]:
                answer_parts.append(f"- [{result['title']}]({result['url']})")
            
            answer_parts.append(f"\n---\n**Confidence**: {synthesis.get('confidence_estimate', 0.7):.0%}")
            answer_parts.append(f"**Sources Consulted**: {len(search_results)}")
            answer_parts.append(f"**Content Extracted**: {len(extracted)} pages")
            
            answer = "\n".join(answer_parts)
            
            return AgentResponse(
                answer=answer,
                sources_cited=[r['url'] for r in search_results],
                confidence=synthesis.get('confidence_estimate', 0.7),
                remaining_questions=[],
                research_performed=True,
                gaps_detected=1,
                gaps_resolved=len(snippets),
                research_duration_ms=duration_ms,
                transparency_note="Web-enhanced research with real-time search and content extraction"
            )
        else:
            # Fallback: alte interne Research-Logik
            return await self._legacy_research_only(query, source_types, start_time)
    
    async def _legacy_research_only(
        self, 
        query: str, 
        source_types: List[str], 
        start_time: datetime
    ) -> AgentResponse:
        """Legacy research ohne Web-Suche"""
        from services.content_ingestor import ResearchNeed
        
        gap = ResearchNeed(
            type="direct_research",
            concept=query,
            priority="high",
            suggested_sources=source_types or ["web", "documentation"]
        )
        
        research_result = await self.research_orchestrator.research(
            [gap],
            context={"user_goal": query, "direct_research": True}
        )
        
        duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        
        all_sources = []
        all_findings = []
        
        for finding in research_result.findings:
            all_sources.extend(finding.sources_used)
            all_findings.append(finding.synthesized_content.get("summary", ""))
        
        answer = f"""🔍 Research Results for: {query}

{"\n\n".join(all_findings)}

📊 Sources Consulted: {len(all_sources)}
✅ Confidence: {research_result.overall_confidence}
"""
        
        return AgentResponse(
            answer=answer,
            sources_cited=list(set(all_sources)),
            confidence=research_result.overall_confidence,
            remaining_questions=[],
            research_performed=True,
            gaps_detected=1,
            gaps_resolved=research_result.gaps_resolved,
            research_duration_ms=duration_ms,
            transparency_note="Direct research mode - no initial content provided"
        )
    
    def _integrate_research(
        self, 
        original: ProcessedContent, 
        research_result: ResearchResult
    ) -> ProcessedContent:
        """Integriere Recherche-Ergebnisse in Original-Content"""
        
        # Kombiniere key_concepts
        all_concepts = set(original.structured_data.get("key_concepts", []))
        all_examples = list(original.structured_data.get("code_examples", []))
        
        for finding in research_result.findings:
            synthesized = finding.synthesized_content
            all_concepts.update(synthesized.get("key_points", []))
            all_examples.extend(synthesized.get("code_examples", []))
        
        # Erstelle Enhanced Content
        enhanced_structured = {
            **original.structured_data,
            "key_concepts": list(all_concepts),
            "code_examples": all_examples[:10],  # Max 10
            "research_enhanced": True,
            "research_confidence": research_result.overall_confidence,
            "sources_count": research_result.sources_consulted
        }
        
        # Neue Confidence: höher wegen Research
        new_confidence = min(0.95, original.confidence + (research_result.overall_confidence * 0.3))
        
        return ProcessedContent(
            source=original.source,
            structured_data=enhanced_structured,
            confidence=round(new_confidence, 2),
            gaps=[],  # Research sollte Gaps gefüllt haben
            metadata={
                **original.metadata,
                "research_enhanced": True,
                "research_findings": len(research_result.findings)
            }
        )
    
    async def _generate_response(
        self,
        content: ProcessedContent,
        user_request: str,
        gap_analysis: GapAnalysisResult,
        research_performed: bool,
        research_duration: int,
        gaps_detected: int,
        gaps_resolved: int
    ) -> AgentResponse:
        """Generiere transparente Antwort mit Metadaten"""
        
        structured = content.structured_data
        
        # Baue Antwort
        answer_parts = []
        
        # Hauptinhalt
        main_topic = structured.get("main_topic", "The requested topic")
        answer_parts.append(f"## {main_topic}\n")
        
        # Key Concepts
        concepts = structured.get("key_concepts", [])
        if concepts:
            answer_parts.append("### Key Concepts\n")
            for concept in concepts[:8]:  # Max 8
                answer_parts.append(f"- **{concept}**")
            answer_parts.append("")
        
        # Code Examples
        examples = structured.get("code_examples", [])
        if examples:
            answer_parts.append("### Code Examples\n")
            for example in examples[:3]:  # Max 3
                answer_parts.append(f"```python\n{example}\n```\n")
        
        # Transparenz-Sektion
        answer_parts.append("\n---\n")
        answer_parts.append("### 🔍 Research Transparency\n")
        answer_parts.append(f"- **Confidence Score**: {content.confidence:.0%}")
        answer_parts.append(f"- **Research Performed**: {'Yes' if research_performed else 'No'}")
        if research_performed:
            answer_parts.append(f"- **Research Duration**: {research_duration}ms")
        answer_parts.append(f"- **Gaps Detected**: {gaps_detected}")
        answer_parts.append(f"- **Gaps Resolved**: {gaps_resolved}")
        
        answer = "\n".join(answer_parts)
        
        # Sources
        sources = []
        if content.metadata.get("links"):
            sources.extend(content.metadata["links"][:5])
        sources.append(content.source)
        
        # Remaining Questions
        remaining = []
        if content.gaps:
            remaining.extend(content.gaps[:3])
        if gap_analysis.overall_confidence < self.min_confidence:
            remaining.append("Overall confidence below threshold - additional verification recommended")
        
        # Transparency Note
        if content.confidence < 0.7:
            transparency = "⚠️ Low confidence - please verify with additional sources"
        elif research_performed:
            transparency = "✅ Research-enhanced answer with multiple source validation"
        else:
            transparency = "ℹ️ Based on provided sources only - no additional research performed"
        
        return AgentResponse(
            answer=answer,
            sources_cited=list(set(sources)),
            confidence=content.confidence,
            remaining_questions=remaining,
            research_performed=research_performed,
            gaps_detected=gaps_detected,
            gaps_resolved=gaps_resolved,
            research_duration_ms=research_duration,
            transparency_note=transparency
        )
    
    async def _log_learning(
        self,
        user_request: str,
        response: AgentResponse,
        content: ProcessedContent,
        gap_analysis: GapAnalysisResult
    ) -> Dict[str, Any]:
        """Logge Lernfortschritt im Decision Framework"""
        
        # Erstelle Decision Record für diese Research-Iteration
        decision = DecisionRecord(
            question=f"Research Loop: {user_request[:50]}...",
            criteria_weights={
                "confidence": 0.4,
                "source_quality": 0.3,
                "completeness": 0.2,
                "speed": 0.1
            },
            options=[
                "respond_directly",
                "research_then_respond",
                "request_clarification"
            ],
            chosen_option="research_then_respond" if response.research_performed else "respond_directly",
            test_plan="Verify answer accuracy and completeness",
            success_metric=f"Confidence >= {self.min_confidence} with all critical gaps resolved",
            outcome=DecisionOutcome.ADOPT if response.confidence >= self.min_confidence else DecisionOutcome.ADAPT,
            lessons=[
                f"Gaps detected: {response.gaps_detected}",
                f"Gaps resolved: {response.gaps_resolved}",
                f"Final confidence: {response.confidence}",
                f"Research duration: {response.research_duration_ms}ms"
            ]
        )
        
        self.decision_framework.record_decision(decision)
        
        return {
            "decision_id": len(self.decision_framework.decisions),
            "logged_at": datetime.now().isoformat(),
            "outcome": decision.outcome.value,
            "confidence_achieved": response.confidence,
            "research_efficiency": response.gaps_resolved / max(response.gaps_detected, 1)
        }
    
    def _create_error_response(
        self,
        error_message: str,
        start_time: datetime
    ) -> AgentResponse:
        """Erstelle Fehler-Antwort"""
        duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        
        return AgentResponse(
            answer=f"❌ Error: {error_message}",
            sources_cited=[],
            confidence=0.0,
            remaining_questions=["System error - please try again"],
            research_performed=False,
            gaps_detected=0,
            gaps_resolved=0,
            research_duration_ms=duration_ms,
            transparency_note="Error occurred during processing"
        )
    
    def get_session_stats(self) -> Dict[str, Any]:
        """Statistiken über aktuelle Session"""
        if not self.session_history:
            return {"message": "No sessions recorded yet"}
        
        return {
            "total_interactions": len(self.session_history),
            "avg_confidence": sum(r.confidence for r in self.session_history) / len(self.session_history),
            "research_rate": len([r for r in self.session_history if r.research_performed]) / len(self.session_history),
            "total_gaps_resolved": sum(r.gaps_resolved for r in self.session_history),
            "avg_research_duration_ms": sum(r.research_duration_ms for r in self.session_history) / len(self.session_history)
        }


# Convenience Functions
async def research_and_respond(
    user_request: str,
    sources: List[Dict[str, Any]],
    llm_client=None,
    workspace_path: Optional[Path] = None
) -> AgentResponse:
    """Quick function: Research Loop in einem Aufruf"""
    agent = ResearcherAgent(llm_client, workspace_path)
    return await agent.understand_and_apply(user_request, sources)


async def quick_research(query: str, llm_client=None) -> AgentResponse:
    """Quick function: Direkte Recherche zu einem Thema"""
    agent = ResearcherAgent(llm_client)
    return await agent.research_only(query)
