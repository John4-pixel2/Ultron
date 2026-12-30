"""
Agent Types

This module defines the enumeration for all specialized agent roles
in the AI swarm. By isolating this enum, we prevent circular dependencies
and create a single source of truth for agent roles.
"""

from enum import Enum, auto


class AgentType(str, Enum):
    """Enumeration of the different types of agents in the swarm."""

    SUPERVISOR = auto()
    DEVELOPER = auto()
    ARCHITECT = auto()
    TESTER = auto()
    ANALYZER = auto()
    TRIAGE = auto()
    CODE_MAPPER = auto()
    DESIGN_REVIEWER = auto()
    PROMPT_GENERATOR = auto()
    CODE_AUDITOR = auto()
    SYSTEM_AUDITOR = auto()
    SUPABASE = auto()
