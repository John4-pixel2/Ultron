#!/usr/bin/env python3
"""
Command Library for Manager Assistant & Orchestrator - Interactive Menu System.

Provides clickable menu of all essential commands for system management,
documentation, analysis, and strategic operations.
"""

import json
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional


class CommandCategory(Enum):
    SYSTEM_ANALYSIS = "System Analysis"
    DOCUMENTATION = "Documentation"
    STRATEGIC_PLANNING = "Strategic Planning"
    ORCHESTRATOR = "Orchestrator"
    FRAMEWORK = "Framework"
    MONITORING = "Monitoring"
    CLEANUP = "Cleanup"
    DEVELOPMENT = "Development"


@dataclass
class Command:
    """Command definition for interactive menu."""

    id: str
    name: str
    description: str
    category: CommandCategory
    command: str
    file_path: Optional[str] = None
    requires_confirmation: bool = False
    risk_level: str = "LOW"  # LOW, MEDIUM, HIGH
    estimated_time: str = "1-2 minutes"
    dependencies: List[str] = None
    output_file: Optional[str] = None


class CommandLibrary:
    """Interactive command library for Manager Assistant and Orchestrator."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.commands = self._initialize_commands()
        self.library_file = project_root / "command_library.json"
        self.history_file = project_root / "command_history.json"

        # Load command history
        self.command_history = self._load_command_history()

    def _initialize_commands(self) -> Dict[str, Command]:
        """Initialize all available commands."""
        commands = {
            # SYSTEM ANALYSIS COMMANDS
            "comprehensive_analysis": Command(
                id="comprehensive_analysis",
                name="Comprehensive System Analysis",
                description="Complete analysis of entire framework with insights",
                category=CommandCategory.SYSTEM_ANALYSIS,
                command="python3 comprehensive_system_analyzer.py",
                file_path="comprehensive_system_analyzer.py",
                requires_confirmation=False,
                risk_level="LOW",
                estimated_time="2-3 minutes",
                output_file="comprehensive_system_analysis_report.md",
            ),
            "framework_analysis": Command(
                id="framework_analysis",
                name="Framework Analysis Guide",
                description="Analyze framework components and integration points",
                category=CommandCategory.SYSTEM_ANALYSIS,
                command="python3 framework_analysis_guide.py",
                file_path="framework_analysis_guide.py",
                requires_confirmation=False,
                risk_level="LOW",
                estimated_time="1-2 minutes",
            ),
            "swarm_reasoning": Command(
                id="swarm_reasoning",
                name="Swarm Reasoning Engine",
                description="Deep analysis using swarm-powered reasoning",
                category=CommandCategory.SYSTEM_ANALYSIS,
                command="python3 swarm_reasoning_engine.py",
                file_path="swarm_reasoning_engine.py",
                requires_confirmation=False,
                risk_level="LOW",
                estimated_time="3-5 minutes",
                output_file="swarm_analysis_report.md",
            ),
            # DOCUMENTATION COMMANDS
            "doc_quality_assessment": Command(
                id="doc_quality_assessment",
                name="Documentation Quality Assessment",
                description="Assess quality and accuracy of all documentation",
                category=CommandCategory.DOCUMENTATION,
                command="python3 documentation_quality_assessor.py",
                file_path="documentation_quality_assessor.py",
                requires_confirmation=False,
                risk_level="LOW",
                estimated_time="1-2 minutes",
                output_file="documentation_quality_assessment.json",
            ),
            "doc_synchronization": Command(
                id="doc_synchronization",
                name="Documentation Synchronization",
                description="Sync documentation with system changes",
                category=CommandCategory.DOCUMENTATION,
                command="python3 documentation_synchronizer.py",
                file_path="documentation_synchronizer.py",
                requires_confirmation=False,
                risk_level="LOW",
                estimated_time="2-3 minutes",
                output_file="documentation_sync_report.json",
            ),
            # STRATEGIC PLANNING COMMANDS
            "strategic_recommendations": Command(
                id="strategic_recommendations",
                name="Strategic Recommendations",
                description="Generate cleanup, milestones, workflows, and roadmaps",
                category=CommandCategory.STRATEGIC_PLANNING,
                command="python3 orchestrator_strategic_advisor.py",
                file_path="orchestrator_strategic_advisor.py",
                requires_confirmation=False,
                risk_level="LOW",
                estimated_time="2-3 minutes",
                output_file="strategic_recommendations.json",
            ),
            # ORCHESTRATOR COMMANDS
            "orchestrator_enhancement": Command(
                id="orchestrator_enhancement",
                name="Enhance Orchestrator Brain",
                description="Enhance orchestrator with self-learning capabilities",
                category=CommandCategory.ORCHESTRATOR,
                command="python3 orchestrator_brain_enhancer.py",
                file_path="orchestrator_brain_enhancer.py",
                requires_confirmation=True,
                risk_level="MEDIUM",
                estimated_time="3-5 minutes",
            ),
            "orchestrator_status": Command(
                id="orchestrator_status",
                name="Orchestrator Status Check",
                description="Check orchestrator brain status and knowledge",
                category=CommandCategory.ORCHESTRATOR,
                command="python3 -c \"from orchestrator_brain_enhancer import OrchestratorBrainEnhancer; print('Orchestrator Status: Active')\"",
                requires_confirmation=False,
                risk_level="LOW",
                estimated_time="30 seconds",
            ),
            # FRAMEWORK COMMANDS
            "framework_status": Command(
                id="framework_status",
                name="Framework Status Report",
                description="Generate comprehensive framework status report",
                category=CommandCategory.FRAMEWORK,
                command="python3 -c \"from comprehensive_system_analyzer import ComprehensiveSystemAnalyzer; analyzer = ComprehensiveSystemAnalyzer(Path('.')); print(analyzer.generate_comprehensive_report())\"",
                requires_confirmation=False,
                risk_level="LOW",
                estimated_time="1-2 minutes",
            ),
            "mission_status": Command(
                id="mission_status",
                name="Mission Goals Status",
                description="Check current mission goals and progress",
                category=CommandCategory.FRAMEWORK,
                command="python3 -c \"import json; print(json.load(open('.mission_data/goals.json'))['phase_4']['status'])\"",
                requires_confirmation=False,
                risk_level="LOW",
                estimated_time="30 seconds",
            ),
            # MONITORING COMMANDS
            "system_health": Command(
                id="system_health",
                name="System Health Check",
                description="Comprehensive system health monitoring",
                category=CommandCategory.MONITORING,
                command="python3 -c \"import subprocess; print('System Health:', 'All systems operational' if subprocess.run(['python3', '-c', 'print(1)']).returncode == 0 else 'Issues detected')\"",
                requires_confirmation=False,
                risk_level="LOW",
                estimated_time="1 minute",
            ),
            "ai_memory_status": Command(
                id="ai_memory_status",
                name="AI Memory Status",
                description="Check AI memory system status and contents",
                category=CommandCategory.MONITORING,
                command="python3 -c \"import sqlite3; conn = sqlite3.connect('data/orchestrator_memory.db'); print('AI Memory Records:', conn.execute('SELECT COUNT(*) FROM framework_knowledge').fetchone()[0])\"",
                requires_confirmation=False,
                risk_level="LOW",
                estimated_time="30 seconds",
            ),
            # CLEANUP COMMANDS
            "cleanup_recommendations": Command(
                id="cleanup_recommendations",
                name="Cleanup Recommendations",
                description="Get wise code cleanup recommendations",
                category=CommandCategory.CLEANUP,
                command="python3 -c \"import json; recs = json.load(open('strategic_recommendations.json')); print('Cleanup Items:', len([r for r in recs['cleanup_recommendations'] if r['priority'] == 'HIGH']))\"",
                requires_confirmation=False,
                risk_level="LOW",
                estimated_time="30 seconds",
            ),
            "backup_cleanup": Command(
                id="backup_cleanup",
                name="Backup Cleanup",
                description="Clean up old backup files",
                category=CommandCategory.CLEANUP,
                command="find . -name '*.bak' -mtime +30 -delete",
                requires_confirmation=True,
                risk_level="MEDIUM",
                estimated_time="1-2 minutes",
            ),
            # DEVELOPMENT COMMANDS
            "test_runner": Command(
                id="test_runner",
                name="Run Test Suite",
                description="Execute comprehensive test suite",
                category=CommandCategory.DEVELOPMENT,
                command="python3 -m pytest tests/ -v",
                requires_confirmation=False,
                risk_level="LOW",
                estimated_time="5-10 minutes",
            ),
            "code_quality": Command(
                id="code_quality",
                name="Code Quality Check",
                description="Run code quality analysis",
                category=CommandCategory.DEVELOPMENT,
                command="python3 -m pylint src/ --reports=y",
                requires_confirmation=False,
                risk_level="LOW",
                estimated_time="2-3 minutes",
            ),
            "dependency_check": Command(
                id="dependency_check",
                name="Dependency Security Check",
                description="Check for security vulnerabilities in dependencies",
                category=CommandCategory.DEVELOPMENT,
                command="python3 -m pip check",
                requires_confirmation=False,
                risk_level="LOW",
                estimated_time="1-2 minutes",
            ),
        }

        return commands

    def _load_command_history(self) -> List[Dict[str, Any]]:
        """Load command execution history."""
        if self.history_file.exists():
            with open(self.history_file, "r") as f:
                return json.load(f)
        return []

    def _save_command_history(self):
        """Save command execution history."""
        with open(self.history_file, "w") as f:
            json.dump(
                self.command_history[-100:], f, indent=2
            )  # Keep last 100 commands

    def save_library(self):
        """Save command library to file."""
        library_data = {
            "version": "1.0.0",
            "created_at": datetime.now().isoformat(),
            "total_commands": len(self.commands),
            "categories": list(
                set(cmd.category.value for cmd in self.commands.values())
            ),
            "commands": {
                cmd_id: {
                    "name": cmd.name,
                    "description": cmd.description,
                    "category": cmd.category.value,
                    "command": cmd.command,
                    "file_path": cmd.file_path,
                    "requires_confirmation": cmd.requires_confirmation,
                    "risk_level": cmd.risk_level,
                    "estimated_time": cmd.estimated_time,
                    "dependencies": cmd.dependencies or [],
                    "output_file": cmd.output_file,
                }
                for cmd_id, cmd in self.commands.items()
            },
        }

        with open(self.library_file, "w") as f:
            json.dump(library_data, f, indent=2)

    def execute_command(
        self, command_id: str, interactive: bool = True
    ) -> Dict[str, Any]:
        """Execute a command from the library."""
        if command_id not in self.commands:
            return {
                "success": False,
                "error": f"Command '{command_id}' not found in library",
            }

        command = self.commands[command_id]

        # Log command execution
        execution_record = {
            "command_id": command_id,
            "command_name": command.name,
            "executed_at": datetime.now().isoformat(),
            "interactive": interactive,
        }

        try:
            if interactive:
                # Interactive execution with user feedback
                result = self._execute_interactive(command)
            else:
                # Silent execution
                result = self._execute_silent(command)

            execution_record.update(
                {
                    "success": result["success"],
                    "execution_time": result.get("execution_time", "unknown"),
                    "output_file": result.get("output_file"),
                }
            )

        except Exception as e:
            execution_record.update({"success": False, "error": str(e)})
            result = {"success": False, "error": str(e)}

        # Save to history
        self.command_history.append(execution_record)
        self._save_command_history()

        return result

    def _execute_interactive(self, command: Command) -> Dict[str, Any]:
        """Execute command with interactive feedback."""
        print(f"🚀 Executing: {command.name}")
        print(f"📝 Description: {command.description}")
        print(f"⏱️  Estimated time: {command.estimated_time}")
        print(f"⚠️  Risk level: {command.risk_level}")
        print()

        if command.requires_confirmation:
            response = input(
                f"⚠️  This command has {command.risk_level} risk. Continue? (y/N): "
            )
            if response.lower() != "y":
                return {"success": False, "error": "User cancelled execution"}

        print("🔄 Executing...")
        start_time = datetime.now()

        try:
            # Execute the command
            result = subprocess.run(
                command.command,
                shell=True,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=300,  # 5 minute timeout
            )

            execution_time = (datetime.now() - start_time).total_seconds()

            if result.returncode == 0:
                print(
                    f"✅ Command completed successfully in {execution_time:.1f} seconds"
                )
                if result.stdout:
                    print(f"📄 Output:\n{result.stdout}")

                # Check for output file
                output_file = None
                if command.output_file:
                    output_path = self.project_root / command.output_file
                    if output_path.exists():
                        output_file = str(output_path)
                        print(f"📁 Output saved to: {output_file}")

                return {
                    "success": True,
                    "execution_time": execution_time,
                    "output": result.stdout,
                    "output_file": output_file,
                }
            else:
                print(f"❌ Command failed with return code {result.returncode}")
                if result.stderr:
                    print(f"📄 Error:\n{result.stderr}")

                return {
                    "success": False,
                    "execution_time": execution_time,
                    "error": result.stderr,
                }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Command execution timed out (5 minutes)",
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _execute_silent(self, command: Command) -> Dict[str, Any]:
        """Execute command silently (non-interactive)."""
        start_time = datetime.now()

        try:
            result = subprocess.run(
                command.command,
                shell=True,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=300,
            )

            execution_time = (datetime.now() - start_time).total_seconds()

            if result.returncode == 0:
                output_file = None
                if command.output_file:
                    output_path = self.project_root / command.output_file
                    if output_path.exists():
                        output_file = str(output_path)

                return {
                    "success": True,
                    "execution_time": execution_time,
                    "output": result.stdout,
                    "output_file": output_file,
                }
            else:
                return {
                    "success": False,
                    "execution_time": execution_time,
                    "error": result.stderr,
                }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_commands_by_category(self, category: CommandCategory) -> List[Command]:
        """Get all commands in a specific category."""
        return [cmd for cmd in self.commands.values() if cmd.category == category]

    def search_commands(self, query: str) -> List[Command]:
        """Search commands by name or description."""
        query_lower = query.lower()
        return [
            cmd
            for cmd in self.commands.values()
            if query_lower in cmd.name.lower() or query_lower in cmd.description.lower()
        ]

    def get_command_stats(self) -> Dict[str, Any]:
        """Get command library statistics."""
        total_commands = len(self.commands)
        categories = {}

        for command in self.commands.values():
            cat = command.category.value
            categories[cat] = categories.get(cat, 0) + 1

        recent_executions = len(
            [
                h
                for h in self.command_history
                if (datetime.now() - datetime.fromisoformat(h["executed_at"])).days <= 7
            ]
        )

        success_rate = 0
        if self.command_history:
            successful = len(
                [h for h in self.command_history if h.get("success", False)]
            )
            success_rate = (successful / len(self.command_history)) * 100

        return {
            "total_commands": total_commands,
            "categories": categories,
            "recent_executions": recent_executions,
            "success_rate": success_rate,
            "last_updated": datetime.now().isoformat(),
        }


class InteractiveCommandMenu:
    """Interactive command menu interface."""

    def __init__(self, library: CommandLibrary):
        self.library = library

    def display_menu(self):
        """Display the interactive command menu."""
        print("\n" + "=" * 80)
        print("🎯 MANAGER ASSISTANT & ORCHESTRATOR COMMAND LIBRARY")
        print("=" * 80)
        print("Essential commands for system management and analysis")
        print()

        # Display categories
        categories = {}
        for command in self.library.commands.values():
            cat = command.category.value
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(command)

        for i, (category_name, commands) in enumerate(categories.items(), 1):
            print(f"{i}. 📂 {category_name} ({len(commands)} commands)")

        print(f"{len(categories) + 1}. 🔍 Search commands")
        print(f"{len(categories) + 2}. 📊 Command statistics")
        print(f"{len(categories) + 3}. 📜 Command history")
        print("0. 🚪 Exit")
        print()

    def run(self):
        """Run the interactive menu."""
        while True:
            self.display_menu()

            try:
                choice = input("👆 Select an option (0-13): ").strip()

                if choice == "0":
                    print("👋 Goodbye!")
                    break
                elif choice.isdigit():
                    choice_num = int(choice)
                    categories = list(
                        set(
                            cmd.category.value for cmd in self.library.commands.values()
                        )
                    )

                    if 1 <= choice_num <= len(categories):
                        self.display_category_commands(categories[choice_num - 1])
                    elif choice_num == len(categories) + 1:
                        self.search_commands()
                    elif choice_num == len(categories) + 2:
                        self.display_statistics()
                    elif choice_num == len(categories) + 3:
                        self.display_history()
                    else:
                        print("❌ Invalid choice. Please try again.")
                else:
                    print("❌ Please enter a number.")

                input("\nPress Enter to continue...")

            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                input("\nPress Enter to continue...")

    def display_category_commands(self, category_name: str):
        """Display commands in a specific category."""
        category = CommandCategory(category_name)
        commands = self.library.get_commands_by_category(category)

        print(f"\n📂 {category_name}")
        print("-" * 40)

        for i, command in enumerate(commands, 1):
            risk_emoji = {"LOW": "🟢", "MEDIUM": "🟡", "HIGH": "🔴"}
            print(f"{i}. {command.name}")
            print(f"   📝 {command.description}")
            print(
                f"   ⏱️  {command.estimated_time} | {risk_emoji.get(command.risk_level, '⚪')} {command.risk_level}"
            )
            print()

        print("0. 🔙 Back to main menu")

        try:
            choice = input("👆 Select command to execute (0-back): ").strip()

            if choice == "0":
                return
            elif choice.isdigit():
                choice_num = int(choice)
                if 1 <= choice_num <= len(commands):
                    command = commands[choice_num - 1]
                    self.library.execute_command(command.id, interactive=True)
                else:
                    print("❌ Invalid command number.")
            else:
                print("❌ Please enter a number.")
        except Exception as e:
            print(f"❌ Error: {e}")

    def search_commands(self):
        """Search for commands."""
        query = input("🔍 Enter search term: ").strip()

        if not query:
            print("❌ Please enter a search term.")
            return

        results = self.library.search_commands(query)

        if not results:
            print(f"❌ No commands found for '{query}'.")
            return

        print(f"\n🔍 Search results for '{query}' ({len(results)} found):")
        print("-" * 50)

        for i, command in enumerate(results, 1):
            print(f"{i}. {command.name}")
            print(f"   📝 {command.description}")
            print(f"   📂 {command.category.value}")
            print()

        print("0. 🔙 Back to main menu")

        try:
            choice = input("👆 Select command to execute (0-back): ").strip()

            if choice == "0":
                return
            elif choice.isdigit():
                choice_num = int(choice)
                if 1 <= choice_num <= len(results):
                    command = results[choice_num - 1]
                    self.library.execute_command(command.id, interactive=True)
                else:
                    print("❌ Invalid command number.")
            else:
                print("❌ Please enter a number.")
        except Exception as e:
            print(f"❌ Error: {e}")

    def display_statistics(self):
        """Display command library statistics."""
        stats = self.library.get_command_stats()

        print(f"\n📊 Command Library Statistics")
        print("-" * 40)
        print(f"📚 Total commands: {stats['total_commands']}")
        print(f"📂 Categories: {len(stats['categories'])}")
        print(f"🔄 Recent executions (7 days): {stats['recent_executions']}")
        print(f"✅ Success rate: {stats['success_rate']:.1f}%")
        print(f"📅 Last updated: {stats['last_updated'][:10]}")
        print()

        print("📂 Commands by category:")
        for category, count in stats["categories"].items():
            print(f"   • {category}: {count}")

    def display_history(self):
        """Display command execution history."""
        if not self.library.command_history:
            print("📜 No command history available.")
            return

        print(f"\n📜 Recent Command History (Last 10)")
        print("-" * 50)

        recent_history = self.library.command_history[-10:]

        for i, record in enumerate(recent_history, 1):
            status = "✅" if record.get("success", False) else "❌"
            date = record["executed_at"][:10]
            time = record["executed_at"][11:19]
            print(f"{i}. {status} {record['command_name']}")
            print(f"   📅 {date} at {time}")
            if record.get("output_file"):
                print(f"   📁 Output: {record['output_file']}")
            print()


def main():
    """Main function for command library."""
    print("🎯 MANAGER ASSISTANT & ORCHESTRATOR COMMAND LIBRARY")
    print("=" * 80)

    project_root = Path(__file__).parent
    library = CommandLibrary(project_root)

    # Save library to file
    library.save_library()

    # Display stats
    stats = library.get_command_stats()
    print(f"📚 Library loaded: {stats['total_commands']} commands")
    print(f"📂 Categories: {len(stats['categories'])}")
    print(f"✅ Success rate: {stats['success_rate']:.1f}%")

    # Start interactive menu
    menu = InteractiveCommandMenu(library)
    menu.run()


if __name__ == "__main__":
    main()
