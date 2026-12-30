#!/usr/bin/env python3
"""
Manager Assistant with Command Library Integration.

Enhanced Manager Assistant that provides clickable menu of all essential commands
through the command library system.
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from command_library import CommandCategory, CommandLibrary, InteractiveCommandMenu


class EnhancedManagerAssistant:
    """Enhanced Manager Assistant with integrated command library."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.command_library = CommandLibrary(project_root)
        self.session_file = project_root / "manager_assistant_session.json"

        # Load session data
        self.session_data = self._load_session_data()

    def _load_session_data(self) -> Dict[str, Any]:
        """Load session data."""
        if self.session_file.exists():
            with open(self.session_file, "r") as f:
                return json.load(f)
        return {
            "session_id": datetime.now().isoformat(),
            "commands_executed": 0,
            "favorite_commands": [],
            "last_activity": datetime.now().isoformat(),
        }

    def _save_session_data(self):
        """Save session data."""
        self.session_data["last_activity"] = datetime.now().isoformat()
        with open(self.session_file, "w") as f:
            json.dump(self.session_data, f, indent=2)

    def display_welcome_message(self):
        """Display welcome message with available options."""
        print("🤖 ENHANCED MANAGER ASSISTANT")
        print("=" * 80)
        print("Your AI-powered management assistant with command library")
        print()
        print("🎯 Available Options:")
        print("1. 📚 Command Library - Interactive menu of all commands")
        print("2. 🔍 Quick Analysis - Fast system analysis")
        print("3. 📊 Status Report - Current system status")
        print("4. 🎯 Strategic Planning - Recommendations and roadmaps")
        print("5. 📝 Documentation - Documentation management")
        print("6. 🧠 Orchestrator - Orchestrator brain management")
        print("7. ⚙️  Settings - Configure assistant")
        print("8. ❓ Help - Show help and examples")
        print("9. 🚪 Exit")
        print()

    def run_interactive_session(self):
        """Run interactive session with the manager assistant."""
        self.display_welcome_message()

        while True:
            try:
                choice = input("👆 Select an option (1-9): ").strip()

                if choice == "1":
                    self._open_command_library()
                elif choice == "2":
                    self._quick_analysis()
                elif choice == "3":
                    self._status_report()
                elif choice == "4":
                    self._strategic_planning()
                elif choice == "5":
                    self._documentation_management()
                elif choice == "6":
                    self._orchestrator_management()
                elif choice == "7":
                    self._settings()
                elif choice == "8":
                    self._help()
                elif choice == "9":
                    print("👋 Thank you for using Manager Assistant!")
                    break
                else:
                    print("❌ Invalid choice. Please select 1-9.")

                self.session_data["commands_executed"] += 1
                self._save_session_data()

                input("\nPress Enter to continue...")
                print("\n" + "=" * 80)

            except KeyboardInterrupt:
                print("\n👋 Thank you for using Manager Assistant!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                input("\nPress Enter to continue...")

    def _open_command_library(self):
        """Open the interactive command library."""
        print("\n📚 COMMAND LIBRARY")
        print("-" * 40)
        print("Access all essential commands through interactive menu")
        print()

        menu = InteractiveCommandMenu(self.command_library)
        menu.run()

    def _quick_analysis(self):
        """Perform quick system analysis."""
        print("\n🔍 QUICK SYSTEM ANALYSIS")
        print("-" * 40)
        print("Running fast system analysis...")
        print()

        # Execute comprehensive analysis
        result = self.command_library.execute_command(
            "comprehensive_analysis", interactive=False
        )

        if result["success"]:
            print("✅ Analysis completed successfully!")
            print(f"📄 Report saved to: {result.get('output_file', 'Unknown')}")

            # Show key insights
            try:
                report_file = self.project_root / result["output_file"]
                if report_file.exists():
                    content = report_file.read_text()
                    # Extract key insights
                    lines = content.split("\n")
                    for line in lines[:20]:  # Show first 20 lines
                        if line.strip():
                            print(f"   {line}")
                    print("   ... (report continues)")
            except:
                print("📄 Report available but could not display preview")
        else:
            print(f"❌ Analysis failed: {result.get('error', 'Unknown error')}")

    def _status_report(self):
        """Show current system status."""
        print("\n📊 SYSTEM STATUS REPORT")
        print("-" * 40)

        # Get command library stats
        stats = self.command_library.get_command_stats()

        print(f"📚 Command Library: {stats['total_commands']} commands available")
        print(f"✅ Success Rate: {stats['success_rate']:.1f}%")
        print(f"🔄 Recent Executions: {stats['recent_executions']}")

        # Check system components
        print("\n🔧 System Components:")

        # Check orchestrator
        try:
            result = self.command_library.execute_command(
                "orchestrator_status", interactive=False
            )
            if result["success"]:
                print("   🧠 Orchestrator: ✅ Active")
            else:
                print("   🧠 Orchestrator: ❌ Inactive")
        except:
            print("   🧠 Orchestrator: ❓ Unknown")

        # Check AI memory
        try:
            result = self.command_library.execute_command(
                "ai_memory_status", interactive=False
            )
            if result["success"]:
                print("   🧠 AI Memory: ✅ Available")
            else:
                print("   🧠 AI Memory: ❌ Unavailable")
        except:
            print("   🧠 AI Memory: ❓ Unknown")

        # Check mission status
        try:
            result = self.command_library.execute_command(
                "mission_status", interactive=False
            )
            if result["success"]:
                print("   🎯 Mission: ✅ Active")
            else:
                print("   🎯 Mission: ❌ Inactive")
        except:
            print("   🎯 Mission: ❓ Unknown")

        # Show session stats
        print(f"\n📊 Session Statistics:")
        print(f"   🔄 Commands Executed: {self.session_data['commands_executed']}")
        print(f"   ⭐ Favorite Commands: {len(self.session_data['favorite_commands'])}")
        print(f"   📅 Session Started: {self.session_data['session_id'][:10]}")

    def _strategic_planning(self):
        """Strategic planning options."""
        print("\n🎯 STRATEGIC PLANNING")
        print("-" * 40)
        print("Strategic analysis and planning options")
        print()
        print("1. 📋 Generate Strategic Recommendations")
        print("2. 🧹 Get Cleanup Recommendations")
        print("3. 🗺️ View Current Roadmap")
        print("4. 📈 Progress Analysis")
        print("5. 🔙 Back to main menu")
        print()

        choice = input("👆 Select option (1-5): ").strip()

        if choice == "1":
            self._generate_strategic_recommendations()
        elif choice == "2":
            self._get_cleanup_recommendations()
        elif choice == "3":
            self._view_current_roadmap()
        elif choice == "4":
            self._progress_analysis()
        elif choice == "5":
            return
        else:
            print("❌ Invalid choice.")

    def _generate_strategic_recommendations(self):
        """Generate strategic recommendations."""
        print("\n📋 GENERATING STRATEGIC RECOMMENDATIONS")
        print("-" * 40)

        result = self.command_library.execute_command(
            "strategic_recommendations", interactive=False
        )

        if result["success"]:
            print("✅ Strategic recommendations generated!")
            print(f"📄 Report saved to: {result.get('output_file', 'Unknown')}")

            # Show summary
            try:
                report_file = self.project_root / result["output_file"]
                if report_file.exists():
                    with open(report_file, "r") as f:
                        report_data = json.load(f)

                    print(f"\n📊 RECOMMENDATION SUMMARY:")
                    print(
                        f"   🧹 Cleanup recommendations: {len(report_data.get('cleanup_recommendations', []))}"
                    )
                    print(f"   🎯 Milestones: {len(report_data.get('milestones', []))}")
                    print(f"   🔄 Workflows: {len(report_data.get('workflows', []))}")
                    print(
                        f"   🗺️ Roadmap phases: {len(report_data.get('roadmap', {}).get('strategic_phases', []))}"
                    )
            except:
                print("📄 Report available but could not display summary")
        else:
            print(
                f"❌ Failed to generate recommendations: {result.get('error', 'Unknown error')}"
            )

    def _get_cleanup_recommendations(self):
        """Get cleanup recommendations."""
        print("\n🧹 CLEANUP RECOMMENDATIONS")
        print("-" * 40)

        result = self.command_library.execute_command(
            "cleanup_recommendations", interactive=False
        )

        if result["success"]:
            print("✅ Cleanup recommendations available!")
            print("📄 View full recommendations in strategic_recommendations.json")
        else:
            print(
                f"❌ Failed to get cleanup recommendations: {result.get('error', 'Unknown error')}"
            )

    def _view_current_roadmap(self):
        """View current roadmap."""
        print("\n🗺️ CURRENT ROADMAP")
        print("-" * 40)

        try:
            report_file = self.project_root / "strategic_recommendations.json"
            if report_file.exists():
                with open(report_file, "r") as f:
                    report_data = json.load(f)

                roadmap = report_data.get("roadmap", {})
                if roadmap:
                    print(
                        f"📅 Estimated completion: {roadmap.get('estimated_completion', 'Unknown')}"
                    )
                    print(f"🗺️ Phases: {len(roadmap.get('strategic_phases', []))}")

                    print("\n📋 STRATEGIC PHASES:")
                    for i, phase in enumerate(roadmap.get("strategic_phases", []), 1):
                        print(f"   {i}. {phase.get('phase', 'Unknown Phase')}")
                        print(f"      📅 Duration: {phase.get('duration', 'Unknown')}")
                        print(f"      🎯 Focus: {phase.get('focus', 'Unknown')}")
                else:
                    print("❌ No roadmap data available.")
            else:
                print("❌ Strategic recommendations file not found.")
                print("💡 Generate strategic recommendations first.")
        except Exception as e:
            print(f"❌ Error loading roadmap: {e}")

    def _progress_analysis(self):
        """Progress analysis."""
        print("\n📈 PROGRESS ANALYSIS")
        print("-" * 40)

        # Show command execution progress
        stats = self.command_library.get_command_stats()

        print(f"📊 Command Library Usage:")
        print(f"   📚 Total commands: {stats['total_commands']}")
        print(f"   ✅ Success rate: {stats['success_rate']:.1f}%")
        print(f"   🔄 Recent executions: {stats['recent_executions']}")

        print(f"\n📊 Session Progress:")
        print(f"   🔄 Commands executed: {self.session_data['commands_executed']}")
        print(f"   📅 Session duration: Active")

        # Show category breakdown
        print(f"\n📊 Commands by Category:")
        for category, count in stats["categories"].items():
            print(f"   📂 {category}: {count} commands")

    def _documentation_management(self):
        """Documentation management options."""
        print("\n📝 DOCUMENTATION MANAGEMENT")
        print("-" * 40)
        print("Documentation analysis and synchronization")
        print()
        print("1. 📊 Documentation Quality Assessment")
        print("2. 🔄 Documentation Synchronization")
        print("3. 📚 View Documentation Status")
        print("4. 🔧 Fix Documentation Issues")
        print("5. 🔙 Back to main menu")
        print()

        choice = input("👆 Select option (1-5): ").strip()

        if choice == "1":
            self._documentation_quality_assessment()
        elif choice == "2":
            self._documentation_synchronization()
        elif choice == "3":
            self._view_documentation_status()
        elif choice == "4":
            self._fix_documentation_issues()
        elif choice == "5":
            return
        else:
            print("❌ Invalid choice.")

    def _documentation_quality_assessment(self):
        """Documentation quality assessment."""
        print("\n📊 DOCUMENTATION QUALITY ASSESSMENT")
        print("-" * 40)

        result = self.command_library.execute_command(
            "doc_quality_assessment", interactive=False
        )

        if result["success"]:
            print("✅ Documentation quality assessment completed!")
            print(f"📄 Report saved to: {result.get('output_file', 'Unknown')}")

            # Show summary
            try:
                report_file = self.project_root / result["output_file"]
                if report_file.exists():
                    with open(report_file, "r") as f:
                        report_data = json.load(f)

                    overall_quality = report_data.get("overall_quality", {})
                    print(f"\n📊 QUALITY SUMMARY:")
                    print(
                        f"   📈 Average score: {overall_quality.get('average_score', 0):.1f}/100"
                    )
                    print(
                        f"   📁 Total documents: {overall_quality.get('total_documents', 0)}"
                    )
                    print(
                        f"   🎯 Accuracy score: {report_data.get('accuracy_analysis', {}).get('overall_accuracy_score', 0):.1f}/100"
                    )
            except:
                print("📄 Report available but could not display summary")
        else:
            print(f"❌ Assessment failed: {result.get('error', 'Unknown error')}")

    def _documentation_synchronization(self):
        """Documentation synchronization."""
        print("\n🔄 DOCUMENTATION SYNCHRONIZATION")
        print("-" * 40)

        result = self.command_library.execute_command(
            "doc_synchronization", interactive=False
        )

        if result["success"]:
            print("✅ Documentation synchronization completed!")
            print(f"📄 Report saved to: {result.get('output_file', 'Unknown')}")
        else:
            print(f"❌ Synchronization failed: {result.get('error', 'Unknown error')}")

    def _view_documentation_status(self):
        """View documentation status."""
        print("\n📚 DOCUMENTATION STATUS")
        print("-" * 40)

        try:
            quality_file = self.project_root / "documentation_quality_assessment.json"
            sync_file = self.project_root / "documentation_sync_report.json"

            if quality_file.exists():
                with open(quality_file, "r") as f:
                    quality_data = json.load(f)

                overall_quality = quality_data.get("overall_quality", {})
                print(f"📊 Quality Assessment:")
                print(
                    f"   📈 Average score: {overall_quality.get('average_score', 0):.1f}/100"
                )
                print(
                    f"   📁 Total documents: {overall_quality.get('total_documents', 0)}"
                )

            if sync_file.exists():
                with open(sync_file, "r") as f:
                    sync_data = json.load(f)

                stats = sync_data.get("statistics", {})
                print(f"\n🔄 Synchronization Status:")
                print(f"   📊 Sync rate: {stats.get('sync_rate', 0):.1f}%")
                print(
                    f"   📝 Updated documentation: {stats.get('updated_documentation', 0)}"
                )
                print(
                    f"   🔄 Monitoring: {sync_data.get('monitoring_status', 'Unknown')}"
                )

        except Exception as e:
            print(f"❌ Error loading documentation status: {e}")

    def _fix_documentation_issues(self):
        """Fix documentation issues."""
        print("\n🔧 FIX DOCUMENTATION ISSUES")
        print("-" * 40)
        print("Common documentation fixes:")
        print()
        print("1. 🔄 Run documentation synchronization")
        print("2. 📝 Update README.md with current system info")
        print("3. 📚 Add missing sections to documentation")
        print("4. 🔧 Fix inconsistent naming")
        print("5. 🔙 Back to main menu")
        print()

        choice = input("👆 Select fix option (1-5): ").strip()

        if choice == "1":
            self._documentation_synchronization()
        elif choice == "2":
            print("📝 Manual update required for README.md")
            print("💡 Use command library to access documentation tools")
        elif choice == "3":
            print("📚 Manual review required for missing sections")
            print("💡 Check documentation quality assessment report")
        elif choice == "4":
            print("🔧 Manual fix required for inconsistent naming")
            print("💡 Check quality assessment report for specific issues")
        elif choice == "5":
            return
        else:
            print("❌ Invalid choice.")

    def _orchestrator_management(self):
        """Orchestrator management options."""
        print("\n🧠 ORCHESTRATOR MANAGEMENT")
        print("-" * 40)
        print("Orchestrator brain management and enhancement")
        print()
        print("1. 🧠 Orchestrator Status Check")
        print("2. ⚡ Enhance Orchestrator Brain")
        print("3. 📚 View Orchestrator Knowledge")
        print("4. 🔄 Reset Orchestrator Memory")
        print("5. 🔙 Back to main menu")
        print()

        choice = input("👆 Select option (1-5): ").strip()

        if choice == "1":
            self._orchestrator_status_check()
        elif choice == "2":
            self._enhance_orchestrator_brain()
        elif choice == "3":
            self._view_orchestrator_knowledge()
        elif choice == "4":
            self._reset_orchestrator_memory()
        elif choice == "5":
            return
        else:
            print("❌ Invalid choice.")

    def _orchestrator_status_check(self):
        """Orchestrator status check."""
        print("\n🧠 ORCHESTRATOR STATUS CHECK")
        print("-" * 40)

        result = self.command_library.execute_command(
            "orchestrator_status", interactive=False
        )

        if result["success"]:
            print("✅ Orchestrator is active and ready!")
            print("🧠 Brain functions: Operational")
            print("📚 Knowledge base: Available")
            print("🔄 Self-learning: Enabled")
        else:
            print(
                f"❌ Orchestrator status check failed: {result.get('error', 'Unknown error')}"
            )

    def _enhance_orchestrator_brain(self):
        """Enhance orchestrator brain."""
        print("\n⚡ ENHANCE ORCHESTRATOR BRAIN")
        print("-" * 40)
        print("⚠️  This will enhance the orchestrator with new capabilities.")
        print("🔄 This process may take 3-5 minutes.")
        print()

        confirm = input("Continue with enhancement? (y/N): ").strip()

        if confirm.lower() == "y":
            result = self.command_library.execute_command(
                "orchestrator_enhancement", interactive=False
            )

            if result["success"]:
                print("✅ Orchestrator brain enhanced successfully!")
                print(
                    "🧠 New capabilities: Self-learning, pattern recognition, strategic planning"
                )
            else:
                print(f"❌ Enhancement failed: {result.get('error', 'Unknown error')}")
        else:
            print("🚫 Enhancement cancelled.")

    def _view_orchestrator_knowledge(self):
        """View orchestrator knowledge."""
        print("\n📚 ORCHESTRATOR KNOWLEDGE")
        print("-" * 40)

        result = self.command_library.execute_command(
            "ai_memory_status", interactive=False
        )

        if result["success"]:
            print("📚 Orchestrator knowledge base:")
            print("🧠 Framework knowledge: Available")
            print("🎯 Strategic patterns: Learned")
            print("🔧 Solution patterns: Available")
            print("📊 Performance data: Tracked")
        else:
            print(
                f"❌ Could not access orchestrator knowledge: {result.get('error', 'Unknown error')}"
            )

    def _reset_orchestrator_memory(self):
        """Reset orchestrator memory."""
        print("\n🔄 RESET ORCHESTRATOR MEMORY")
        print("-" * 40)
        print("⚠️  This will reset the orchestrator's memory database.")
        print("🔄 All learned patterns and knowledge will be lost.")
        print()

        confirm = input("Continue with reset? (y/N): ").strip()

        if confirm.lower() == "y":
            try:
                import sqlite3

                db_path = self.project_root / "data" / "orchestrator_memory.db"
                if db_path.exists():
                    db_path.unlink()
                    print("✅ Orchestrator memory reset successfully!")
                    print("🧠 Brain will relearn on next interaction")
                else:
                    print("ℹ️  No memory database found to reset.")
            except Exception as e:
                print(f"❌ Reset failed: {e}")
        else:
            print("🚫 Reset cancelled.")

    def _settings(self):
        """Settings configuration."""
        print("\n⚙️  SETTINGS")
        print("-" * 40)
        print("Configure manager assistant settings")
        print()
        print("1. 📊 View Statistics")
        print("2. ⭐ Manage Favorite Commands")
        print("3. 📚 Command Library Settings")
        print("4. 🔧 System Settings")
        print("5. 🔙 Back to main menu")
        print()

        choice = input("👆 Select option (1-5): ").strip()

        if choice == "1":
            self._view_statistics()
        elif choice == "2":
            self._manage_favorite_commands()
        elif choice == "3":
            self._command_library_settings()
        elif choice == "4":
            self._system_settings()
        elif choice == "5":
            return
        else:
            print("❌ Invalid choice.")

    def _view_statistics(self):
        """View statistics."""
        print("\n📊 STATISTICS")
        print("-" * 40)

        stats = self.command_library.get_command_stats()

        print(f"📊 Command Library Statistics:")
        print(f"   📚 Total commands: {stats['total_commands']}")
        print(f"   📂 Categories: {len(stats['categories'])}")
        print(f"   ✅ Success rate: {stats['success_rate']:.1f}%")
        print(f"   🔄 Recent executions: {stats['recent_executions']}")

        print(f"\n📊 Session Statistics:")
        print(f"   🔄 Commands executed: {self.session_data['commands_executed']}")
        print(f"   ⭐ Favorite commands: {len(self.session_data['favorite_commands'])}")
        print(f"   📅 Session started: {self.session_data['session_id'][:10]}")

    def _manage_favorite_commands(self):
        """Manage favorite commands."""
        print("\n⭐ MANAGE FAVORITE COMMANDS")
        print("-" * 40)

        print("Current favorite commands:")
        for i, cmd_id in enumerate(self.session_data["favorite_commands"], 1):
            if cmd_id in self.command_library.commands:
                cmd = self.command_library.commands[cmd_id]
                print(f"   {i}. {cmd.name}")

        print("\nOptions:")
        print("1. ➕ Add favorite command")
        print("2. ➖ Remove favorite command")
        print("3. 🔙 Back to settings")

        choice = input("👆 Select option (1-3): ").strip()

        if choice == "1":
            self._add_favorite_command()
        elif choice == "2":
            self._remove_favorite_command()
        elif choice == "3":
            return
        else:
            print("❌ Invalid choice.")

    def _add_favorite_command(self):
        """Add favorite command."""
        print("\n➕ ADD FAVORITE COMMAND")
        print("-" * 40)

        # Show available commands
        for i, (cmd_id, cmd) in enumerate(self.command_library.commands.items(), 1):
            print(f"{i}. {cmd.name} ({cmd.category.value})")

        try:
            choice = int(input("👆 Select command number: ").strip())
            commands_list = list(self.command_library.commands.keys())

            if 1 <= choice <= len(commands_list):
                cmd_id = commands_list[choice - 1]
                if cmd_id not in self.session_data["favorite_commands"]:
                    self.session_data["favorite_commands"].append(cmd_id)
                    print(
                        f"✅ Added to favorites: {self.command_library.commands[cmd_id].name}"
                    )
                else:
                    print("ℹ️  Command already in favorites.")
            else:
                print("❌ Invalid command number.")
        except ValueError:
            print("❌ Please enter a number.")

    def _remove_favorite_command(self):
        """Remove favorite command."""
        print("\n➖ REMOVE FAVORITE COMMAND")
        print("-" * 40)

        if not self.session_data["favorite_commands"]:
            print("ℹ️  No favorite commands to remove.")
            return

        for i, cmd_id in enumerate(self.session_data["favorite_commands"], 1):
            cmd = self.command_library.commands[cmd_id]
            print(f"{i}. {cmd.name}")

        try:
            choice = int(input("👆 Select command number: ").strip())

            if 1 <= choice <= len(self.session_data["favorite_commands"]):
                removed_cmd = self.session_data["favorite_commands"].pop(choice - 1)
                cmd_name = self.command_library.commands[removed_cmd].name
                print(f"✅ Removed from favorites: {cmd_name}")
            else:
                print("❌ Invalid command number.")
        except ValueError:
            print("❌ Please enter a number.")

    def _command_library_settings(self):
        """Command library settings."""
        print("\n📚 COMMAND LIBRARY SETTINGS")
        print("-" * 40)

        stats = self.command_library.get_command_stats()

        print(f"📚 Library Information:")
        print(f"   📁 Total commands: {stats['total_commands']}")
        print(f"   📂 Categories: {len(stats['categories'])}")
        print(f"   📅 Last updated: {stats['last_updated'][:10]}")

        print(f"\n📊 Categories:")
        for category, count in stats["categories"].items():
            print(f"   📂 {category}: {count} commands")

        print(f"\n💾 Library file: {self.command_library.library_file}")
        print(f"📜 History file: {self.command_library.history_file}")

    def _system_settings(self):
        """System settings."""
        print("\n🔧 SYSTEM SETTINGS")
        print("-" * 40)

        print(f"📁 Project root: {self.project_root}")
        print(f"📚 Command library: {self.command_library.library_file}")
        print(f"📜 Session file: {self.session_file}")
        print(
            f"🧠 Orchestrator memory: {self.project_root / 'data' / 'orchestrator_memory.db'}"
        )

        print(f"\n🔧 Available actions:")
        print("1. 🔄 Reload command library")
        print("2. 🗑️  Clear session data")
        print("3. 📊 Export statistics")
        print("4. 🔙 Back to settings")

        choice = input("👆 Select action (1-4): ").strip()

        if choice == "1":
            self.command_library = CommandLibrary(self.project_root)
            print("✅ Command library reloaded!")
        elif choice == "2":
            self.session_data = {
                "session_id": datetime.now().isoformat(),
                "commands_executed": 0,
                "favorite_commands": [],
                "last_activity": datetime.now().isoformat(),
            }
            print("✅ Session data cleared!")
        elif choice == "3":
            self._export_statistics()
        elif choice == "4":
            return
        else:
            print("❌ Invalid choice.")

    def _export_statistics(self):
        """Export statistics."""
        print("\n📊 EXPORT STATISTICS")
        print("-" * 40)

        stats = self.command_library.get_command_stats()
        export_data = {
            "export_date": datetime.now().isoformat(),
            "command_library_stats": stats,
            "session_stats": self.session_data,
        }

        export_file = self.project_root / "manager_assistant_stats.json"
        with open(export_file, "w") as f:
            json.dump(export_data, f, indent=2)

        print(f"✅ Statistics exported to: {export_file}")

    def _help(self):
        """Show help information."""
        print("\n❓ HELP & EXAMPLES")
        print("-" * 40)
        print("Manager Assistant Help")
        print()
        print("🎯 Available Features:")
        print("   📚 Command Library - Access all essential commands")
        print("   🔍 Quick Analysis - Fast system analysis")
        print("   📊 Status Reports - Current system status")
        print("   🎯 Strategic Planning - Recommendations and roadmaps")
        print("   📝 Documentation - Documentation management")
        print("   🧠 Orchestrator - Brain management")
        print("   ⚙️  Settings - Configure assistant")
        print()
        print("💡 Usage Tips:")
        print("   • Use command library for all system operations")
        print("   • Check status before making changes")
        print("   • Review strategic recommendations regularly")
        print("   • Keep documentation synchronized")
        print("   • Monitor orchestrator brain health")
        print()
        print("🔧 Common Workflows:")
        print("   1. Quick Analysis → Strategic Planning → Documentation Sync")
        print("   2. Status Check → Orchestrator Management → Command Library")
        print("   3. Documentation Assessment → Fix Issues → Sync Changes")
        print()
        print("❓ Need more help?")
        print("   • Check command library for detailed command descriptions")
        print("   • Review session statistics for usage patterns")
        print("   • Export statistics for detailed analysis")


def main():
    """Main function for enhanced manager assistant."""
    print("🤖 ENHANCED MANAGER ASSISTANT")
    print("=" * 80)
    print("Starting enhanced manager assistant with command library...")
    print()

    project_root = Path(__file__).parent
    assistant = EnhancedManagerAssistant(project_root)

    try:
        assistant.run_interactive_session()
    except KeyboardInterrupt:
        print("\n👋 Thank you for using Manager Assistant!")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

    # Save session data
    assistant._save_session_data()


if __name__ == "__main__":
    main()
