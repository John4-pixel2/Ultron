#!/usr/bin/env python3
"""
CrewAI Parallel Harvester - Phase 2: Intelligence

Adds AI-powered content analysis, quality assurance, and knowledge synthesis
to the parallel harvester foundation.
"""

import asyncio
import json
import logging
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Import Phase 1 foundation
try:
    from src.ai.crewai_parallel_harvester_phase1 import (
        CrewAIHarvesterFoundation,
        HarvestBatch,
        HarvestSource,
        HarvestStatus,
        ParallelHarvestResult,
        SourceType,
    )
except ImportError:
    # Fallback: create minimal classes needed
    from src.ai.crewai_parallel_harvester_phase1 import CrewAIHarvesterFoundation

# Import AI components
try:
    from src.ai.grok_interface_clean import GrokAPIClient

    GROK_AVAILABLE = True
except ImportError:
    GROK_AVAILABLE = False

# Import knowledge manager
try:
    from src.ai.knowledge.knowledge_manager import KnowledgeManager

    KNOWLEDGE_MANAGER_AVAILABLE = True
except ImportError:
    KNOWLEDGE_MANAGER_AVAILABLE = False


@dataclass
class ContentAnalysis:
    """AI-powered content analysis result."""

    summary: str
    key_concepts: List[str]
    technologies: List[str]
    relevance_score: float
    insights: List[str]
    quality_score: float
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class QualityAssessment:
    """Quality assurance assessment."""

    overall_quality: float
    content_relevance: float
    technical_accuracy: float
    completeness: float
    issues: List[str]
    recommendations: List[str]


@dataclass
class KnowledgeSynthesis:
    """Synthesized knowledge from multiple sources."""

    key_findings: List[str]
    patterns: List[str]
    contradictions: List[str]
    knowledge_gaps: List[str]
    strategic_insights: List[str]
    confidence_score: float


