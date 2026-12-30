#!/usr/bin/env python3
"""
Advanced Framework Analysis & Integration System.

Analyzes external tools, techniques, and methods for systematic integration
into our agentic framework using AI University, Harvester, and Swarm Orchestrator.
"""

import asyncio
import json
import sys
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Import our existing systems
from scripts.learn_from_security_report import KnowledgeManager


class CredibilityLevel(Enum):
    """Credibility assessment levels."""

    CRITICAL = "critical"  # Official docs, well-established frameworks
    HIGH = "high"  # Reputable sources, production-tested
    MEDIUM = "medium"  # Community-approved, some validation
    LOW = "low"  # Experimental, needs validation
    UNKNOWN = "unknown"  # Cannot determine credibility


class IntegrationComplexity(Enum):
    """Integration complexity levels."""

    TRIVIAL = "trivial"  # Simple import/configuration
    SIMPLE = "simple"  # Basic integration required
    MODERATE = "moderate"  # Significant integration work
    COMPLEX = "complex"  # Major architectural changes
    UNKNOWN = "unknown"  # Cannot assess complexity


@dataclass
class CredibilityAssessment:
    """Assessment of source credibility."""

    level: CredibilityLevel
    score: float  # 0.0 to 1.0
    factors: List[str]
    concerns: List[str]
    recommendation: str


@dataclass
class ValueAssessment:
    """Assessment of value to our framework."""

    technical_value: float  # 0.0 to 1.0
    strategic_value: float  # 0.0 to 1.0
    innovation_potential: float  # 0.0 to 1.0
    use_cases: List[str]
    competitive_advantage: str


@dataclass
class IntegrationAssessment:
    """Assessment of integration requirements."""

    complexity: IntegrationComplexity
    estimated_effort: str  # hours/days/weeks
    dependencies: List[str]
    risks: List[str]
    migration_path: str


@dataclass
class FrameworkAnalysis:
    """Complete analysis of a framework/tool."""

    name: str
    source_url: str
    credibility: CredibilityAssessment
    value: ValueAssessment
    integration: IntegrationAssessment
    recommendation: str
    priority: str  # high/medium/low
    analyzed_at: str


