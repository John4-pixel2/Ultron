#!/usr/bin/env python3
"""
🌍 World State Manager
Simple, efficient simulation world state tracking
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum
import json
import time
from pathlib import Path


class ResourceType(Enum):
    COMPUTE = "compute"
    KNOWLEDGE = "knowledge" 
    TRUST = "trust"
    REVENUE = "revenue"


@dataclass
class SimulationEvent:
    id: str
    type: str  # "task_completion", "agent_interaction", "market_shift"
    description: str
    impact: Dict[ResourceType, float]  # e.g., {"trust": +0.1, "compute": -0.05}
    timestamp: float
    agent_id: Optional[str] = None


@dataclass 
class WorldState:
    tick: int = 0
    resources: Dict[ResourceType, float] = field(default_factory=lambda: {
        ResourceType.COMPUTE: 1.0,
        ResourceType.KNOWLEDGE: 0.5,
        ResourceType.TRUST: 0.7,
        ResourceType.REVENUE: 0.0
    })
    agents_active: int = 1
    events: List[SimulationEvent] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)
    
    def apply_event(self, event: SimulationEvent):
        """Apply event impact to world state"""
        for resource, delta in event.impact.items():
            current = self.resources.get(resource, 0.0)
            self.resources[resource] = max(0.0, min(1.0, current + delta))
        self.events.append(event)
        self.tick += 1
    
    def get_resource_summary(self) -> Dict[str, float]:
        """Get resource summary for display"""
        return {resource.value: value for resource, value in self.resources.items()}
    
    def to_dict(self) -> dict:
        """Serialize for storage/analysis"""
        return {
            "tick": self.tick,
            "resources": self.get_resource_summary(),
            "agents_active": self.agents_active,
            "event_count": len(self.events),
            "metadata": self.metadata
        }
    
    def get_recent_events(self, count: int = 10) -> List[SimulationEvent]:
        """Get most recent events"""
        return self.events[-count:] if self.events else []


# Simple persistence
STATE_FILE = Path("simulation/state.json")

def save_state(state: WorldState):
    """Save world state to file"""
    STATE_FILE.parent.mkdir(exist_ok=True)
    STATE_FILE.write_text(json.dumps(state.to_dict(), indent=2))

def load_state() -> WorldState:
    """Load world state from file"""
    if not STATE_FILE.exists():
        return WorldState()
    
    try:
        data = json.loads(STATE_FILE.read_text())
        return WorldState(
            tick=data.get("tick", 0),
            resources={ResourceType(k): v for k, v in data.get("resources", {}).items()},
            agents_active=data.get("agents_active", 1),
            metadata=data.get("metadata", {})
        )
    except Exception as e:
        print(f"Error loading state: {e}")
        return WorldState()

def reset_state():
    """Reset to fresh state"""
    if STATE_FILE.exists():
        STATE_FILE.unlink()
    return WorldState()