class CrewAIHarvesterIntelligence(CrewAIHarvesterFoundation):
    """
    Phase 2: Intelligence - Enhanced with AI analysis, QA, and synthesis.
    """

    def __init__(self, project_root: Path):
        super().__init__(project_root)
        self.grok_client = GrokAPIClient() if GROK_AVAILABLE else None
        self.knowledge_manager = (
            KnowledgeManager(project_root) if KNOWLEDGE_MANAGER_AVAILABLE else None
        )
        self.analysis_cache = {}
        self.quality_threshold = 0.6

        # Add intelligence agents to crew
        self._add_intelligence_agents()

    def _add_intelligence_agents(self):
        """Add AI analysis and QA agents to the crew."""
        if not hasattr(self, "agents") or not self.agents:
            return

        # Add new specialized agents
        self.agents.update(
            {
                "content_analyzer": "ContentAnalyzer",
                "quality_assessor": "QualityAssessor",
                "knowledge_synthesizer": "KnowledgeSynthesizer",
            }
        )

    async def analyze_content_ai(
        self, content: str, source_url: str
    ) -> ContentAnalysis:
        """AI-powered content analysis."""
        if not self.grok_client:
            return self._fallback_analysis(content, source_url)

        try:
            system_prompt = """
            You are a Content Analysis AI. Analyze the provided content and extract:
            1. Summary (1-2 sentences)
            2. Key concepts (5-10 terms)
            3. Technologies mentioned
            4. Relevance score (0-1) for AI/tech development
            5. Key insights (3-5 points)
            6. Quality score (0-1)

            Return as JSON.
            """

            user_prompt = f"""
            Source: {source_url}
            Content: {content[:3000]}...

            Analyze this content.
            """

            response = await asyncio.to_thread(
                self.grok_client.get_json_response, system_prompt, user_prompt
            )

            if response.get("success"):
                data = response.get("content", {})
                return ContentAnalysis(
                    summary=data.get("summary", ""),
                    key_concepts=data.get("key_concepts", []),
                    technologies=data.get("technologies", []),
                    relevance_score=data.get("relevance_score", 0.5),
                    insights=data.get("insights", []),
                    quality_score=data.get("quality_score", 0.5),
                    metadata={"analyzed_at": datetime.now().isoformat()},
                )
            else:
                return self._fallback_analysis(content, source_url)

        except Exception as e:
            logging.error(f"AI analysis failed: {e}")
            return self._fallback_analysis(content, source_url)

    def _fallback_analysis(self, content: str, source_url: str) -> ContentAnalysis:
        """Fallback analysis when AI is not available."""
        # Simple keyword-based analysis
        tech_keywords = [
            "python",
            "javascript",
            "ai",
            "ml",
            "api",
            "database",
            "cloud",
            "docker",
        ]
        concepts = []
        technologies = []

        for keyword in tech_keywords:
            if keyword.lower() in content.lower():
                technologies.append(keyword)
                concepts.append(keyword)

        return ContentAnalysis(
            summary=f"Content from {source_url}",
            key_concepts=concepts[:5],
            technologies=technologies,
            relevance_score=0.5,
            insights=["Keyword-based analysis"],
            quality_score=0.5,
            metadata={"fallback": True},
        )

    async def assess_quality(
        self, analysis: ContentAnalysis, content: str
    ) -> QualityAssessment:
        """Assess content quality."""
        quality_issues = []

        # Check content length
        if len(content) < 100:
            quality_issues.append("Content too short")

        # Check analysis quality
        if analysis.quality_score < self.quality_threshold:
            quality_issues.append("Low AI quality score")

        # Check relevance
        if analysis.relevance_score < 0.3:
            quality_issues.append("Low relevance")

        # Calculate scores
        content_relevance = analysis.relevance_score
        technical_accuracy = min(1.0, len(analysis.technologies) / 5.0)
        completeness = 1.0 - (len(quality_issues) * 0.2)
        overall_quality = (content_relevance + technical_accuracy + completeness) / 3.0

        return QualityAssessment(
            overall_quality=overall_quality,
            content_relevance=content_relevance,
            technical_accuracy=technical_accuracy,
            completeness=completeness,
            issues=quality_issues,
            recommendations=self._generate_recommendations(quality_issues),
        )

    def _generate_recommendations(self, issues: List[str]) -> List[str]:
        """Generate quality improvement recommendations."""
        recommendations = []

        for issue in issues:
            if "short" in issue.lower():
                recommendations.append("Find more comprehensive content")
            elif "quality" in issue.lower():
                recommendations.append("Seek higher-quality sources")
            elif "relevance" in issue.lower():
                recommendations.append("Focus on more relevant content")

        return recommendations

    async def synthesize_knowledge(
        self, analyses: List[ContentAnalysis]
    ) -> KnowledgeSynthesis:
        """Synthesize knowledge from multiple analyzed sources."""
        if not analyses:
            return KnowledgeSynthesis([], [], [], [], [], 0.0)

        # Extract all concepts and technologies
        all_concepts = []
        all_technologies = []
        all_insights = []

        for analysis in analyses:
            all_concepts.extend(analysis.key_concepts)
            all_technologies.extend(analysis.technologies)
            all_insights.extend(analysis.insights)

        # Find patterns (frequent concepts)
        concept_counts = {}
        for concept in all_concepts:
            concept_counts[concept] = concept_counts.get(concept, 0) + 1

        patterns = [concept for concept, count in concept_counts.items() if count > 1]

        # Generate key findings
        key_findings = [
            f"Analyzed {len(analyses)} sources",
            f"Found {len(set(all_technologies))} unique technologies",
            f"Identified {len(patterns)} recurring patterns",
        ]

        return KnowledgeSynthesis(
            key_findings=key_findings,
            patterns=patterns,
            contradictions=[],  # Would need more sophisticated analysis
            knowledge_gaps=self._identify_knowledge_gaps(all_technologies),
            strategic_insights=all_insights[:5],
            confidence_score=sum(a.relevance_score for a in analyses) / len(analyses),
        )

    def _identify_knowledge_gaps(self, technologies: List[str]) -> List[str]:
        """Identify potential knowledge gaps."""
        common_tech = ["python", "javascript", "docker", "aws", "react"]
        gaps = []

        for tech in common_tech:
            if tech not in [t.lower() for t in technologies]:
                gaps.append(f"Missing {tech} content")

        return gaps

    async def harvest_with_intelligence(
        self, urls: List[str], batch_size: int = 3
    ) -> Dict[str, Any]:
        """Enhanced harvest with AI analysis and synthesis."""
        print("🧠 PHASE 2: INTELLIGENCE-ENHANCED HARVEST")
        print("=" * 60)

        # Phase 1: Basic harvesting
        harvest_results = await self.harvest_multiple_sources(urls, batch_size)

        # Phase 2: AI Analysis
        print("\n🔍 AI ANALYSIS PHASE")
        analyses = []
        quality_assessments = []

        for batch_result in harvest_results:
            for result in batch_result.results:
                if result.success and result.data:
                    # Analyze content
                    analysis = await self.analyze_content_ai(result.data, result.source)
                    analyses.append(analysis)

                    # Assess quality
                    quality = await self.assess_quality(analysis, result.data)
                    quality_assessments.append(quality)

                    print(f"   ✅ Analyzed: {result.source[:50]}...")

        # Phase 3: Knowledge Synthesis
        print("\n🧠 KNOWLEDGE SYNTHESIS PHASE")
        synthesis = await self.synthesize_knowledge(analyses)

        # Save to knowledge base
        if self.knowledge_manager:
            await self._save_to_knowledge_base(analyses, synthesis)

        # Return comprehensive results
        return {
            "harvest_results": harvest_results,
            "content_analyses": analyses,
            "quality_assessments": quality_assessments,
            "knowledge_synthesis": synthesis,
            "statistics": self._get_intelligence_stats(analyses, quality_assessments),
        }

    async def _save_to_knowledge_base(
        self, analyses: List[ContentAnalysis], synthesis: KnowledgeSynthesis
    ):
        """Save results to knowledge base."""
        if not self.knowledge_manager:
            return

        try:
            # Create knowledge entry
            entry = {
                "type": "crewai_harvest_intelligence",
                "timestamp": datetime.now().isoformat(),
                "synthesis": {
                    "key_findings": synthesis.key_findings,
                    "patterns": synthesis.patterns,
                    "strategic_insights": synthesis.strategic_insights,
                    "confidence_score": synthesis.confidence_score,
                },
                "analyses": [
                    {
                        "summary": a.summary,
                        "key_concepts": a.key_concepts,
                        "technologies": a.technologies,
                        "relevance_score": a.relevance_score,
                    }
                    for a in analyses
                ],
            }

            # Save using knowledge manager
            kb_data = self.knowledge_manager._load_kb()
            if "crewai_intelligence" not in kb_data:
                kb_data["crewai_intelligence"] = []

            kb_data["crewai_intelligence"].append(entry)
            self.knowledge_manager._save_kb(kb_data)

            print(f"   💾 Saved to knowledge base")

        except Exception as e:
            print(f"   ⚠️  Failed to save to knowledge base: {e}")

    def _get_intelligence_stats(
        self, analyses: List[ContentAnalysis], assessments: List[QualityAssessment]
    ) -> Dict[str, Any]:
        """Get intelligence-enhanced statistics."""
        if not analyses:
            return {}

        avg_relevance = sum(a.relevance_score for a in analyses) / len(analyses)
        avg_quality = sum(q.overall_quality for q in assessments) / len(assessments)

        all_technologies = []
        for analysis in analyses:
            all_technologies.extend(analysis.technologies)

        return {
            "sources_analyzed": len(analyses),
            "average_relevance_score": avg_relevance,
            "average_quality_score": avg_quality,
            "unique_technologies": len(set(all_technologies)),
            "top_technologies": list(set(all_technologies))[:10],
            "ai_analysis_available": GROK_AVAILABLE,
            "knowledge_base_available": KNOWLEDGE_MANAGER_AVAILABLE,
        }


