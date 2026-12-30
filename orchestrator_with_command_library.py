#!/usr/bin/env python3
"""
Orchestrator with Command Library Integration.

Enhanced Orchestrator that provides command library capabilities
through the existing orchestrator interface.
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from command_library import Command, CommandCategory, CommandLibrary


class OrchestratorWithCommandLibrary:
    """Orchestrator enhanced with command library capabilities."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.command_library = CommandLibrary(project_root)
        self.orchestrator_memory = project_root / "data" / "orchestrator_memory.db"

        # Load orchestrator configuration
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load orchestrator configuration."""
        config_file = project_root / "orchestrator_config.json"
        if config_file.exists():
            with open(config_file, "r") as f:
                return json.load(f)
        return {
            "auto_execute": False,
            "preferred_categories": ["System Analysis", "Strategic Planning"],
            "risk_tolerance": "MEDIUM",
            "learning_enabled": True,
        }

    def get_command_menu(self) -> Dict[str, Any]:
        """Get clickable command menu for orchestrator."""
        menu = {
            "title": "🤖 Orchestrator Command Library",
            "description": "Essential commands for system management and analysis",
            "categories": {},
            "quick_actions": [],
            "recent_commands": [],
        }

        # Organize commands by category
        categories = {}
        for command in self.command_library.commands.values():
            cat = command.category.value
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(
                {
                    "id": command.id,
                    "name": command.name,
                    "description": command.description,
                    "risk_level": command.risk_level,
                    "estimated_time": command.estimated_time,
                    "auto_execute": self._should_auto_execute(command),
                }
            )

        menu["categories"] = categories

        # Quick actions (high priority, low risk)
        quick_actions = [
            cmd
            for cmd in self.command_library.commands.values()
            if cmd.risk_level == "LOW"
            and cmd.category
            in [CommandCategory.SYSTEM_ANALYSIS, CommandCategory.MONITORING]
        ]

        menu["quick_actions"] = [
            {"id": cmd.id, "name": cmd.name, "description": cmd.description}
            for cmd in quick_actions[:5]  # Top 5 quick actions
        ]

        # Recent commands (from memory)
        menu["recent_commands"] = self._get_recent_commands()

        return menu

    def _should_auto_execute(self, command: Command) -> bool:
        """Determine if command should be auto-executed."""
        if not self.config.get("auto_execute", False):
            return False

        # Auto-execute low-risk commands in preferred categories
        if command.risk_level == "LOW" and command.category.value in self.config.get(
            "preferred_categories", []
        ):
            return True

        return False

    def _get_recent_commands(self) -> List[Dict[str, Any]]:
        """Get recent commands from orchestrator memory."""
        try:
            import sqlite3

            if not self.orchestrator_memory.exists():
                return []

            with sqlite3.connect(self.orchestrator_memory) as conn:
                cursor = conn.execute(
                    """
                    SELECT command_id, command_name, executed_at, success
                    FROM command_history
                    ORDER BY executed_at DESC
                    LIMIT 10
                """
                )

                return [
                    {
                        "id": row[0],
                        "name": row[1],
                        "executed_at": row[2],
                        "success": bool(row[3]),
                    }
                    for row in cursor.fetchall()
                ]
        except:
            return []

    def execute_command(
        self, command_id: str, context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute a command from the library."""
        if command_id not in self.command_library.commands:
            return {
                "success": False,
                "error": f"Command '{command_id}' not found in library",
            }

        command = self.command_library.commands[command_id]

        # Log execution
        self._log_command_execution(command_id, command.name, context)

        # Execute command
        result = self.command_library.execute_command(command_id, interactive=False)

        # Learn from result
        if self.config.get("learning_enabled", True):
            self._learn_from_execution(command_id, result)

        return result

    def _log_command_execution(
        self, command_id: str, command_name: str, context: Optional[Dict[str, Any]]
    ):
        """Log command execution to orchestrator memory."""
        try:
            import sqlite3

            self.orchestrator_memory.parent.mkdir(exist_ok=True)

            with sqlite3.connect(self.orchestrator_memory) as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS command_history (
                        id INTEGER PRIMARY KEY,
                        command_id TEXT,
                        command_name TEXT,
                        executed_at TIMESTAMP,
                        context TEXT,
                        success BOOLEAN,
                        execution_time REAL,
                        output_file TEXT
                    )
                """
                )

                conn.execute(
                    """
                    INSERT INTO command_history
                    (command_id, command_name, executed_at, context, success)
                    VALUES (?, ?, ?, ?, ?)
                """,
                    (
                        command_id,
                        command_name,
                        datetime.now().isoformat(),
                        json.dumps(context) if context else None,
                        False,
                    ),
                )

        except Exception as e:
            print(f"Warning: Could not log command execution: {e}")

    def _learn_from_execution(self, command_id: str, result: Dict[str, Any]):
        """Learn from command execution result."""
        try:
            import sqlite3

            with sqlite3.connect(self.orchestrator_memory) as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS command_learning (
                        id INTEGER PRIMARY KEY,
                        command_id TEXT,
                        success_pattern TEXT,
                        execution_time REAL,
                        outcome TEXT,
                        learned_at TIMESTAMP,
                        confidence REAL
                    )
                """
                )

                # Store learning pattern
                pattern = {
                    "success": result["success"],
                    "execution_time": result.get("execution_time", 0),
                    "has_output": bool(result.get("output_file")),
                    "error_type": self._extract_error_type(result.get("error")),
                }

                conn.execute(
                    """
                    INSERT INTO command_learning
                    (command_id, success_pattern, execution_time, outcome, learned_at, confidence)
                    VALUES (?, ?, ?, ?, ?, ?)
                """,
                    (
                        command_id,
                        json.dumps(pattern),
                        result.get("execution_time", 0),
                        "success" if result["success"] else "failure",
                        datetime.now().isoformat(),
                        0.8,
                    ),
                )

        except Exception as e:
            print(f"Warning: Could not store learning pattern: {e}")

    def _extract_error_type(self, error: Optional[str]) -> str:
        """Extract error type from error message."""
        if not error:
            return "none"

        error_lower = error.lower()
        if "timeout" in error_lower:
            return "timeout"
        elif "permission" in error_lower or "access" in error_lower:
            return "permission"
        elif "file not found" in error_lower or "no such file" in error_lower:
            return "file_not_found"
        elif "import" in error_lower or "module" in error_lower:
            return "import_error"
        else:
            return "unknown"

    def get_command_recommendations(
        self, context: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Get command recommendations based on context and learning."""
        recommendations = []

        # Get learning patterns
        try:
            import sqlite3

            with sqlite3.connect(self.orchestrator_memory) as conn:
                cursor = conn.execute(
                    """
                    SELECT command_id, success_pattern, confidence
                    FROM command_learning
                    WHERE confidence > 0.7
                    ORDER BY confidence DESC, learned_at DESC
                    LIMIT 10
                """
                )

                learning_data = cursor.fetchall()
        except:
            learning_data = []

        # Generate recommendations based on learning
        for command_id, pattern, confidence in learning_data:
            if command_id in self.command_library.commands:
                command = self.command_library.commands[command_id]

                # Recommend successful commands
                try:
                    pattern_data = json.loads(pattern)
                    if pattern_data.get("success", False):
                        recommendations.append(
                            {
                                "command_id": command_id,
                                "command_name": command.name,
                                "reason": "Previously successful execution",
                                "confidence": confidence,
                                "category": command.category.value,
                            }
                        )
                except:
                    continue

        # Add context-based recommendations
        if context:
            if context.get("system_analysis_requested"):
                analysis_commands = [
                    cmd_id
                    for cmd_id, cmd in self.command_library.commands.items()
                    if cmd.category == CommandCategory.SYSTEM_ANALYSIS
                ]
                for cmd_id in analysis_commands[:3]:
                    if cmd_id in self.command_library.commands:
                        cmd = self.command_library.commands[cmd_id]
                        recommendations.append(
                            {
                                "command_id": cmd_id,
                                "command_name": cmd.name,
                                "reason": "System analysis context",
                                "confidence": 0.9,
                                "category": cmd.category.value,
                            }
                        )

            elif context.get("documentation_issue"):
                doc_commands = [
                    cmd_id
                    for cmd_id, cmd in self.command_library.commands.items()
                    if cmd.category == CommandCategory.DOCUMENTATION
                ]
                for cmd_id in doc_commands[:3]:
                    if cmd_id in self.command_library.commands:
                        cmd = self.command_library.commands[cmd_id]
                        recommendations.append(
                            {
                                "command_id": cmd_id,
                                "command_name": cmd.name,
                                "reason": "Documentation issue detected",
                                "confidence": 0.85,
                                "category": cmd.category.value,
                            }
                        )

        # Remove duplicates and sort by confidence
        unique_recommendations = {}
        for rec in recommendations:
            key = rec["command_id"]
            if (
                key not in unique_recommendations
                or rec["confidence"] > unique_recommendations[key]["confidence"]
            ):
                unique_recommendations[key] = rec

        return sorted(
            unique_recommendations.values(), key=lambda x: x["confidence"], reverse=True
        )[:5]

    def get_orchestrator_status(self) -> Dict[str, Any]:
        """Get comprehensive orchestrator status."""
        stats = self.command_library.get_command_stats()

        status = {
            "orchestrator": "Active",
            "command_library": {
                "total_commands": stats["total_commands"],
                "categories": len(stats["categories"]),
                "success_rate": stats["success_rate"],
                "recent_executions": stats["recent_executions"],
            },
            "memory_system": {
                "available": self.orchestrator_memory.exists(),
                "learning_enabled": self.config.get("learning_enabled", True),
                "command_history_count": len(self._get_recent_commands()),
            },
            "configuration": self.config,
            "capabilities": [
                "Command execution",
                "Learning from execution",
                "Recommendation generation",
                "Context-aware responses",
            ],
        }

        return status


# Integration function for existing orchestrator
def enhance_orchestrator_with_command_library(orchestrator_instance):
    """Enhance existing orchestrator with command library."""
    project_root = Path(__file__).parent
    command_lib_orchestrator = OrchestratorWithCommandLibrary(project_root)

    # Add command library methods to existing orchestrator
    orchestrator_instance.get_command_menu = command_lib_orchestrator.get_command_menu
    orchestrator_instance.execute_command = command_lib_orchestrator.execute_command
    orchestrator_instance.get_command_recommendations = (
        command_lib_orchestrator.get_command_recommendations
    )
    orchestrator_instance.get_orchestrator_status = (
        command_lib_orchestrator.get_orchestrator_status
    )

    return orchestrator_instance


def main():
    """Main function for testing."""
    print("🤖 ORCHESTRATOR WITH COMMAND LIBRARY")
    print("=" * 80)

    project_root = Path(__file__).parent
    orchestrator = OrchestratorWithCommandLibrary(project_root)

    # Display menu
    menu = orchestrator.get_command_menu()
    print(f"📚 {menu['title']}")
    print(f"📝 {menu['description']}")
    print()

    print("📂 Categories:")
    for category, commands in menu["categories"].items():
        print(f"   • {category}: {len(commands)} commands")

    print(f"\n🚀 Quick Actions: {len(menu['quick_actions'])}")
    print(f"📜 Recent Commands: {len(menu['recent_commands'])}")

    # Display status
    status = orchestrator.get_orchestrator_status()
    print(f"\n📊 Status: {status['orchestrator']}")
    print(f"📚 Commands: {status['command_library']['total_commands']}")
    print(f"✅ Success Rate: {status['command_library']['success_rate']:.1f}%")


if __name__ == "__main__":
    main()
