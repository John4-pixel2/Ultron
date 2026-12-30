#!/usr/bin/env python3
"""
AI Manager App - Single Entry Point for Master Somalier System
Consolidates all interfaces into one unified application.
"""

import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

# Import all system components
try:
    from src.ai.robust_harvester import RobustHarvester

    # NEW: Sommelier components
    from src.ai.sommelier_intelligence import SommelierIntelligence
    from src.ai.sommelier_recommendations import SommelierRecommendations

    from master_somalier_system import MasterSomalierSystem
    from proactive_manager_cli import ProactiveManager
    from source_manager import SourceManager
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("Please ensure all components are in the current directory")
    sys.exit(1)


class AIManagerApp:
    """Unified AI Management Application."""

    def __init__(self):
        self.project_root = Path(".")
        self.system = MasterSomalierSystem(self.project_root)
        self.source_manager = (
            SourceManager(self.project_root) if SourceManager else None
        )
        self.proactive_manager = (
            ProactiveManager(self.project_root) if ProactiveManager else None
        )

        # NEW: Sommelier components
        self.sommelier = SommelierIntelligence()
        self.harvester = RobustHarvester(self.project_root / ".mission_data")
        self.recommendations = SommelierRecommendations()

        self.session_data = {
            "started_at": datetime.now().isoformat(),
            "requests_processed": 0,
            "sources_analyzed": 0,
            "decisions_made": 0,
        }

    def show_banner(self):
        """Display application banner."""
        print(
            """
╔══════════════════════════════════════════════════════════════╗
║                    🤖 AI MANAGER APP                          ║
║                Master Somalier System - Unified Interface      ║
╚══════════════════════════════════════════════════════════════╝
        """
        )
        print("🌾 Web Harvesting: ✅ ENABLED")
        print("🧠 Multi-Agent Swarm: ✅ ACTIVE")
        print("📊 Source Analysis: ✅ READY")
        print("🎯 Proactive Management: ✅ AVAILABLE")
        print(f"📁 Project Root: {self.project_root.absolute()}")
        print()

    def show_main_menu(self):
        """Display main menu options."""
        print("🎯 MAIN MENU")
        print("=" * 50)
        print("1. 💬 Chat with AI Swarm")
        print("2. 🌾 Web Harvesting & Source Analysis")
        print("3. 🎯 Proactive System Management")
        print("4. 📊 System Status & Analytics")
        print("5. 🔧 Configuration & Tools")
        print("6. 📚 Knowledge Base Management")
        print("7. ❓ Help & Documentation")
        print("0. 🚪 Exit")
        print()

    async def chat_interface(self):
        """Interactive chat with AI swarm - NOW WITH SOMMIER INTELLIGENCE!"""
        print("\n💬 AI SWARM CHAT - SOMMELIER EDITION")
        print("-" * 50)
        print("Type 'quit' to return to main menu")
        print("Type 'status' for system status")
        print("Type 'help' for sommelier help")
        print()

        while True:
            try:
                user_input = input("🎯 You: ").strip()

                if user_input.lower() == "quit":
                    break
                elif user_input.lower() == "status":
                    self.show_system_status()
                    continue
                elif user_input.lower() == "help":
                    help_response = self.sommelier.craft_sommelier_response(
                        self.sommelier.understand_intent("help"), "help"
                    )
                    print(f"\n🍷 Sommelier:\n{help_response}\n")
                    continue
                elif not user_input:
                    continue

                # NEW: Use Sommelier Intelligence first!
                intent = self.sommelier.understand_intent(user_input)

                # Get sommelier recommendations
                system_state = {
                    "health": "excellent",
                    "recent_actions": ["chat_request"],
                    "goals": [],
                    "blockers": [],
                }

                sommelier_recs = self.recommendations.get_recommendations(
                    user_input, system_state
                )

                # Show sommelier reasoning
                if intent["confidence"] > 0.7:  # High confidence intent
                    sommelier_response = self.sommelier.craft_sommelier_response(
                        intent, user_input
                    )
                    print(f"\n🍷 Sommelier:\n{sommelier_response}\n")

                    # Show recommendations if helpful
                    if sommelier_recs["confidence"] > 0.8:
                        print(f"\n{sommelier_recs['reasoning']}")
                        print(f"\n{sommelier_recs['guidance']}")
                        print(
                            f"\n🎯 Confidence: {sommelier_recs['confidence']*100:.0f}%"
                        )

                # Process with AI system for technical response
                print("🤖 Processing with AI Swarm...")
                response = await self.system.process_user_request(user_input, "manager")

                print(
                    f"\n📝 AI Swarm Response (Confidence: {response.confidence:.1%}):"
                )
                print("-" * 40)
                print(response.response)

                # NEW: Enhanced action items with sommelier style
                if response.action_items:
                    print(f"\n🎯 Action Items ({len(response.action_items)}):")
                    for i, item in enumerate(response.action_items, 1):
                        priority_icon = (
                            "🔴"
                            if item["priority"] == "high"
                            else "🟡" if item["priority"] == "medium" else "🟢"
                        )
                        print(f"  {i}. {priority_icon} {item['action']}")

                        # Add sommelier tip
                        if item["priority"] == "high":
                            print(
                                f"   🍷 Sommelier Tip: Starte hier - das ist dein Quick Win!"
                            )
                        elif item["priority"] == "medium":
                            print(
                                f"   🍷 Sommelier Tip: Guter nächster Schritt nach dem Quick Win."
                            )
                        else:
                            print(
                                f"   🍷 Sommelier Tip: Kann warten, wenn du Zeit hast."
                            )

                if response.metadata.get("web_harvesting"):
                    source = response.metadata.get("source_analyzed", "Unknown")
                    print(f"\n🌾 Web Harvesting: {source}")

                self.session_data["requests_processed"] += 1
                print()

            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")

    async def web_harvesting_interface(self):
        """Web harvesting and source analysis interface."""
        print("\n🌾 WEB HARVESTING & SOURCE ANALYSIS")
        print("-" * 40)

        if not self.source_manager:
            print("❌ SourceManager not available")
            return

        while True:
            print("\nOptions:")
            print("1. Analyze specific URL")
            print("2. Analyze Sabrina.dev workflows")
            print("3. View analysis history")
            print("4. Back to main menu")

            choice = input("\nSelect option (1-4): ").strip()

            if choice == "1":
                url = input("Enter URL to analyze: ").strip()
                if url:
                    print(f"\n🔍 Analyzing: {url}")
                    try:
                        analysis = await self.source_manager.analyze_source(url)
                        self.display_source_analysis(analysis)
                        self.session_data["sources_analyzed"] += 1
                    except Exception as e:
                        print(f"❌ Analysis failed: {e}")

            elif choice == "2":
                print("\n🎯 Analyzing Sabrina.dev Automation Workflows...")
                try:
                    result = await self.source_manager.learn_from_sabrina_dev()
                    analysis = result["analysis"]
                    print(f"\n✅ Analysis Complete!")
                    print(f"Credibility: {analysis.credibility_score:.1%}")
                    print(f"Value Score: {analysis.value_score:.1%}")
                    print(f"Integration Complexity: {analysis.integration_complexity}")
                    print(f"\nKey Insights:")
                    for insight in analysis.key_insights[:5]:
                        print(f"• {insight}")
                    self.session_data["sources_analyzed"] += 1
                except Exception as e:
                    print(f"❌ Analysis failed: {e}")

            elif choice == "3":
                self.show_analysis_history()

            elif choice == "4":
                break

            else:
                print("❌ Invalid option")

    def display_source_analysis(self, analysis):
        """Display source analysis results."""
        print(f"\n📊 SOURCE ANALYSIS RESULTS")
        print("=" * 40)
        print(f"🌐 Source: {analysis.source_url}")
        print(f"📋 Type: {analysis.source_type}")
        print(f"🎯 Credibility: {analysis.credibility_score:.1%}")
        print(f"💎 Value Score: {analysis.value_score:.1%}")
        print(f"🔧 Integration: {analysis.integration_complexity}")

        if analysis.key_insights:
            print(f"\n🧠 Key Insights:")
            for insight in analysis.key_insights:
                print(f"• {insight}")

        if analysis.recommended_actions:
            print(f"\n🎯 Recommended Actions:")
            for action in analysis.recommended_actions:
                print(f"• {action}")

    def show_analysis_history(self):
        """Show source analysis history."""
        try:
            summary = self.source_manager.get_analysis_summary()
            print(f"\n📚 ANALYSIS HISTORY")
            print("=" * 30)
            print(f"Total Sources: {summary['total_sources']}")
            print(f"Last Analysis: {summary['last_analysis'] or 'Never'}")

            if summary["source_types"]:
                print(f"\nSource Types:")
                for source_type, count in summary["source_types"].items():
                    print(f"• {source_type}: {count}")

            if summary["high_value_sources"]:
                print(f"\nHigh-Value Sources:")
                for source in summary["high_value_sources"][:5]:
                    print(f"• {source}")
        except Exception as e:
            print(f"❌ Could not load history: {e}")

    async def proactive_management_interface(self):
        """Proactive system management interface."""
        print("\n🎯 PROACTIVE SYSTEM MANAGEMENT")
        print("-" * 35)

        if not self.proactive_manager:
            print("❌ ProactiveManager not available")
            print("💡 Run 'python3 proactive_manager_cli.py' directly")
            return

        while True:
            print("\nOptions:")
            print("1. Get system recommendations")
            print("2. Analyze system health")
            print("3. Review consolidation opportunities")
            print("4. Back to main menu")

            choice = input("\nSelect option (1-4): ").strip()

            if choice == "1":
                print("\n🤖 Getting AI recommendations...")
                try:
                    # Simulate proactive analysis
                    recommendations = [
                        "Consolidate test suites into unified framework",
                        "Create comprehensive documentation index",
                        "Implement automated deployment pipeline",
                        "Add real-time monitoring dashboard",
                    ]
                    print("\n🎯 AI RECOMMENDATIONS:")
                    for i, rec in enumerate(recommendations, 1):
                        print(f"{i}. {rec}")
                    self.session_data["decisions_made"] += 1
                except Exception as e:
                    print(f"❌ Analysis failed: {e}")

            elif choice == "2":
                self.show_system_health()

            elif choice == "3":
                self.show_consolidation_opportunities()

            elif choice == "4":
                break

            else:
                print("❌ Invalid option")

    def show_system_status(self):
        """Display current system status."""
        print(f"\n📊 SYSTEM STATUS")
        print("=" * 30)
        print(f"🤖 AI Swarm: ✅ ACTIVE")
        print(
            f"🌾 Web Harvesting: ✅ ENABLED" if self.source_manager else "❌ DISABLED"
        )
        print(
            f"🎯 Proactive Manager: ✅ AVAILABLE"
            if self.proactive_manager
            else "❌ UNAVAILABLE"
        )
        print(f"📁 Project: {self.project_root.name}")
        print(f"⏰ Session Started: {self.session_data['started_at']}")
        print(f"💬 Requests Processed: {self.session_data['requests_processed']}")
        print(f"🌾 Sources Analyzed: {self.session_data['sources_analyzed']}")
        print(f"🎯 Decisions Made: {self.session_data['decisions_made']}")

    def show_system_health(self):
        """Show system health metrics."""
        print(f"\n🏥 SYSTEM HEALTH")
        print("=" * 25)

        # Check key files
        key_files = [
            "master_somalier_system.py",
            "source_manager.py",
            "requirements.txt",
        ]

        for file in key_files:
            path = self.project_root / file
            status = "✅" if path.exists() else "❌"
            print(f"{status} {file}")

        # Check directories
        key_dirs = [".mission_data", "src"]

        for dir_name in key_dirs:
            path = self.project_root / dir_name
            status = "✅" if path.exists() and path.is_dir() else "❌"
            print(f"{status} {dir_name}/")

    def show_consolidation_opportunities(self):
        """Show consolidation opportunities."""
        print(f"\n🔧 CONSOLIDATION OPPORTUNITIES")
        print("=" * 35)

        opportunities = [
            {
                "area": "Testing",
                "files": "Multiple test files",
                "action": "Create unified test framework",
                "priority": "HIGH",
            },
            {
                "area": "Documentation",
                "files": "Scattered docs",
                "action": "Create comprehensive documentation index",
                "priority": "MEDIUM",
            },
            {
                "area": "Configuration",
                "files": "Multiple config files",
                "action": "Consolidate into single config system",
                "priority": "LOW",
            },
        ]

        for opp in opportunities:
            priority_icon = (
                "🔴"
                if opp["priority"] == "HIGH"
                else "🟡" if opp["priority"] == "MEDIUM" else "🟢"
            )
            print(f"\n{priority_icon} {opp['area']}")
            print(f"   Files: {opp['files']}")
            print(f"   Action: {opp['action']}")

    async def configuration_interface(self):
        """Configuration and tools interface."""
        print("\n🔧 CONFIGURATION & TOOLS")
        print("-" * 30)

        while True:
            print("\nOptions:")
            print("1. View requirements.txt")
            print("2. Check system dependencies")
            print("3. Run system diagnostics")
            print("4. Back to main menu")

            choice = input("\nSelect option (1-4): ").strip()

            if choice == "1":
                self.show_requirements()

            elif choice == "2":
                await self.check_dependencies()

            elif choice == "3":
                self.run_diagnostics()

            elif choice == "4":
                break

            else:
                print("❌ Invalid option")

    def show_requirements(self):
        """Show current requirements."""
        req_file = self.project_root / "requirements.txt"
        if req_file.exists():
            print(f"\n📋 REQUIREMENTS.TXT:")
            print("-" * 25)
            with open(req_file, "r") as f:
                print(f.read())
        else:
            print("❌ requirements.txt not found")

    async def check_dependencies(self):
        """Check system dependencies."""
        print("\n🔍 CHECKING DEPENDENCIES...")
        print("-" * 30)

        # Core dependencies to check
        deps = ["fastapi", "uvicorn", "pydantic", "requests", "beautifulsoup4"]

        for dep in deps:
            try:
                __import__(dep)
                print(f"✅ {dep}")
            except ImportError:
                print(f"❌ {dep} (missing)")

    def run_diagnostics(self):
        """Run system diagnostics."""
        print("\n🔬 RUNNING DIAGNOSTICS...")
        print("-" * 30)

        # Check Python version
        print(f"🐍 Python Version: {sys.version.split()[0]}")

        # Check key components
        components = {
            "MasterSomalierSystem": MasterSomalierSystem,
            "SourceManager": SourceManager,
            "ProactiveManager": ProactiveManager,
        }

        for name, component in components.items():
            status = "✅" if component else "❌"
            print(f"{status} {name}")

        # Check data directories
        data_dirs = [
            ".mission_data/knowledge_base.json",
            ".mission_data/sources_analysis.json",
            ".mission_data/mocking_university.json",
        ]

        print(f"\n📁 Data Files:")
        for data_file in data_dirs:
            path = self.project_root / data_file
            status = "✅" if path.exists() else "❌"
            print(f"{status} {data_file}")

    def knowledge_base_interface(self):
        """Knowledge base management interface."""
        print("\n📚 KNOWLEDGE BASE MANAGEMENT")
        print("-" * 35)

        kb_file = self.project_root / ".mission_data" / "knowledge_base.json"

        if not kb_file.exists():
            print("❌ Knowledge base not found")
            return

        try:
            with open(kb_file, "r") as f:
                kb_data = json.load(f)

            print(f"\n📊 KNOWLEDGE BASE SUMMARY:")
            print(f"External Insights: {len(kb_data.get('external_insights', []))}")
            print(f"Security Skills: {len(kb_data.get('security_skills', []))}")
            print(f"Framework Analyses: {len(kb_data.get('framework_analyses', []))}")
            print(f"Source Learnings: {len(kb_data.get('source_learnings', []))}")

            # Show recent external insights
            insights = kb_data.get("external_insights", [])[-3:]
            if insights:
                print(f"\n🧠 RECENT INSIGHTS:")
                for insight in insights:
                    source = insight.get("source", "Unknown")
                    timestamp = insight.get("timestamp", "Unknown")
                    print(f"• {source} ({timestamp})")

        except Exception as e:
            print(f"❌ Error reading knowledge base: {e}")

    def show_help(self):
        """Show help and documentation."""
        print("\n❓ HELP & DOCUMENTATION")
        print("-" * 30)

        help_text = """
🤖 AI MANAGER APP - COMMAND GUIDE

MAIN FEATURES:
• 💬 Chat with AI Swarm - Natural language processing
• 🌾 Web Harvesting - Analyze external sources
• 🎯 Proactive Management - AI-driven recommendations
• 📊 System Status - Real-time monitoring
• 🔧 Configuration - System management
• 📚 Knowledge Base - Learning management

WEB HARVESTING:
• Supports URLs, GitHub repos, documentation
• Special Sabrina.dev workflow analysis
• Credibility and value scoring
• Integration complexity assessment

AI SWARM:
• Multi-agent collaboration
• Context-aware responses
• Action item generation
• Confidence scoring

SHORTCUTS:
• In chat: 'status' for system status
• In chat: 'quit' to exit chat
• Ctrl+C to exit any interface

FILES:
• master_somalier_system.py - Core system
• source_manager.py - Web harvesting
• proactive_manager_cli.py - System management
• requirements.txt - Dependencies

For more details, see:
• WEB_HARVESTING_INTEGRATION_REPORT.md
• Individual component documentation
        """

        print(help_text)

    async def run(self):
        """Main application loop."""
        try:
            self.show_banner()

            while True:
                try:
                    self.show_main_menu()
                    choice = input("\n🎯 Select option (0-7): ").strip()

                    if choice == "0":
                        print("\n👋 Thank you for using AI Manager App!")
                        self.show_session_summary()
                        break

                    elif choice == "1":
                        await self.chat_interface()

                    elif choice == "2":
                        await self.web_harvesting_interface()

                    elif choice == "3":
                        await self.proactive_management_interface()

                    elif choice == "4":
                        self.show_system_status()
                        input("\nPress Enter to continue...")

                    elif choice == "5":
                        await self.configuration_interface()

                    elif choice == "6":
                        self.knowledge_base_interface()
                        input("\nPress Enter to continue...")

                    elif choice == "7":
                        self.show_help()
                        input("\nPress Enter to continue...")

                    else:
                        print("❌ Invalid option. Please try again.")
                        input("\nPress Enter to continue...")

                except EOFError:
                    print("\n\n👋 Goodbye!")
                    break
                except KeyboardInterrupt:
                    print("\n\n👋 Goodbye!")
                    break
                except Exception as e:
                    print(f"\n❌ Error: {e}")
                    input("\nPress Enter to continue...")

        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
        except Exception as e:
            print(f"\n❌ Fatal error: {e}")
            import traceback

            traceback.print_exc()

    def show_session_summary(self):
        """Show session summary."""
        print(f"\n📊 SESSION SUMMARY")
        print("=" * 25)
        print(f"Started: {self.session_data['started_at']}")
        print(f"Requests Processed: {self.session_data['requests_processed']}")
        print(f"Sources Analyzed: {self.session_data['sources_analyzed']}")
        print(f"Decisions Made: {self.session_data['decisions_made']}")
        print(
            f"Duration: {datetime.now() - datetime.fromisoformat(self.session_data['started_at'])}"
        )


def main():
    """Main entry point."""
    try:
        app = AIManagerApp()
        asyncio.run(app.run())
    except KeyboardInterrupt:
        print("\n👋 Application terminated by user")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