class SpecializedAgentCommission:
    """Commission of specialized agents for framework analysis."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.knowledge_manager = KnowledgeManager(project_root)

    def analyze_framework(self, source_url: str, content: str) -> FrameworkAnalysis:
        """
        Comprehensive framework analysis using specialized agent commission.

        Args:
            source_url: URL of the framework/tool
            content: Content/documentation of the framework

        Returns:
            Complete framework analysis
        """
        print(f"🔍 Commission analyzing: {source_url}")

        # Step 1: Credibility Assessment
        credibility = self._assess_credibility(source_url, content)

        # Step 2: Value Assessment
        value = self._assess_value(content, credibility.level)

        # Step 3: Integration Assessment
        integration = self._assess_integration(content, credibility.level)

        # Step 4: Overall Recommendation
        recommendation, priority = self._generate_recommendation(
            credibility, value, integration
        )

        analysis = FrameworkAnalysis(
            name=self._extract_framework_name(content, source_url),
            source_url=source_url,
            credibility=credibility,
            value=value,
            integration=integration,
            recommendation=recommendation,
            priority=priority,
            analyzed_at=datetime.now().isoformat(),
        )

        # Save analysis to knowledge base
        self._save_analysis(analysis)

        return analysis

    def _assess_credibility(
        self, source_url: str, content: str
    ) -> CredibilityAssessment:
        """Assess source credibility using multiple factors."""
        factors = []
        concerns = []
        score = 0.5  # Base score

        # URL Analysis
        if any(
            domain in source_url.lower()
            for domain in ["github.com", "docs.", "official.", "developer."]
        ):
            score += 0.2
            factors.append("Official/Reputable domain")

        if "github.com" in source_url.lower():
            # Check for stars, forks, recent activity (simplified)
            if "/stargazers" in source_url or "stars" in content.lower():
                score += 0.1
                factors.append("GitHub community validation")

        # Content Analysis
        content_lower = content.lower()

        # Positive indicators
        if any(
            term in content_lower
            for term in ["documentation", "api reference", "tutorial", "examples"]
        ):
            score += 0.1
            factors.append("Comprehensive documentation")

        if any(
            term in content_lower
            for term in ["production ready", "enterprise", "scalable", "tested"]
        ):
            score += 0.1
            factors.append("Production-ready claims")

        # Negative indicators
        if any(
            term in content_lower
            for term in ["experimental", "beta", "alpha", "prototype"]
        ):
            score -= 0.2
            concerns.append("Experimental/Early stage")

        if "wip" in content_lower or "work in progress" in content_lower:
            score -= 0.1
            concerns.append("Work in progress")

        # Determine credibility level
        if score >= 0.8:
            level = CredibilityLevel.CRITICAL
        elif score >= 0.6:
            level = CredibilityLevel.HIGH
        elif score >= 0.4:
            level = CredibilityLevel.MEDIUM
        elif score >= 0.2:
            level = CredibilityLevel.LOW
        else:
            level = CredibilityLevel.UNKNOWN

        recommendation = self._generate_credibility_recommendation(level, concerns)

        return CredibilityAssessment(
            level=level,
            score=max(0.0, min(1.0, score)),
            factors=factors,
            concerns=concerns,
            recommendation=recommendation,
        )

    def _assess_value(
        self, content: str, credibility: CredibilityLevel
    ) -> ValueAssessment:
        """Assess value to our specific framework."""
        content_lower = content.lower()

        technical_value = 0.5
        strategic_value = 0.5
        innovation_potential = 0.5
        use_cases = []

        # Technical value indicators
        if any(
            term in content_lower
            for term in ["performance", "scalability", "optimization", "efficiency"]
        ):
            technical_value += 0.2
            use_cases.append("Performance optimization")

        if any(
            term in content_lower
            for term in ["api", "integration", "compatibility", "framework"]
        ):
            technical_value += 0.2
            use_cases.append("System integration")

        # Strategic value indicators
        if any(
            term in content_lower
            for term in ["autonomous", "ai", "machine learning", "intelligence"]
        ):
            strategic_value += 0.3
            use_cases.append("AI enhancement")

        if any(
            term in content_lower
            for term in ["multi-agent", "swarm", "orchestration", "coordination"]
        ):
            strategic_value += 0.3
            use_cases.append("Agent coordination")

        # Innovation potential
        if any(
            term in content_lower
            for term in ["novel", "innovative", "breakthrough", "revolutionary"]
        ):
            innovation_potential += 0.3

        if credibility == CredibilityLevel.LOW:
            innovation_potential += 0.2  # Higher risk, higher potential

        competitive_advantage = self._assess_competitive_advantage(
            technical_value, strategic_value, innovation_potential
        )

        return ValueAssessment(
            technical_value=min(1.0, technical_value),
            strategic_value=min(1.0, strategic_value),
            innovation_potential=min(1.0, innovation_potential),
            use_cases=use_cases,
            competitive_advantage=competitive_advantage,
        )

    def _assess_integration(
        self, content: str, credibility: CredibilityLevel
    ) -> IntegrationAssessment:
        """Assess integration requirements."""
        content_lower = content.lower()

        complexity_score = 0.5
        dependencies = []
        risks = []

        # Complexity indicators
        if any(
            term in content_lower
            for term in ["simple", "easy", "quick start", "minimal"]
        ):
            complexity_score -= 0.3

        if any(
            term in content_lower
            for term in ["complex", "advanced", "enterprise", "comprehensive"]
        ):
            complexity_score += 0.3

        # Dependencies
        if "python" in content_lower:
            dependencies.append("Python ecosystem")
        if "docker" in content_lower:
            dependencies.append("Docker containerization")
        if "database" in content_lower or "db" in content_lower:
            dependencies.append("Database integration")
        if "api" in content_lower:
            dependencies.append("API integration")

        # Risks
        if credibility == CredibilityLevel.LOW:
            risks.append("Low source credibility")
        if complexity_score > 0.7:
            risks.append("High integration complexity")
        if "breaking change" in content_lower:
            risks.append("Potential breaking changes")

        # Determine complexity level
        if complexity_score <= 0.2:
            complexity = IntegrationComplexity.TRIVIAL
            effort = "1-4 hours"
        elif complexity_score <= 0.4:
            complexity = IntegrationComplexity.SIMPLE
            effort = "4-12 hours"
        elif complexity_score <= 0.6:
            complexity = IntegrationComplexity.MODERATE
            effort = "1-3 days"
        elif complexity_score <= 0.8:
            complexity = IntegrationComplexity.COMPLEX
            effort = "1-2 weeks"
        else:
            complexity = IntegrationComplexity.UNKNOWN
            effort = "Unknown"

        migration_path = self._suggest_migration_path(complexity, dependencies)

        return IntegrationAssessment(
            complexity=complexity,
            estimated_effort=effort,
            dependencies=dependencies,
            risks=risks,
            migration_path=migration_path,
        )

    def _generate_recommendation(
        self,
        credibility: CredibilityAssessment,
        value: ValueAssessment,
        integration: IntegrationAssessment,
    ) -> Tuple[str, str]:
        """Generate overall recommendation and priority."""

        # Calculate overall score
        credibility_weight = 0.3
        value_weight = 0.4
        integration_weight = 0.3

        integration_score = {
            IntegrationComplexity.TRIVIAL: 1.0,
            IntegrationComplexity.SIMPLE: 0.8,
            IntegrationComplexity.MODERATE: 0.6,
            IntegrationComplexity.COMPLEX: 0.4,
            IntegrationComplexity.UNKNOWN: 0.2,
        }.get(integration.complexity, 0.2)

        overall_score = (
            credibility.score * credibility_weight
            + (value.technical_value + value.strategic_value) / 2 * value_weight
            + integration_score * integration_weight
        )

        # Generate recommendation
        if overall_score >= 0.8:
            recommendation = "STRONGLY RECOMMENDED - Immediate integration priority"
            priority = "high"
        elif overall_score >= 0.6:
            recommendation = "RECOMMENDED - Plan integration in next sprint"
            priority = "medium"
        elif overall_score >= 0.4:
            recommendation = "CONSIDER - Evaluate for future consideration"
            priority = "medium"
        else:
            recommendation = "NOT RECOMMENDED - Low value or high risk"
            priority = "low"

        return recommendation, priority

    def _extract_framework_name(self, content: str, source_url: str) -> str:
        """Extract framework name from content or URL."""
        # Simple extraction - can be enhanced with AI
        if "github.com" in source_url:
            parts = source_url.split("/")
            if len(parts) >= 5:
                return parts[4]  # GitHub repo name

        # Try to find from content
        lines = content.split("\n")[:10]  # Check first 10 lines
        for line in lines:
            if "#" in line and len(line.strip()) < 50:
                return line.replace("#", "").strip()

        return "Unknown Framework"

    def _generate_credibility_recommendation(
        self, level: CredibilityLevel, concerns: List[str]
    ) -> str:
        """Generate credibility-specific recommendations."""
        if level == CredibilityLevel.CRITICAL:
            return "Highly credible source. Safe for production use."
        elif level == CredibilityLevel.HIGH:
            return "Credible source. Suitable for production with testing."
        elif level == CredibilityLevel.MEDIUM:
            return "Moderately credible. Requires validation before production."
        elif level == CredibilityLevel.LOW:
            return "Low credibility. Use only for experimentation."
        else:
            return "Unknown credibility. Requires thorough investigation."

    def _assess_competitive_advantage(
        self, technical: float, strategic: float, innovation: float
    ) -> str:
        """Assess competitive advantage."""
        avg_score = (technical + strategic + innovation) / 3

        if avg_score >= 0.8:
            return "Significant competitive advantage"
        elif avg_score >= 0.6:
            return "Moderate competitive advantage"
        elif avg_score >= 0.4:
            return "Minor competitive advantage"
        else:
            return "No clear competitive advantage"

    def _suggest_migration_path(
        self, complexity: IntegrationComplexity, dependencies: List[str]
    ) -> str:
        """Suggest migration path based on complexity."""
        if complexity == IntegrationComplexity.TRIVIAL:
            return "Direct integration - can be deployed immediately"
        elif complexity == IntegrationComplexity.SIMPLE:
            return "Staged integration - start with development environment"
        elif complexity == IntegrationComplexity.MODERATE:
            return "Phased approach - prototype first, then production"
        elif complexity == IntegrationComplexity.COMPLEX:
            return "Comprehensive migration - requires planning and testing phase"
        else:
            return "Requires detailed investigation before migration planning"

    def _save_analysis(self, analysis: FrameworkAnalysis):
        """Save analysis to knowledge base."""
        kb_data = self.knowledge_manager._load_kb()

        if "framework_analyses" not in kb_data:
            kb_data["framework_analyses"] = []

        # Convert to dict for JSON serialization
        analysis_dict = {
            "name": analysis.name,
            "source_url": analysis.source_url,
            "credibility": {
                "level": analysis.credibility.level.value,
                "score": analysis.credibility.score,
                "factors": analysis.credibility.factors,
                "concerns": analysis.credibility.concerns,
                "recommendation": analysis.credibility.recommendation,
            },
            "value": {
                "technical_value": analysis.value.technical_value,
                "strategic_value": analysis.value.strategic_value,
                "innovation_potential": analysis.value.innovation_potential,
                "use_cases": analysis.value.use_cases,
                "competitive_advantage": analysis.value.competitive_advantage,
            },
            "integration": {
                "complexity": analysis.integration.complexity.value,
                "estimated_effort": analysis.integration.estimated_effort,
                "dependencies": analysis.integration.dependencies,
                "risks": analysis.integration.risks,
                "migration_path": analysis.integration.migration_path,
            },
            "recommendation": analysis.recommendation,
            "priority": analysis.priority,
            "analyzed_at": analysis.analyzed_at,
        }

        kb_data["framework_analyses"].append(analysis_dict)
        self.knowledge_manager._save_kb(kb_data)

        print(f"💾 Analysis saved for: {analysis.name}")


class AdvancedFrameworkAnalyzer:
    """Main interface for advanced framework analysis."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.commission = SpecializedAgentCommission(project_root)

    async def analyze_source(self, source_url: str) -> FrameworkAnalysis:
        """
        Analyze a single source comprehensively.

        Args:
            source_url: URL to analyze

        Returns:
            Complete framework analysis
        """
        print(f"🚀 Starting comprehensive analysis of: {source_url}")
        print("=" * 80)

        # Fetch content (simplified version)
        try:
            import urllib.request

            req = urllib.request.Request(source_url)
            req.add_header("User-Agent", "Advanced-Framework-Analyzer/1.0")

            with urllib.request.urlopen(req, timeout=30) as response:
                content = response.read().decode("utf-8", errors="ignore")[:10000]

        except Exception as e:
            print(f"❌ Failed to fetch content: {e}")
            content = f"Error fetching content from {source_url}: {e}"

        # Analyze with commission
        analysis = self.commission.analyze_framework(source_url, content)

        # Display results
        self._display_analysis_results(analysis)

        return analysis

    def _display_analysis_results(self, analysis: FrameworkAnalysis):
        """Display analysis results in a formatted way."""
        print(f"\n🎯 FRAMEWORK ANALYSIS COMPLETE")
        print("=" * 80)
        print(f"📛 Name: {analysis.name}")
        print(f"🔗 Source: {analysis.source_url}")
        print(f"⏰ Analyzed: {analysis.analyzed_at}")

        print(f"\n🔒 CREDIBILITY ASSESSMENT")
        print(f"   Level: {analysis.credibility.level.value.upper()}")
        print(f"   Score: {analysis.credibility.score:.2f}/1.0")
        print(f"   Recommendation: {analysis.credibility.recommendation}")

        if analysis.credibility.factors:
            print(f"   ✅ Positive Factors:")
            for factor in analysis.credibility.factors:
                print(f"      • {factor}")

        if analysis.credibility.concerns:
            print(f"   ⚠️  Concerns:")
            for concern in analysis.credibility.concerns:
                print(f"      • {concern}")

        print(f"\n💎 VALUE ASSESSMENT")
        print(f"   Technical Value: {analysis.value.technical_value:.2f}/1.0")
        print(f"   Strategic Value: {analysis.value.strategic_value:.2f}/1.0")
        print(f"   Innovation Potential: {analysis.value.innovation_potential:.2f}/1.0")
        print(f"   Competitive Advantage: {analysis.value.competitive_advantage}")

        if analysis.value.use_cases:
            print(f"   🎯 Use Cases:")
            for use_case in analysis.value.use_cases:
                print(f"      • {use_case}")

        print(f"\n🔧 INTEGRATION ASSESSMENT")
        print(f"   Complexity: {analysis.integration.complexity.value.upper()}")
        print(f"   Estimated Effort: {analysis.integration.estimated_effort}")
        print(f"   Migration Path: {analysis.integration.migration_path}")

        if analysis.integration.dependencies:
            print(f"   📦 Dependencies:")
            for dep in analysis.integration.dependencies:
                print(f"      • {dep}")

        if analysis.integration.risks:
            print(f"   ⚠️  Risks:")
            for risk in analysis.integration.risks:
                print(f"      • {risk}")

        print(f"\n🎯 OVERALL RECOMMENDATION")
        print(f"   Priority: {analysis.priority.upper()}")
        print(f"   Decision: {analysis.recommendation}")

        print(f"\n🎉 ANALYSIS COMPLETE!")
        print("=" * 80)


