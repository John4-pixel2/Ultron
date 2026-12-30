"""
Natural Language Parser for /swarm Commands

Parses natural language commands into structured SwarmOrchestrator actions.
Supports:
- Agent switching: "/swarm ask John to refactor the authentication module"
- Task execution: "/swarm execute task: fix login bug"
- Status queries: "/swarm status"
- Parallel execution: "/swarm run tests and deploy"
"""

import re
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional


MAX_COMMAND_LENGTH = 2000
MAX_TASK_LENGTH = 1000
ALLOWED_AGENT_NAMES = frozenset({"john", "sommelier", "master_sommelier"})


class CommandType(Enum):
    """Types of swarm commands"""
    ASK_AGENT = "ask_agent"  # /swarm ask John XYZ
    EXECUTE_TASK = "execute_task"  # /swarm execute task: XYZ
    STATUS = "status"  # /swarm status
    PARALLEL = "parallel"  # /swarm run X and Y
    HELP = "help"  # /swarm help
    INVALID = "invalid"


@dataclass
class ParsedCommand:
    """Parsed natural language command"""
    command_type: CommandType
    agent_name: Optional[str] = None
    task: Optional[str] = None
    parallel_tasks: Optional[List[str]] = None
    confidence: float = 1.0
    error: Optional[str] = None


class SwarmCommandParser:
    """
    Natural language parser for /swarm commands.
    
    Uses regex patterns to extract intent and parameters from natural language.
    """

    def __init__(self):
        # Patterns for different command types (order matters - more specific first)
        self.patterns = {
            CommandType.PARALLEL: [
                r'/swarm\s+run\s+(.+?)\s+and\s+(.+)',
                r'/swarm\s+execute\s+(.+?)\s+and\s+(.+)',
            ],
            CommandType.EXECUTE_TASK: [
                r'/swarm\s+execute\s+(?:task\s*:?\s*)?(.+)',
                r'/swarm\s+run\s+(?:task\s*:?\s*)?(.+)',
            ],
            CommandType.ASK_AGENT: [
                r'/swarm\s+ask\s+(\w+)\s+(?:to\s+)?(.+)',
                r'/swarm\s+(\w+)\s+(?:please\s+)?(.+)',
            ],
            CommandType.STATUS: [
                r'/swarm\s+status',
                r'/swarm\s+what\s+is\s+the\s+status',
            ],
            CommandType.HELP: [
                r'/swarm\s+help',
                r'/swarm\s+\?',
            ],
        }

    def parse(self, command: str) -> ParsedCommand:
        """
        Parse a natural language command.
        
        Args:
            command: Natural language command string
            
        Returns:
            ParsedCommand with extracted intent and parameters
        """
        command = command.strip()

        if not command or len(command) > MAX_COMMAND_LENGTH:
            return self._invalid("Command length is outside the allowed range")

        if any(ord(character) < 32 and character not in "\t" for character in command):
            return self._invalid("Command contains control characters")
        
        # Try each command type
        for cmd_type, patterns in self.patterns.items():
            for pattern in patterns:
                match = re.match(pattern, command, re.IGNORECASE)
                if match:
                    parsed = self._extract_parameters(cmd_type, match)
                    return self._validate(parsed)
        
        # Fallback: treat as generic task execution
        return self._validate(ParsedCommand(
            command_type=CommandType.EXECUTE_TASK,
            task=command.replace('/swarm', '').strip(),
            confidence=0.5
        ))

    def _validate(self, parsed: ParsedCommand) -> ParsedCommand:
        """Validate parsed command values before they reach execution."""
        if parsed.agent_name:
            normalized_agent = parsed.agent_name.lower()
            if normalized_agent not in ALLOWED_AGENT_NAMES:
                return self._invalid(
                    f"Agent '{parsed.agent_name}' is not allowed"
                )

        values = [parsed.task] if parsed.task else []
        values.extend(parsed.parallel_tasks or [])
        if any(len(value) > MAX_TASK_LENGTH for value in values):
            return self._invalid("Task text is too long")

        if any(
            any(ord(character) < 32 and character not in "\t" for character in value)
            for value in values
        ):
            return self._invalid("Task text contains control characters")

        return parsed

    @staticmethod
    def _invalid(reason: str) -> ParsedCommand:
        return ParsedCommand(
            command_type=CommandType.INVALID,
            confidence=1.0,
            error=reason,
        )

    def _extract_parameters(self, cmd_type: CommandType, match: re.Match) -> ParsedCommand:
        """Extract parameters based on command type"""
        if cmd_type == CommandType.ASK_AGENT:
            agent_name = match.group(1)
            task = match.group(2)
            return ParsedCommand(
                command_type=cmd_type,
                agent_name=agent_name,
                task=task,
                confidence=0.9
            )
        
        elif cmd_type == CommandType.EXECUTE_TASK:
            task = match.group(1)
            return ParsedCommand(
                command_type=cmd_type,
                task=task,
                confidence=0.9
            )
        
        elif cmd_type == CommandType.PARALLEL:
            task1 = match.group(1)
            task2 = match.group(2)
            return ParsedCommand(
                command_type=cmd_type,
                parallel_tasks=[task1, task2],
                confidence=0.85
            )
        
        else:
            return ParsedCommand(
                command_type=cmd_type,
                confidence=1.0
            )

    def get_help(self) -> str:
        """Get help text for /swarm commands"""
        return """
🧠 /swarm Command Help:

Agent Commands:
  /swarm ask John to refactor the authentication module
  /swarm John please fix the login bug

Task Commands:
  /swarm execute task: run all tests
  /swarm run task: deploy to production

Status Commands:
  /swarm status
  /swarm what is the status

Parallel Commands:
  /swarm run tests and deploy
  /swarm execute tests and build

Help:
  /swarm help
  /swarm ?
"""


# Example usage and tests
if __name__ == "__main__":
    parser = SwarmCommandParser()
    
    test_commands = [
        "/swarm ask John to refactor the authentication module",
        "/swarm execute task: fix login bug",
        "/swarm status",
        "/swarm run tests and deploy",
        "/swarm help",
        "/swarm John please fix the bug",
    ]
    
    for cmd in test_commands:
        parsed = parser.parse(cmd)
        print(f"Input: {cmd}")
        print(f"Parsed: {parsed}")
        print()
