#!/usr/bin/env python3
"""
🍷 Master Sommelier Bootstrap Simulation
Agentic simulation environment for $0 budget startup evolution
"""

from .world_state import WorldState, SimulationEvent, ResourceType, save_state, load_state
from .microfis_predictor import MicroFISPredictor
from .agent_simulator import SimulatedAgentEnvironment
from .revenue_simulator import RevenueSimulator

__version__ = "0.1.0"
__description__ = "Bootstrap agentic simulation with micro-fidelity prediction"
