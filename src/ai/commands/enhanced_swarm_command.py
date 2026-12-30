"""
🐝 Enhanced /swarm Command System - Natural Language Processing
Production-ready swarm orchestration with intelligent NLP parsing
"""

import asyncio
import json
import logging
import re
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
import sys

PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.swarm.swarm_coordinator import SwarmCoordinator, SwarmType
from src.core.agent_router import AgentRouter
from src.core.swarm_command_parser import (
    CommandType as CoreCommandType,
    SwarmCommandParser,
)
from src.dashboard.dynamic_metrics_dashboard import dashboard

logger = logging.getLogger(__name__)


class CommandType(Enum):
    SWARM_CREATE = "swarm_create"
    SWARM_STATUS = "swarm_status"
    SWARM_STOP = "swarm_stop"
    ASK_AGENT = "ask_agent"
    PARALLEL = "parallel"
    HELP = "help"
    INVALID = "invalid"


@dataclass
class ParsedCommand:
    command_type: CommandType
    raw_input: str
    parsed_params: Dict[str, Any]
    confidence: float
    intent: Dict[str, Any]
    context: Dict[str, Any]
    error: Optional[str] = None

class NaturalLanguageParser:
    """Parse natural language into structured commands"""

    def __init__(self):
        self.domain_patterns = {
            "banking": ["bank", "finance", "transaction", "payment", "account"],
            "security": ["security", "vulnerability", "audit", "penetration", "threat"],
            "ui_ux": ["ui", "ux", "design", "interface", "dashboard", "frontend"],
            "backend": ["api", "database", "server", "backend", "microservice"],
            "devops": ["deploy", "ci/cd", "docker", "kubernetes", "pipeline"],
            "testing": ["test", "qa", "quality", "coverage", "validation"],
        }

        self.action_patterns = {
            "analyze": ["analyze", "review", "check", "inspect", "audit"],
            "fix": ["fix", "repair", "resolve", "correct", "patch"],
            "optimize": ["optimize", "improve", "enhance", "boost", "speed up"],
            "create": ["create", "build", "develop", "implement", "generate"],
            "test": ["test", "validate", "verify", "check"],
        }

    def parse_swarm_request(self, text: str) -> ParsedCommand:
        """
        Parse natural language into swarm creation command

        Examples:
          - "Erstelle einen Swarm für Banking App Security"
          - "Create swarm to analyze payment vulnerabilities"
          - "Build a team for UI/UX optimization"
        """
        text_lower = text.lower()

        if self._is_ask_command(text_lower):
            return self._parse_ask_command(text)

        if self._is_status_command(text_lower):
            return self._parse_status_command(text)

        if self._is_stop_command(text_lower):
            return self._parse_stop_command(text)

        domain = self._extract_domain(text_lower)
        action = self._extract_action(text_lower)
        priority = self._extract_priority(text_lower)
        team_size = self._extract_team_size(text_lower)

        confidence = self._calculate_confidence(text_lower, domain, action)

        return ParsedCommand(
            command_type=CommandType.SWARM_CREATE,
            raw_input=text,
            parsed_params={
                "domain": domain,
                "action": action,
                "priority": priority,
                "team_size": team_size,
                "description": text,
            },
            confidence=confidence,
            intent=f"{action}_{domain}",
            context={"language": self._detect_language(text)},
        )

    def _is_ask_command(self, text: str) -> bool:
        """Check if this is an /ask command"""
        return text.startswith("/ask ") or "ask " in text[:10]

    def _is_status_command(self, text: str) -> bool:
        """Check if this is a status query"""
        status_keywords = ["status", "progress", "show", "list swarms", "active"]
        return any(kw in text for kw in status_keywords)

    def _is_stop_command(self, text: str) -> bool:
        """Check if this is a stop command"""
        stop_keywords = ["stop", "halt", "cancel", "terminate"]
        return any(kw in text for kw in stop_keywords)

    def _parse_ask_command(self, text: str) -> ParsedCommand:
        """Parse /ask [agent_name] [question]"""
        match = re.match(r"/ask\s+(\w+)\s+(.+)", text, re.IGNORECASE)

        if match:
            agent_name = match.group(1)
            question = match.group(2)

            return ParsedCommand(
                command_type=CommandType.ASK_AGENT,
                raw_input=text,
                parsed_params={"agent_name": agent_name, "question": question},
                confidence=0.95,
                intent="direct_agent_query",
                context={"targeted": True},
            )

        return ParsedCommand(
            command_type=CommandType.ASK_AGENT,
            raw_input=text,
            parsed_params={"agent_name": "sommelier", "question": text},
            confidence=0.5,
            intent="general_query",
            context={"targeted": False},
        )

    def _parse_status_command(self, text: str) -> ParsedCommand:
        """Parse status query"""
        return ParsedCommand(
            command_type=CommandType.SWARM_STATUS,
            raw_input=text,
            parsed_params={},
            confidence=0.9,
            intent="status_query",
            context={},
        )

    def _parse_stop_command(self, text: str) -> ParsedCommand:
        """Parse stop command"""
        swarm_id_match = re.search(r"swarm[_-]?(\w+)", text, re.IGNORECASE)
        swarm_id = swarm_id_match.group(1) if swarm_id_match else None

        return ParsedCommand(
            command_type=CommandType.SWARM_STOP,
            raw_input=text,
            parsed_params={"swarm_id": swarm_id},
            confidence=0.85,
            intent="stop_swarm",
            context={},
        )

    def _extract_domain(self, text: str) -> str:
        """Extract domain from natural language"""
        for domain, keywords in self.domain_patterns.items():
            if any(kw in text for kw in keywords):
                return domain
        return "general"

    def _extract_action(self, text: str) -> str:
        """Extract action from natural language"""
        for action, keywords in self.action_patterns.items():
            if any(kw in text for kw in keywords):
                return action
        return "analyze"

    def _extract_priority(self, text: str) -> str:
        """Extract priority level"""
        if any(kw in text for kw in ["urgent", "critical", "high priority", "asap"]):
            return "high"
        if any(kw in text for kw in ["low priority", "when possible"]):
            return "low"
        return "medium"

    def _extract_team_size(self, text: str) -> int:
        """Extract desired team size"""
        size_match = re.search(r"(\d+)\s+agents?", text)
        if size_match:
            return int(size_match.group(1))

        if "large" in text or "big" in text:
            return 5
        if "small" in text:
            return 2

        return 3

    def _calculate_confidence(
        self, text: str, domain: str, action: str
    ) -> float:
        """Calculate parsing confidence"""
        base_confidence = 0.6

        if domain != "general":
            base_confidence += 0.15

        if action != "analyze":
            base_confidence += 0.15

        if any(kw in text for kw in ["swarm", "team", "agents"]):
            base_confidence += 0.1

        return min(base_confidence, 1.0)

    def _detect_language(self, text: str) -> str:
        """Detect language (DE/EN)"""
        german_keywords = [
            "erstelle",
            "analysiere",
            "verbessere",
            "für",
            "und",
            "der",
            "die",
            "das",
        ]
        if any(kw in text.lower() for kw in german_keywords):
            return "de"
        return "en"


