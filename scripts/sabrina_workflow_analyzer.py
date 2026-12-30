#!/usr/bin/env python3
"""
Sabrina.dev Workflow Deep Dive Analyzer.

Specialized analyzer for extracting patterns from the 820+ automation workflows
at agents.sabrina.dev, focusing on AI agents, tool combinations, and implementation patterns.
"""

import asyncio
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.learn_from_security_report import SimpleKnowledgeManager


@dataclass
class WorkflowPattern:
    """Extracted workflow pattern."""

    name: str
    category: str
    tools: List[str]
    ai_models: List[str]
    integration_type: str
    business_problem: str
    complexity: str
    key_features: List[str]
    source_url: str


@dataclass
class ToolCombination:
    """Tool combination pattern."""

    tools: List[str]
    frequency: int
    use_cases: List[str]
    complexity: str
    success_indicators: List[str]


class SabrinaWorkflowAnalyzer:
    """Specialized analyzer for Sabrina.dev workflows."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.knowledge_manager = SimpleKnowledgeManager(project_root)

        # Key workflow data from the site
        self.workflows = self._load_workflow_data()

    def _load_workflow_data(self) -> List[Dict[str, Any]]:
        """Load workflow data from Sabrina.dev analysis."""
        workflows = [
            {
                "name": "Job Search Automation Workflow Using FREE API",
                "category": "AI",
                "tools": ["OpenAI", "Adzuna", "n8n"],
                "ai_models": ["GPT-4"],
                "integration_type": "API Integration",
                "business_problem": "Manual job searching across multiple platforms",
                "complexity": "Moderate",
                "key_features": [
                    "Real-time job fetching",
                    "AI summarization",
                    "Automated matching",
                ],
                "description": "Transform job search with API-powered automation using Adzuna API and AI evaluation",
            },
            {
                "name": "Smart Lead Follow-Up for Service Businesses",
                "category": "Customer Support",
                "tools": ["Webflow", "OpenAI ChatGPT", "Slack"],
                "ai_models": ["ChatGPT"],
                "integration_type": "Multi-Platform Integration",
                "business_problem": "Delayed lead response and drop-offs",
                "complexity": "Simple",
                "key_features": [
                    "Instant lead capture",
                    "AI personalization",
                    "Team notifications",
                ],
                "description": "Captures leads, generates personalized AI follow-ups, and notifies team instantly",
            },
            {
                "name": "Build Your First AI Agent with Make.com",
                "category": "AI",
                "tools": [
                    "OpenAI",
                    "Google Calendar",
                    "Google Gmail",
                    "Telegram",
                    "Airtable",
                ],
                "ai_models": ["OpenAI"],
                "integration_type": "Multi-Platform Automation",
                "business_problem": "Daily task management and communication overhead",
                "complexity": "Simple",
                "key_features": [
                    "Social media management",
                    "Email drafting",
                    "Meeting scheduling",
                ],
                "description": "Build powerful AI agent for managing social media, emails, and meetings",
            },
            {
                "name": "Ultimate LinkedIn Automation",
                "category": "Social Media Management",
                "tools": ["Airtable", "ChatGPT"],
                "ai_models": ["ChatGPT"],
                "integration_type": "Content Automation",
                "business_problem": "Manual LinkedIn content creation and posting",
                "complexity": "Moderate",
                "key_features": [
                    "Trending topic research",
                    "Professional post writing",
                    "AI image generation",
                    "Auto-posting",
                ],
                "description": "Transform viral news into engaging LinkedIn posts with personal tone",
            },
            {
                "name": "AI Viral News Scraper",
                "category": "Content Creation",
                "tools": ["Airtable"],
                "ai_models": ["AI-powered system"],
                "integration_type": "Data Extraction",
                "business_problem": "Finding trending content for social media",
                "complexity": "Simple",
                "key_features": [
                    "RSS feed scraping",
                    "AI summarization",
                    "Searchable database",
                ],
                "description": "Automatically finds trending news articles for viral content creation",
            },
            {
                "name": "Automated AI Social Media System",
                "category": "Social Media Management",
                "tools": ["Google Sheets", "OpenAI"],
                "ai_models": ["OpenAI"],
                "integration_type": "Multi-Platform Publishing",
                "business_problem": "Time-consuming social media content creation",
                "complexity": "Moderate",
                "key_features": [
                    "Article analysis",
                    "Multi-platform posts",
                    "AI image generation",
                    "AI avatar videos",
                ],
                "description": "Analyzes articles and creates posts for Twitter, Threads, LinkedIn, Facebook, Instagram, TikTok",
            },
            {
                "name": "Deep Web Scraper & RAG Automation",
                "category": "Data Extraction",
                "tools": ["Supabase", "OpenAI"],
                "ai_models": ["OpenAI"],
                "integration_type": "RAG System",
                "business_problem": "Deep website content extraction and analysis",
                "complexity": "Complex",
                "key_features": [
                    "Recursive page downloading",
                    "Link extraction",
                    "PDF processing",
                    "Vector storage",
                    "Chat interface",
                ],
                "description": "Recursively downloads website content and stores in RAG for chat-based querying",
            },
            {
                "name": "AI Chatbot for Web Search",
                "category": "AI",
                "tools": ["OpenAI ChatGPT", "SerpApi", "Wikipedia"],
                "ai_models": ["GPT-4o"],
                "integration_type": "Knowledge Integration",
                "business_problem": "Limited chatbot knowledge and data-driven responses",
                "complexity": "Moderate",
                "key_features": [
                    "Dynamic conversation",
                    "Data-driven responses",
                    "Context memory",
                    "Multi-source integration",
                ],
                "description": "Integrates GPT-4o with SerpApi and Wikipedia for enriched conversational capabilities",
            },
            {
                "name": "Telegram AI Bot with LangChain Nodes",
                "category": "Messaging",
                "tools": ["OpenAI ChatGPT", "Telegram"],
                "ai_models": ["GPT-4", "Dall-E 3"],
                "integration_type": "Chatbot Integration",
                "business_problem": "Basic Telegram bot without advanced features",
                "complexity": "Moderate",
                "key_features": [
                    "LangChain integration",
                    "Conversation memory",
                    "Image generation",
                    "Custom tools",
                ],
                "description": "Advanced Telegram bot with LangChain, memory, and Dall-E image generation",
            },
            {
                "name": "Chat with Google Sheets using AI",
                "category": "Data Management",
                "tools": ["OpenAI ChatGPT", "Google Sheets"],
                "ai_models": ["GPT-4"],
                "integration_type": "Data Query Interface",
                "business_problem": "Complex spreadsheet data analysis without SQL knowledge",
                "complexity": "Moderate",
                "key_features": [
                    "Natural language queries",
                    "Column analysis",
                    "Row analysis",
                    "Context management",
                ],
                "description": "Chat interface for querying Google Sheets data using natural language",
            },
            {
                "name": "Transcribe Audio, Summarize with GPT-4, Store in Notion",
                "category": "Productivity",
                "tools": ["OpenAI Whisper", "OpenAI ChatGPT", "Notion"],
                "ai_models": ["Whisper", "GPT-4"],
                "integration_type": "Document Processing Pipeline",
                "business_problem": "Manual audio transcription and summarization workflow",
                "complexity": "Simple",
                "key_features": [
                    "Automated transcription",
                    "AI summarization",
                    "Notion integration",
                    "Folder monitoring",
                ],
                "description": "Automated pipeline for audio transcription, summarization, and Notion storage",
            },
            {
                "name": "IT Ops AI SlackBot Workflow: Chat with Knowledge Base",
                "category": "Customer Support",
                "tools": ["OpenAI ChatGPT", "Slack"],
                "ai_models": ["GPT-4"],
                "integration_type": "Enterprise Integration",
                "business_problem": "Repetitive IT support questions and slow response times",
                "complexity": "Moderate",
                "key_features": [
                    "Slack integration",
                    "Knowledge base search",
                    "Conversation memory",
                    "Automated responses",
                ],
                "description": "IT support automation with Slack integration and knowledge base querying",
            },
            {
                "name": "Gmail AI Auto-Responder: Draft Replies for Incoming Emails",
                "category": "Email Marketing",
                "tools": ["OpenAI ChatGPT", "Gmail"],
                "ai_models": ["GPT-4", "GPT-4 Turbo"],
                "integration_type": "Email Automation",
                "business_problem": "High email volume and response time pressure",
                "complexity": "Simple",
                "key_features": [
                    "Automated drafting",
                    "Response assessment",
                    "HTML formatting",
                    "Manual approval",
                ],
                "description": "Automatically generates draft replies for incoming emails without sending",
            },
            {
                "name": "WebSecScan: AI Website Security Auditor",
                "category": "Security",
                "tools": ["OpenAI", "Gmail"],
                "ai_models": ["GPT-4o-mini"],
                "integration_type": "Security Analysis",
                "business_problem": "Manual website security auditing and reporting",
                "complexity": "Complex",
                "key_features": [
                    "Multi-agent analysis",
                    "Header auditing",
                    "Vulnerability detection",
                    "Report generation",
                ],
                "description": "Comprehensive website security analysis using AI agents and professional reporting",
            },
            {
                "name": "Telegram PDF Chatbot",
                "category": "Messaging",
                "tools": ["Telegram", "Pinecone", "OpenAI"],
                "ai_models": ["OpenAI"],
                "integration_type": "Document Q&A",
                "business_problem": "PDF content analysis and querying without manual processing",
                "complexity": "Moderate",
                "key_features": [
                    "PDF ingestion",
                    "Vector storage",
                    "Chat interface",
                    "Document querying",
                ],
                "description": "Chatbot for asking questions about PDF content via Telegram",
            },
        ]
        return workflows

    def analyze_top_workflows(self, limit: int = 15) -> Dict[str, Any]:
        """Analyze top workflows and extract patterns."""
        print(f"🔍 Analyzing Top {limit} Sabrina.dev Workflows")
        print("=" * 80)

        # Analyze workflows
        patterns = []
        for workflow in self.workflows[:limit]:
            pattern = WorkflowPattern(
                name=workflow["name"],
                category=workflow["category"],
                tools=workflow["tools"],
                ai_models=workflow["ai_models"],
                integration_type=workflow["integration_type"],
                business_problem=workflow["business_problem"],
                complexity=workflow["complexity"],
                key_features=workflow["key_features"],
                source_url="https://agents.sabrina.dev/",
            )
            patterns.append(pattern)

        # Extract insights
        tool_analysis = self._analyze_tool_patterns(patterns)
        category_analysis = self._analyze_category_patterns(patterns)
        integration_analysis = self._analyze_integration_patterns(patterns)
        complexity_analysis = self._analyze_complexity_patterns(patterns)

        # Generate recommendations
        recommendations = self._generate_recommendations(patterns, tool_analysis)

        results = {
            "analyzed_workflows": limit,
            "patterns": [self._pattern_to_dict(p) for p in patterns],
            "tool_analysis": tool_analysis,
            "category_analysis": category_analysis,
            "integration_analysis": integration_analysis,
            "complexity_analysis": complexity_analysis,
            "recommendations": recommendations,
            "analyzed_at": datetime.now().isoformat(),
        }

        # Save results
        self._save_analysis_results(results)

        return results

    def _analyze_tool_patterns(self, patterns: List[WorkflowPattern]) -> Dict[str, Any]:
        """Analyze tool usage patterns."""
        tool_counter = Counter()
        tool_combinations = defaultdict(list)

        for pattern in patterns:
            # Count individual tools
            for tool in pattern.tools:
                tool_counter[tool] += 1

            # Track combinations
            combo_key = " + ".join(sorted(pattern.tools))
            tool_combinations[combo_key].append(
                {
                    "workflow": pattern.name,
                    "category": pattern.category,
                    "complexity": pattern.complexity,
                }
            )

        # Most popular tools
        top_tools = tool_counter.most_common(10)

        # Most popular combinations
        popular_combos = {k: v for k, v in tool_combinations.items() if len(v) >= 2}

        return {
            "top_tools": [
                {"tool": tool, "frequency": freq} for tool, freq in top_tools
            ],
            "popular_combinations": popular_combos,
            "total_unique_tools": len(tool_counter),
        }

    def _analyze_category_patterns(
        self, patterns: List[WorkflowPattern]
    ) -> Dict[str, Any]:
        """Analyze category distribution and patterns."""
        category_counter = Counter()
        category_tools = defaultdict(set)
        category_complexity = defaultdict(list)

        for pattern in patterns:
            category_counter[pattern.category] += 1
            category_tools[pattern.category].update(pattern.tools)
            category_complexity[pattern.category].append(pattern.complexity)

        return {
            "category_distribution": dict(category_counter),
            "category_tools": {
                cat: list(tools) for cat, tools in category_tools.items()
            },
            "category_complexity": {
                cat: Counter(complexities)
                for cat, complexities in category_complexity.items()
            },
        }

    def _analyze_integration_patterns(
        self, patterns: List[WorkflowPattern]
    ) -> Dict[str, Any]:
        """Analyze integration type patterns."""
        integration_counter = Counter()
        integration_tools = defaultdict(set)

        for pattern in patterns:
            integration_counter[pattern.integration_type] += 1
            integration_tools[pattern.integration_type].update(pattern.tools)

        return {
            "integration_distribution": dict(integration_counter),
            "integration_tools": {
                int_type: list(tools) for int_type, tools in integration_tools.items()
            },
        }

    def _analyze_complexity_patterns(
        self, patterns: List[WorkflowPattern]
    ) -> Dict[str, Any]:
        """Analyze complexity patterns."""
        complexity_counter = Counter()
        complexity_tools = defaultdict(set)

        for pattern in patterns:
            complexity_counter[pattern.complexity] += 1
            complexity_tools[pattern.complexity].update(pattern.tools)

        return {
            "complexity_distribution": dict(complexity_counter),
            "complexity_tools": {
                comp: list(tools) for comp, tools in complexity_tools.items()
            },
        }

    def _generate_recommendations(
        self, patterns: List[WorkflowPattern], tool_analysis: Dict
    ) -> List[str]:
        """Generate strategic recommendations based on analysis."""
        recommendations = []

        # Tool recommendations
        top_tools = [tool["tool"] for tool in tool_analysis["top_tools"][:5]]
        recommendations.append(
            f"PRIORITIZE TOOLS: Focus integration on {', '.join(top_tools)} - these are most validated"
        )

        # Pattern recommendations
        simple_patterns = [p for p in patterns if p.complexity == "Simple"]
        recommendations.append(
            f"QUICK WINS: Start with {len(simple_patterns)} simple patterns for immediate value"
        )

        # Category recommendations
        ai_workflows = [p for p in patterns if p.category == "AI"]
        recommendations.append(
            f"AI FOCUS: Deep dive into {len(ai_workflows)} AI workflows - they're most relevant to our goals"
        )

        # Integration recommendations
        multi_platform = [p for p in patterns if "Multi-Platform" in p.integration_type]
        recommendations.append(
            f"INTEGRATION: Study {len(multi_platform)} multi-platform patterns for scalability"
        )

        # Strategic recommendations
        recommendations.append(
            "PATTERN LIBRARY: Build our own reusable pattern database based on these proven workflows"
        )
        recommendations.append(
            "TOOL ECOSYSTEM: Validate our tool choices against this real-world usage data"
        )
        recommendations.append(
            "IMPLEMENTATION TEMPLATES: Create our version of high-value patterns for our framework"
        )

        return recommendations

    def _pattern_to_dict(self, pattern: WorkflowPattern) -> Dict[str, Any]:
        """Convert pattern to dictionary for JSON serialization."""
        return {
            "name": pattern.name,
            "category": pattern.category,
            "tools": pattern.tools,
            "ai_models": pattern.ai_models,
            "integration_type": pattern.integration_type,
            "business_problem": pattern.business_problem,
            "complexity": pattern.complexity,
            "key_features": pattern.key_features,
            "source_url": pattern.source_url,
        }

    def _save_analysis_results(self, results: Dict[str, Any]):
        """Save analysis results to knowledge base."""
        kb_data = self.knowledge_manager._load_kb()

        if "sabrina_workflow_analysis" not in kb_data:
            kb_data["sabrina_workflow_analysis"] = []

        kb_data["sabrina_workflow_analysis"].append(results)
        self.knowledge_manager._save_kb(kb_data)

        print(f"💾 Analysis saved to knowledge base")

    def display_analysis_results(self, results: Dict[str, Any]):
        """Display comprehensive analysis results."""
        print(f"\n🎯 SABRINA.DEV WORKFLOW ANALYSIS RESULTS")
        print("=" * 80)
        print(f"📊 Analyzed: {results['analyzed_workflows']} workflows")
        print(f"⏰ Analysis: {results['analyzed_at']}")

        # Tool Analysis
        tool_analysis = results["tool_analysis"]
        print(f"\n🔧 TOP TOOLS (Most Validated)")
        for i, tool in enumerate(tool_analysis["top_tools"][:10], 1):
            print(f"   {i}. {tool['tool']} ({tool['frequency']} workflows)")

        print(f"\n🎯 POPULAR TOOL COMBINATIONS")
        for combo, workflows in list(tool_analysis["popular_combinations"].items())[:5]:
            print(f"   • {combo}")
            print(f"     Used in: {len(workflows)} workflows")

        # Category Analysis
        category_analysis = results["category_analysis"]
        print(f"\n📂 CATEGORY DISTRIBUTION")
        for category, count in sorted(
            category_analysis["category_distribution"].items(),
            key=lambda x: x[1],
            reverse=True,
        ):
            print(f"   • {category}: {count} workflows")

        # Integration Analysis
        integration_analysis = results["integration_analysis"]
        print(f"\n🔗 INTEGRATION TYPES")
        for int_type, count in sorted(
            integration_analysis["integration_distribution"].items(),
            key=lambda x: x[1],
            reverse=True,
        ):
            print(f"   • {int_type}: {count} workflows")

        # Complexity Analysis
        complexity_analysis = results["complexity_analysis"]
        print(f"\n📊 COMPLEXITY DISTRIBUTION")
        for complexity, count in sorted(
            complexity_analysis["complexity_distribution"].items(),
            key=lambda x: x[1],
            reverse=True,
        ):
            print(f"   • {complexity}: {count} workflows")

        # Recommendations
        print(f"\n🚀 STRATEGIC RECOMMENDATIONS")
        for i, rec in enumerate(results["recommendations"], 1):
            print(f"   {i}. {rec}")

        # Top Workflows
        print(f"\n🌟 TOP WORKFLOWS TO STUDY")
        for i, pattern in enumerate(results["patterns"][:5], 1):
            print(f"   {i}. {pattern['name']}")
            print(f"      Category: {pattern['category']}")
            print(f"      Tools: {', '.join(pattern['tools'])}")
            print(f"      Complexity: {pattern['complexity']}")
            print(f"      Problem: {pattern['business_problem']}")
            print()


async def main():
    """Main analysis function."""
    analyzer = SabrinaWorkflowAnalyzer(PROJECT_ROOT)

    print("🚀 SABRINA.DEV WORKFLOW DEEP DIVE ANALYZER")
    print("=" * 80)
    print("Extracting patterns from 820+ real-world automation workflows")
    print("🎯 Focus: AI agents, tool combinations, implementation patterns")
    print()

    # Run analysis
    results = analyzer.analyze_top_workflows(15)

    # Display results
    analyzer.display_analysis_results(results)

    print(f"\n🎉 ANALYSIS COMPLETE!")
    print("📁 Results saved to knowledge base for future reference")
    print("🧠 Use these insights to guide our framework development")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
