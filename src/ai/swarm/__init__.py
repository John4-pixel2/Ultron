"""
AI SWARM Module

Multi-agent coordination and collective intelligence systems.
"""

from .swarm_coordinator import (
    ExpertType,
    SwarmCoordinator,
    SwarmType,
    get_system_performance,
    solve_with_full_system,
    swarm_coordinator,
)

__all__ = [
    "SwarmCoordinator",
    "SwarmType",
    "ExpertType",
    "swarm_coordinator",
    "solve_with_full_system",
    "get_system_performance",
]