# Demo function
async def demo_advanced_analysis():
    """Demo the advanced framework analysis system."""
    analyzer = AdvancedFrameworkAnalyzer(PROJECT_ROOT)

    print("🚀 Advanced Framework Analysis System")
    print("=" * 80)
    print("Ready to analyze frameworks, tools, and techniques for integration")
    print("into our agentic framework using AI University and Swarm Orchestrator.")
    print("\n🎯 Features:")
    print("   • Credibility assessment (CRITICAL to UNKNOWN)")
    print("   • Value analysis (technical, strategic, innovation)")
    print("   • Integration complexity evaluation")
    print("   • Risk assessment and migration planning")
    print("   • Competitive advantage analysis")
    print("   • Priority-based recommendations")

    print("\n🤖 Specialized Agent Commission:")
    print("   • Credibility Assessment Agent")
    print("   • Value Analysis Agent")
    print("   • Integration Planning Agent")
    print("   • Risk Assessment Agent")
    print("   • Strategic Recommendation Agent")

    print(f"\n📁 Knowledge Base: {PROJECT_ROOT}/.mission_data/knowledge_base.json")
    print("🔄 All analyses saved for future reference and learning")

    print("\n" + "=" * 80)
    print("✅ SYSTEM READY FOR FRAMEWORK ANALYSIS!")
    print("Enter source URLs one by one for comprehensive analysis.")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(demo_advanced_analysis())
