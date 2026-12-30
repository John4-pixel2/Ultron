"""
This module defines the Task class, inspired by frameworks like Crew AI.
A Task represents a single, well-defined unit of work to be performed by an agent.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass
class Task:
    """
    Represents a single task for an agent in the swarm.

    Attributes:
        description: A clear, natural language description of what needs to be done.
        agent: The specific agent assigned to this task (optional).
        context: A dictionary of relevant information, like file paths or previous results.
        expected_output: A description of what a successful completion of the task should produce.
    """

    description: str
    agent: Optional[Any] = None
    context: Dict[str, Any] = field(default_factory=dict)
    expected_output: Optional[str] = None