class EnhancedSwarmCommand:
    """
    Enhanced /swarm command processor with NLP capabilities
    Fixes agent-switching conflicts and enables parallel execution
    """

    def __init__(self, project_root: Path = None):
        self.project_root = project_root or PROJECT_ROOT
        self.coordinator = SwarmCoordinator(self.project_root)
        self.agent_router = AgentRouter(self.project_root)
        self.nlp_parser = NaturalLanguageParser()
        self.swarm_parser = SwarmCommandParser()

        self.active_commands = {}
        self.command_history = []
        self.agent_locks = {}

        logger.info("🐝 Enhanced Swarm Command System initialized")

    async def process_command(self, raw_input: str) -> Dict[str, Any]:
        """
        Process any swarm-related command with intelligent parsing

        Args:
            raw_input: Natural language input or structured command

        Returns:
            Command execution result
        """
        start_time = datetime.now()

        try:
            if raw_input.strip().lower().startswith("/swarm"):
                parsed = self._parse_swarm_command(raw_input)
            else:
                parsed = self.nlp_parser.parse_swarm_request(raw_input)

            logger.info(
                f"🧠 Parsed command: {parsed.command_type.value} "
                f"(confidence: {parsed.confidence:.2f})"
            )

            if parsed.confidence < 0.5:
                result = self._handle_low_confidence(parsed)
                await dashboard.record_task_completion(False)
                return result

            if parsed.command_type == CommandType.SWARM_CREATE:
                result = await self._execute_swarm_creation(parsed)
            elif parsed.command_type == CommandType.ASK_AGENT:
                result = await self._execute_ask_agent(parsed)
            elif parsed.command_type == CommandType.SWARM_STATUS:
                result = await self._execute_status_query(parsed)
            elif parsed.command_type == CommandType.SWARM_STOP:
                result = await self._execute_stop_swarm(parsed)
            elif parsed.command_type == CommandType.PARALLEL:
                result = await self._execute_parallel(parsed)
            elif parsed.command_type == CommandType.HELP:
                result = self._execute_help()
            elif parsed.command_type == CommandType.INVALID:
                result = {
                    "success": False,
                    "error": parsed.error or "Invalid /swarm command",
                }
            else:
                result = {
                    "success": False,
                    "error": f"Unknown command type: {parsed.command_type}",
                }

            await dashboard.record_task_completion(result.get("success", False))
            execution_time = (datetime.now() - start_time).total_seconds()

            self._log_command_execution(parsed, result, execution_time)

            return {
                **result,
                "parsed_command": asdict(parsed),
                "execution_time": execution_time,
                "timestamp": datetime.now().isoformat(),
            }

        except Exception as e:
            logger.error(f"❌ Command processing failed: {e}")
            await dashboard.record_task_completion(False)
            return {
                "success": False,
                "error": str(e),
                "raw_input": raw_input,
                "timestamp": datetime.now().isoformat(),
            }

    def _parse_swarm_command(self, raw_input: str) -> ParsedCommand:
        """Adapt the dedicated /swarm parser to the existing command model."""
        parsed = self.swarm_parser.parse(raw_input)

        if parsed.command_type == CoreCommandType.ASK_AGENT:
            return ParsedCommand(
                command_type=CommandType.ASK_AGENT,
                raw_input=raw_input,
                parsed_params={
                    "agent_name": parsed.agent_name or "",
                    "question": parsed.task or "",
                },
                confidence=parsed.confidence,
                intent="direct_agent_query",
                context={"targeted": True, "language": "en"},
            )

        if parsed.command_type == CoreCommandType.EXECUTE_TASK:
            return ParsedCommand(
                command_type=CommandType.SWARM_CREATE,
                raw_input=raw_input,
                parsed_params={
                    "domain": "general",
                    "action": "execute",
                    "priority": "medium",
                    "team_size": 1,
                    "description": parsed.task or "",
                },
                confidence=parsed.confidence,
                intent="execute_task",
                context={"language": "en"},
            )

        if parsed.command_type == CoreCommandType.STATUS:
            return ParsedCommand(
                command_type=CommandType.SWARM_STATUS,
                raw_input=raw_input,
                parsed_params={},
                confidence=parsed.confidence,
                intent="status_query",
                context={},
            )

        if parsed.command_type == CoreCommandType.PARALLEL:
            return ParsedCommand(
                command_type=CommandType.PARALLEL,
                raw_input=raw_input,
                parsed_params={
                    "parallel_tasks": parsed.parallel_tasks or [],
                },
                confidence=parsed.confidence,
                intent="parallel_execution",
                context={},
            )

        if parsed.command_type == CoreCommandType.INVALID:
            return ParsedCommand(
                command_type=CommandType.INVALID,
                raw_input=raw_input,
                parsed_params={},
                confidence=parsed.confidence,
                intent="invalid",
                context={},
                error=parsed.error,
            )

        return ParsedCommand(
            command_type=CommandType.HELP,
            raw_input=raw_input,
            parsed_params={},
            confidence=parsed.confidence,
            intent="help",
            context={},
        )

    async def _execute_swarm_creation(
        self, parsed: ParsedCommand
    ) -> Dict[str, Any]:
        """Execute swarm creation with parallel capabilities"""
        params = parsed.parsed_params

        logger.info(
            f"🐝 Creating swarm: {params['domain']} | {params['action']}"
        )

        problem = f"{params['action']} {params['domain']}: {params['description']}"

        result = await self.coordinator.solve_complex_problem(
            problem=problem, context={"priority": params["priority"]}
        )

        swarm_id = result.get("task_id")
        success = result.get("success", False)
        self.active_commands[swarm_id] = {
            "type": "swarm",
            "params": params,
            "status": "completed" if success else "failed",
            "started_at": datetime.now().isoformat(),
            "errors": result.get("errors", {}),
        }

        language = parsed.context.get("language", "en")
        message = (
            self._generate_success_message(params, language)
            if success
            else self._generate_failure_message(params, language, result.get("errors", {}))
        )

        return {
            "success": success,
            "swarm_id": swarm_id,
            "domain": params["domain"],
            "action": params["action"],
            "result": result,
            "message": message,
        }

    async def _execute_ask_agent(self, parsed: ParsedCommand) -> Dict[str, Any]:
        """
        Execute /ask command with agent-switching protection

        Critical Fix: Prevents /ask John from triggering Sommelier
        """
        params = parsed.parsed_params
        agent_name = params.get("agent_name", "").lower()
        question = params.get("question", "")

        if agent_name == "sommelier" or agent_name == "master_sommelier":
            from src.ai.agents.master_sommelier import master_sommelier

            response = await master_sommelier.chat_with_context(
                question, user_context={}
            )
            return {
                "success": True,
                "agent": "master_sommelier",
                "response": response,
                "protected": True,
            }

        if self._is_agent_locked(agent_name):
            return {
                "success": False,
                "error": f"Agent '{agent_name}' is currently busy",
                "suggestion": "Try again in a moment or use a different agent",
            }

        try:
            self._lock_agent(agent_name)

            route_result = self.agent_router.process(
                question, context={"target_agent": agent_name}
            )

            result = {
                "success": True,
                "agent": agent_name,
                "question": question,
                "route_result": asdict(route_result),
                "protected": True,
            }

            return result

        finally:
            self._unlock_agent(agent_name)

    async def _execute_status_query(
        self, parsed: ParsedCommand
    ) -> Dict[str, Any]:
        """Execute status query"""
        performance = self.coordinator.get_performance_summary()

        active_swarms = []
        for swarm_id, data in self.active_commands.items():
            if data.get("status") == "running":
                active_swarms.append(
                    {"swarm_id": swarm_id, "params": data.get("params", {})}
                )

        return {
            "success": True,
            "active_swarms": active_swarms,
            "performance_metrics": performance.get("performance_metrics", {}),
            "total_completed": performance.get("performance_metrics", {}).get(
                "tasks_completed", 0
            ),
        }

    async def _execute_parallel(self, parsed: ParsedCommand) -> Dict[str, Any]:
        """Execute parsed tasks concurrently."""
        tasks = parsed.parsed_params.get("parallel_tasks", [])
        if not tasks:
            return {
                "success": False,
                "error": "No parallel tasks specified",
            }

        task_commands = [
            ParsedCommand(
                command_type=CommandType.SWARM_CREATE,
                raw_input=task,
                parsed_params={
                    "domain": "general",
                    "action": "execute",
                    "priority": "medium",
                    "team_size": 1,
                    "description": task,
                },
                confidence=parsed.confidence,
                intent="parallel_task",
                context={"language": "en"},
            )
            for task in tasks
        ]

        results = await asyncio.gather(
            *(self._execute_swarm_creation(task) for task in task_commands)
        )
        return {
            "success": all(result.get("success", False) for result in results),
            "parallel_tasks": tasks,
            "results": results,
        }

    def _execute_help(self) -> Dict[str, Any]:
        """Return dedicated /swarm command help."""
        return {
            "success": True,
            "help": self.swarm_parser.get_help(),
        }

    async def _execute_stop_swarm(self, parsed: ParsedCommand) -> Dict[str, Any]:
        """Execute stop swarm command"""
        swarm_id = parsed.parsed_params.get("swarm_id")

        if not swarm_id:
            return {
                "success": False,
                "error": "No swarm ID specified",
                "active_swarms": list(self.active_commands.keys()),
            }

        if swarm_id in self.active_commands:
            self.active_commands[swarm_id]["status"] = "stopped"
            return {
                "success": True,
                "message": f"Swarm {swarm_id} stopped",
                "swarm_id": swarm_id,
            }

        return {
            "success": False,
            "error": f"Swarm {swarm_id} not found",
            "active_swarms": list(self.active_commands.keys()),
        }

    def _handle_low_confidence(self, parsed: ParsedCommand) -> Dict[str, Any]:
        """Handle low-confidence parsing"""
        return {
            "success": False,
            "error": "Could not parse command with sufficient confidence",
            "confidence": parsed.confidence,
            "suggestion": "Try: '/swarm create [domain] [action]' or describe your goal more clearly",
            "examples": [
                "Create a swarm for banking security analysis",
                "/swarm analyze payment vulnerabilities",
                "Build a team to optimize UI performance",
            ],
        }

    def _is_agent_locked(self, agent_name: str) -> bool:
        """Check if agent is locked"""
        return agent_name in self.agent_locks and self.agent_locks[agent_name]

    def _lock_agent(self, agent_name: str):
        """Lock agent to prevent conflicts"""
        self.agent_locks[agent_name] = True
        logger.info(f"🔒 Agent '{agent_name}' locked")

    def _unlock_agent(self, agent_name: str):
        """Unlock agent"""
        self.agent_locks[agent_name] = False
        logger.info(f"🔓 Agent '{agent_name}' unlocked")

    def _generate_success_message(
        self, params: Dict[str, Any], language: str
    ) -> str:
        """Generate localized success message"""
        if language == "de":
            return f"✅ Swarm erstellt für {params['domain']} ({params['action']}). Team-Größe: {params['team_size']} Agenten."
        return f"✅ Swarm created for {params['domain']} ({params['action']}). Team size: {params['team_size']} agents."

    def _generate_failure_message(
        self, params: Dict[str, Any], language: str, errors: Dict[str, Any]
    ) -> str:
        """Report real worker failures without claiming success"""
        detail = "; ".join(f"{key}: {value}" for key, value in list(errors.items())[:3])
        if language == "de":
            return f"❌ Swarm für {params['domain']} ({params['action']}) fehlgeschlagen: {detail or 'Worker ohne Ergebnis'}"
        return f"❌ Swarm for {params['domain']} ({params['action']}) failed: {detail or 'worker returned no result'}"

    def _log_command_execution(
        self, parsed: ParsedCommand, result: Dict[str, Any], execution_time: float
    ):
        """Log command execution for analytics"""
        self.command_history.append(
            {
                "timestamp": datetime.now().isoformat(),
                "command_type": parsed.command_type.value,
                "confidence": parsed.confidence,
                "success": result.get("success", False),
                "execution_time": execution_time,
            }
        )


swarm_command: Optional[EnhancedSwarmCommand] = None


async def execute_swarm_command(raw_input: str) -> Dict[str, Any]:
    """
    Global function to execute swarm commands

    Usage:
        result = await execute_swarm_command("Create swarm for banking security")
    """
    global swarm_command
    if swarm_command is None:
        swarm_command = EnhancedSwarmCommand()
    return await swarm_command.process_command(raw_input)


if __name__ == "__main__":
    import asyncio

    async def test_commands():
        """Test suite for command system"""
        test_cases = [
            "Erstelle einen Swarm für Banking App Security",
            "Create swarm to analyze payment vulnerabilities",
            "/ask John What's the status of deployment?",
            "/ask Sommelier How can I optimize this?",
            "Show swarm status",
            "Stop swarm abc123",
        ]

        for test_input in test_cases:
            print(f"\n{'='*60}")
            print(f"🧪 Testing: {test_input}")
            print(f"{'='*60}")

            result = await execute_swarm_command(test_input)

            print(f"✅ Success: {result.get('success')}")
            print(f"📋 Result: {json.dumps(result, indent=2, default=str)}")

    asyncio.run(test_commands())
