#!/usr/bin/env python3
"""
Interactive Framework Analysis Interface.

Interactive command-line interface for analyzing frameworks, tools,
and techniques one by one using the Advanced Framework Analyzer.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.advanced_framework_analyzer import AdvancedFrameworkAnalyzer


class InteractiveAnalysisSession:
    """Interactive session for framework analysis."""

    def __init__(self):
        self.analyzer = AdvancedFrameworkAnalyzer(PROJECT_ROOT)
        self.analyzed_sources = []

    async def start_session(self):
        """Start interactive analysis session."""
        print("🎯 INTERACTIVE FRAMEWORK ANALYSIS SESSION")
        print("=" * 80)
        print("🚀 Welcome to the Advanced Framework Analysis System!")
        print("🤖 Using AI University + Harvester + Swarm Orchestrator")
        print("📊 Each source will be analyzed by our Specialized Agent Commission")
        print()

        print("🎯 What we analyze for each source:")
        print("   🔒 Credibility Assessment (CRITICAL → UNKNOWN)")
        print("   💎 Value Analysis (Technical, Strategic, Innovation)")
        print("   🔧 Integration Complexity (TRIVIAL → COMPLEX)")
        print("   ⚠️  Risk Assessment & Migration Planning")
        print("   🏆 Competitive Advantage Analysis")
        print("   🎯 Priority-Based Recommendations")
        print()

        print("📁 Results saved to: .mission_data/knowledge_base.json")
        print("🔄 All analyses contribute to system learning")
        print()

        await self._analyze_sources_interactively()

    async def _analyze_sources_interactively(self):
        """Interactive source analysis loop."""
        while True:
            print("🎯 Enter a source URL to analyze (or 'quit' to exit):")
            print("Examples:")
            print("   • https://git1file.com/langchain-ai/langchain")
            print("   • https://docs.streamlit.io/")
            print("   • https://fastapi.tiangolo.com/")
            print()

            source_url = input("🔗 Source URL: ").strip()

            if source_url.lower() in ["quit", "exit", "q"]:
                await self._show_session_summary()
                break

            if not source_url or not source_url.startswith(("http://", "https://")):
                print("❌ Please enter a valid URL starting with http:// or https://")
                continue

            print(f"\n🚀 Analyzing: {source_url}")
            print("⏳ This may take a moment while our Agent Commission processes...")
            print()

            try:
                analysis = await self.analyzer.analyze_source(source_url)
                self.analyzed_sources.append(analysis)

                print(f"\n✅ Analysis complete for: {analysis.name}")
                print(f"🎯 Priority: {analysis.priority.upper()}")
                print(f"📊 Recommendation: {analysis.recommendation}")
                print()

                # Ask if user wants to continue
                continue_analysis = (
                    input("Analyze another source? (y/n): ").strip().lower()
                )
                if continue_analysis in ["n", "no", "quit", "exit"]:
                    await self._show_session_summary()
                    break

            except Exception as e:
                print(f"❌ Error analyzing source: {e}")
                print("Please try another URL or type 'quit' to exit.")
                continue

    async def _show_session_summary(self):
        """Show summary of analysis session."""
        print("\n" + "=" * 80)
        print("📊 SESSION SUMMARY")
        print("=" * 80)

        if not self.analyzed_sources:
            print("❌ No sources were analyzed in this session.")
            return

        print(f"🎯 Total Sources Analyzed: {len(self.analyzed_sources)}")
        print()

        # Group by priority
        high_priority = [s for s in self.analyzed_sources if s.priority == "high"]
        medium_priority = [s for s in self.analyzed_sources if s.priority == "medium"]
        low_priority = [s for s in self.analyzed_sources if s.priority == "low"]

        print("🚀 HIGH PRIORITY (Immediate Integration):")
        for source in high_priority:
            print(f"   • {source.name}")
            print(f"     {source.source_url}")
            print(f"     {source.recommendation}")
            print()

        print("⚡ MEDIUM PRIORITY (Plan Integration):")
        for source in medium_priority:
            print(f"   • {source.name}")
            print(f"     {source.source_url}")
            print(f"     {source.recommendation}")
            print()

        print("📝 LOW PRIORITY (Future Consideration):")
        for source in low_priority:
            print(f"   • {source.name}")
            print(f"     {source.source_url}")
            print(f"     {source.recommendation}")
            print()

        print("🎉 All analyses have been saved to your knowledge base!")
        print(
            "📚 Your AI University and Swarm Orchestrator can now learn from these insights."
        )
        print("🔄 The system will use these analyses for future decision-making.")
        print()
        print("✅ SESSION COMPLETE!")


async def main():
    """Main entry point."""
    session = InteractiveAnalysisSession()
    await session.start_session()


if __name__ == "__main__":
    asyncio.run(main())
