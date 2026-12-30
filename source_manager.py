#!/usr/bin/env python3
"""
SourceManager - Web Harvesting and Knowledge Integration System.

Integrates with HarvesterAgent to provide web harvesting capabilities
for the Master Somalier System.
"""

import asyncio
import json
import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Import harvester for web capabilities
try:
    from src.ai.knowledge.harvester import HarvesterAgent
except ImportError:
    HarvesterAgent = None


@dataclass
class SourceAnalysis:
    """Represents analysis of an external source."""

    source_url: str
    source_type: str
    credibility_score: float
    value_score: float
    integration_complexity: str
    key_insights: List[str]
    recommended_actions: List[str]
    harvest_timestamp: str


class SourceManager:
    """Manages web harvesting and source analysis for the swarm."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.harvester = HarvesterAgent(project_root) if HarvesterAgent else None
        self.sources_db = project_root / ".mission_data" / "sources_analysis.json"
        self.knowledge_base = project_root / ".mission_data" / "knowledge_base.json"

        self._initialize_source_manager()

    def _initialize_source_manager(self):
        """Initialize source manager system."""
        self.sources_db.parent.mkdir(exist_ok=True)

        if not self.sources_db.exists():
            initial_data = {
                "analyzed_sources": [],
                "total_sources": 0,
                "last_analysis": None,
                "source_types": {},
                "high_value_sources": [],
                "created_at": datetime.now().isoformat(),
            }
            with open(self.sources_db, "w") as f:
                json.dump(initial_data, f, indent=2)

    async def analyze_source(self, source_url: str) -> SourceAnalysis:
        """Analyze external source for integration potential."""
        print(f"🔍 Analyzing source: {source_url}")

        # Harvest content using harvester
        if not self.harvester:
            return self._fallback_analysis(source_url)

        harvest_result = await self.harvester.harvest(source_url)

        if not harvest_result.get("success"):
            return self._create_error_analysis(source_url, harvest_result.get("error"))

        # Analyze the harvested insight
        insight = harvest_result.get("insight", {})

        # Determine source type
        source_type = self._determine_source_type(source_url)

        # Calculate scores
        credibility_score = self._calculate_credibility(source_url, insight)
        value_score = self._calculate_value(insight)
        integration_complexity = self._assess_integration_complexity(insight)

        # Extract key insights and actions
        key_insights = self._extract_key_insights(insight)
        recommended_actions = self._generate_recommended_actions(insight, source_type)

        analysis = SourceAnalysis(
            source_url=source_url,
            source_type=source_type,
            credibility_score=credibility_score,
            value_score=value_score,
            integration_complexity=integration_complexity,
            key_insights=key_insights,
            recommended_actions=recommended_actions,
            harvest_timestamp=datetime.now().isoformat(),
        )

        # Save analysis
        self._save_source_analysis(analysis)

        return analysis

    def _determine_source_type(self, url: str) -> str:
        """Determine the type of source."""
        if "github.com" in url:
            return "github_repository"
        elif "docs." in url or "documentation" in url:
            return "documentation"
        elif "stackoverflow.com" in url:
            return "qa_forum"
        elif "medium.com" in url or "blog" in url:
            return "blog_article"
        elif "arxiv.org" in url or "paper" in url:
            return "research_paper"
        elif "sabrina.dev" in url:
            return "automation_workflow"  # Special case for sabrina.dev
        else:
            return "website"

    def _calculate_credibility(self, url: str, insight: Dict[str, Any]) -> float:
        """Calculate credibility score for source."""
        base_score = 0.5

        # URL-based credibility
        if "github.com" in url:
            base_score += 0.3
        elif "docs." in url:
            base_score += 0.2
        elif "stackoverflow.com" in url:
            base_score += 0.1
        elif "sabrina.dev" in url:
            base_score += 0.3  # High credibility based on memory

        # Content-based credibility
        if isinstance(insight, dict):
            if insight.get("tools"):
                base_score += 0.1
            if insight.get("skills"):
                base_score += 0.1
            if insight.get("Key Concepts"):
                base_score += 0.1

        return min(base_score, 1.0)

    def _calculate_value(self, insight: Dict[str, Any]) -> float:
        """Calculate value score for the system."""
        if not isinstance(insight, dict):
            return 0.3

        value_score = 0.3

        # Check for valuable content
        if insight.get("tools"):
            value_score += 0.2
        if insight.get("skills"):
            value_score += 0.2
        if (
            insight.get("Relevance")
            and "autonomous" in str(insight.get("Relevance")).lower()
        ):
            value_score += 0.2
        if insight.get("Key Concepts"):
            value_score += 0.1

        return min(value_score, 1.0)

    def _assess_integration_complexity(self, insight: Dict[str, Any]) -> str:
        """Assess integration complexity."""
        if not isinstance(insight, dict):
            return "UNKNOWN"

        tools = insight.get("tools", [])
        skills = insight.get("skills", [])

        if len(tools) > 5 or len(skills) > 10:
            return "COMPLEX"
        elif len(tools) > 2 or len(skills) > 5:
            return "MODERATE"
        elif tools or skills:
            return "SIMPLE"
        else:
            return "TRIVIAL"

    def _extract_key_insights(self, insight: Dict[str, Any]) -> List[str]:
        """Extract key insights from analysis."""
        insights = []

        if not isinstance(insight, dict):
            return ["Content analysis unavailable"]

        if insight.get("Key Concepts"):
            concepts = insight["Key Concepts"]
            if isinstance(concepts, list):
                insights.extend([f"Concept: {c}" for c in concepts[:3]])
            else:
                insights.append(f"Key Concept: {concepts}")

        if insight.get("tools"):
            tools = insight["tools"]
            if isinstance(tools, list):
                insights.append(f"Tools Found: {', '.join(tools[:3])}")

        if insight.get("Relevance"):
            insights.append(f"Relevance: {insight['Relevance']}")

        return insights[:5]  # Limit to 5 insights

    def _generate_recommended_actions(
        self, insight: Dict[str, Any], source_type: str
    ) -> List[str]:
        """Generate recommended actions based on analysis."""
        actions = []

        if not isinstance(insight, dict):
            return ["Manual review required"]

        # Source-specific actions
        if source_type == "github_repository":
            actions.append("Clone repository for detailed analysis")
            actions.append("Review code structure and patterns")
        elif source_type == "automation_workflow":
            actions.append("Study workflow patterns for integration")
            actions.append("Extract automation templates")
        elif source_type == "documentation":
            actions.append("Extract best practices and patterns")
            actions.append("Update knowledge base with documentation")

        # Content-based actions
        if insight.get("tools"):
            actions.append("Evaluate tools for system integration")

        if insight.get("skills"):
            actions.append("Add skills to agent training curriculum")

        # Value-based actions
        if insight.get("Relevance") and "high" in str(insight.get("Relevance")).lower():
            actions.append("Prioritize for immediate implementation")

        return actions[:5]  # Limit to 5 actions

    def _fallback_analysis(self, source_url: str) -> SourceAnalysis:
        """Fallback analysis when harvester is unavailable."""
        return SourceAnalysis(
            source_url=source_url,
            source_type=self._determine_source_type(source_url),
            credibility_score=0.5,
            value_score=0.3,
            integration_complexity="UNKNOWN",
            key_insights=["Harvester unavailable - using URL analysis only"],
            recommended_actions=["Enable harvester for detailed analysis"],
            harvest_timestamp=datetime.now().isoformat(),
        )

    def _create_error_analysis(self, source_url: str, error: str) -> SourceAnalysis:
        """Create analysis for failed harvest."""
        return SourceAnalysis(
            source_url=source_url,
            source_type="error",
            credibility_score=0.0,
            value_score=0.0,
            integration_complexity="FAILED",
            key_insights=[f"Harvest failed: {error}"],
            recommended_actions=["Fix harvest error and retry"],
            harvest_timestamp=datetime.now().isoformat(),
        )

    def _save_source_analysis(self, analysis: SourceAnalysis):
        """Save source analysis to database."""
        # Load existing data
        with open(self.sources_db, "r") as f:
            data = json.load(f)

        # Add new analysis
        analysis_record = {
            "source_url": analysis.source_url,
            "source_type": analysis.source_type,
            "credibility_score": analysis.credibility_score,
            "value_score": analysis.value_score,
            "integration_complexity": analysis.integration_complexity,
            "key_insights": analysis.key_insights,
            "recommended_actions": analysis.recommended_actions,
            "harvest_timestamp": analysis.harvest_timestamp,
        }

        data["analyzed_sources"].append(analysis_record)
        data["total_sources"] += 1
        data["last_analysis"] = analysis.harvest_timestamp

        # Update source types
        source_type = analysis.source_type
        if source_type not in data["source_types"]:
            data["source_types"][source_type] = 0
        data["source_types"][source_type] += 1

        # Track high-value sources
        if analysis.credibility_score >= 0.7 and analysis.value_score >= 0.7:
            data["high_value_sources"].append(analysis.source_url)

        # Save updated data
        with open(self.sources_db, "w") as f:
            json.dump(data, f, indent=2)

    def get_source_analysis(self, source_url: str) -> Optional[SourceAnalysis]:
        """Get existing analysis for a source."""
        with open(self.sources_db, "r") as f:
            data = json.load(f)

        for record in data["analyzed_sources"]:
            if record["source_url"] == source_url:
                return SourceAnalysis(
                    source_url=record["source_url"],
                    source_type=record["source_type"],
                    credibility_score=record["credibility_score"],
                    value_score=record["value_score"],
                    integration_complexity=record["integration_complexity"],
                    key_insights=record["key_insights"],
                    recommended_actions=record["recommended_actions"],
                    harvest_timestamp=record["harvest_timestamp"],
                )
        return None

    def get_analysis_summary(self) -> Dict[str, Any]:
        """Get summary of source analyses."""
        with open(self.sources_db, "r") as f:
            data = json.load(f)

        return {
            "total_sources": data["total_sources"],
            "last_analysis": data["last_analysis"],
            "source_types": data["source_types"],
            "high_value_sources": data["high_value_sources"],
            "recent_analyses": data["analyzed_sources"][-5:],
        }

    async def learn_from_sabrina_dev(self) -> Dict[str, Any]:
        """Specifically learn from sabrina.dev automation workflows."""
        sabrina_url = "https://agents.sabrina.dev/"

        print("🎯 Focused Analysis: Sabrina.dev Automation Workflows")
        analysis = await self.analyze_source(sabrina_url)

        # Special handling for sabrina.dev
        if analysis.credibility_score >= 0.7:
            print("✅ High-credibility source detected - Sabrina.dev")
            print(f"📊 Value Score: {analysis.value_score:.1%}")
            print(f"🔧 Integration Complexity: {analysis.integration_complexity}")

            # Extract automation patterns
            automation_insights = []
            for insight in analysis.key_insights:
                if "workflow" in insight.lower() or "automation" in insight.lower():
                    automation_insights.append(insight)

            if automation_insights:
                print("\n🤖 Automation Patterns Found:")
                for insight in automation_insights:
                    print(f"• {insight}")

        return {
            "analysis": analysis,
            "automation_insights": analysis.key_insights,
            "recommended_integration": analysis.recommended_actions,
        }


# Integration with Master Somalier System
class SourceManagerIntegration:
    """Integration layer for SourceManager in Master Somalier System."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.source_manager = SourceManager(project_root)

    async def analyze_and_learn(self, source_url: str) -> Dict[str, Any]:
        """Analyze source and extract learnings for swarm."""
        analysis = await self.source_manager.analyze_source(source_url)

        # Convert analysis to swarm learning format
        swarm_learning = {
            "source": analysis.source_url,
            "credibility": analysis.credibility_score,
            "value": analysis.value_score,
            "complexity": analysis.integration_complexity,
            "insights": analysis.key_insights,
            "actions": analysis.recommended_actions,
            "timestamp": analysis.harvest_timestamp,
        }

        # Store in knowledge base for swarm learning
        self._store_swarm_learning(swarm_learning)

        return {
            "analysis": analysis,
            "swarm_learning": swarm_learning,
            "integration_ready": analysis.credibility_score >= 0.6
            and analysis.value_score >= 0.6,
        }

    def _store_swarm_learning(self, learning: Dict[str, Any]):
        """Store learning in knowledge base for swarm."""
        # Load existing knowledge base
        if self.source_manager.knowledge_base.exists():
            with open(self.source_manager.knowledge_base, "r") as f:
                kb_data = json.load(f)
        else:
            kb_data = {
                "source_learnings": [],
                "swarm_patterns": [],
                "integration_readiness": {},
                "created_at": datetime.now().isoformat(),
            }

        # Ensure source_learnings exists
        if "source_learnings" not in kb_data:
            kb_data["source_learnings"] = []
        if "integration_readiness" not in kb_data:
            kb_data["integration_readiness"] = {}

        # Add new learning
        kb_data["source_learnings"].append(learning)

        # Update integration readiness
        if learning["credibility"] >= 0.6 and learning["value"] >= 0.6:
            kb_data["integration_readiness"][learning["source"]] = {
                "ready": True,
                "priority": "high" if learning["credibility"] >= 0.8 else "medium",
                "complexity": learning["complexity"],
            }

        # Save updated knowledge base
        with open(self.source_manager.knowledge_base, "w") as f:
            json.dump(kb_data, f, indent=2)