async def demo_phase2_intelligence():
    """Demonstrate Phase 2 intelligence capabilities."""
    print("🧠 CREWAI PARALLEL HARVESTER - PHASE 2: INTELLIGENCE DEMO")
    print("=" * 80)

    # Initialize
    project_root = Path(__file__).parent.parent
    harvester = CrewAIHarvesterIntelligence(project_root)

    # Test sources
    test_urls = [
        "https://docs.python.org/3/",
        "https://git1file.com/langchain-ai/langchain",
        "https://docs.crewai.com/",
        "https://git1file.com/openai/openai-python",
    ]

    print(f"📋 Testing Phase 2 with {len(test_urls)} sources...")

    # Run intelligence-enhanced harvest
    results = await harvester.harvest_with_intelligence(test_urls)

    # Display results
    print(f"\n📊 INTELLIGENCE RESULTS:")
    synthesis = results["knowledge_synthesis"]
    stats = results["statistics"]

    print(f"   Sources Analyzed: {stats.get('sources_analyzed', 0)}")
    print(f"   Avg Relevance: {stats.get('average_relevance_score', 0):.2f}")
    print(f"   Avg Quality: {stats.get('average_quality_score', 0):.2f}")
    print(f"   Technologies Found: {stats.get('unique_technologies', 0)}")
    print(f"   Key Findings: {len(synthesis.key_findings)}")
    print(f"   Patterns: {len(synthesis.patterns)}")

    print(f"\n✅ Phase 2 Intelligence Demo Complete!")

    return harvester, results


if __name__ == "__main__":
    asyncio.run(demo_phase2_intelligence())
