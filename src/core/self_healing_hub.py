"""
🔗 Self-Healing Integration Hub

Connects isolated healing agents to the ControllingManager (Wachhund).
Provides unified interface for all self-healing systems.
"""

import asyncio
import json
from pathlib import Path
from dataclasses import dataclass
from typing import List, Dict, Optional, Callable
from datetime import datetime
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.controlling_manager import ControllingManager
from src.core.auto_healing_system import AutoHealingSystem
from src.core.strategic_learning_engine import StrategicLearningEngine


@dataclass
class HealingTask:
    """A healing task to be executed."""
    task_id: str
    target_file: Path
    issue_type: str
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW
    suggested_fix: Optional[str]
    confidence: float
    agent_name: str


class SelfHealingIntegrationHub:
    """
    Central hub integrating all self-healing components.
    
    Connects:
    - AutoHealingAgent (isolated) → ControllingManager
    - SelfHealingAgent (isolated) → ControllingManager  
    - WaveMonitoring → Knowledge Base
    - All agents → StrategicLearningEngine
    """
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.controlling_manager: Optional[ControllingManager] = None
        self.learning_engine = StrategicLearningEngine()
        self.healing_agents: List[Callable] = []
        self.knowledge_base_path = project_root / ".unified_knowledge" / "healing_history.json"
        self._ensure_knowledge_base()
        
    def _ensure_knowledge_base(self):
        """Ensure knowledge base directory exists."""
        self.knowledge_base_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.knowledge_base_path.exists():
            self._save_knowledge({
                "healing_history": [],
                "agent_performances": {},
                "common_fixes": [],
                "created_at": datetime.now().isoformat()
            })
    
    def connect_to_controlling_manager(self, manager: ControllingManager):
        """Connect the hub to the ControllingManager (Wachhund)."""
        self.controlling_manager = manager
        print("🔗 Connected to ControllingManager (Wachhund)")
        
        # Register healing callback
        manager.register_healing_callback(self._on_healing_needed)
        print("   ✓ Registered healing callback")
    
    def register_healing_agent(self, agent: Callable, name: str):
        """Register an isolated healing agent."""
        self.healing_agents.append((agent, name))
        print(f"🤖 Registered healing agent: {name}")
        
        # Log to knowledge base
        self._update_agent_performance(name, "registered")
    
    async def _on_healing_needed(self, file_path: Path, issue: str, severity: str):
        """Callback when ControllingManager detects issue."""
        print(f"\n🚨 Healing needed: {file_path} - {issue} ({severity})")
        
        # Create healing task
        task = HealingTask(
            task_id=f"heal_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file_path.stem}",
            target_file=file_path,
            issue_type=issue,
            severity=severity,
            suggested_fix=None,
            confidence=0.0,
            agent_name="unknown"
        )
        
        # Route to best agent
        result = await self._route_to_best_agent(task)
        
        # Update knowledge base
        self._log_healing_result(task, result)
        
        return result
    
    async def _route_to_best_agent(self, task: HealingTask) -> bool:
        """Route healing task to best available agent."""
        
        # Priority 1: AutoHealingSystem for syntax issues
        if task.issue_type in ["syntax_error", "import_error", "indentation_error"]:
            print(f"   → Routing to AutoHealingSystem")
            healing_system = AutoHealingSystem()
            result = await healing_system.analyze_and_fix(task.target_file)
            task.agent_name = "AutoHealingSystem"
            task.confidence = result.get("confidence", 0.5)
            return result.get("success", False)
        
        # Priority 2: Try registered agents
        for agent, name in self.healing_agents:
            try:
                print(f"   → Trying {name}")
                result = await agent(task.target_file, task.issue_type)
                if result:
                    task.agent_name = name
                    task.confidence = 0.7
                    return True
            except Exception as e:
                print(f"   ⚠️ {name} failed: {e}")
                continue
        
        # Priority 3: Log for manual review
        print(f"   ⚠️ No agent could fix - logging for manual review")
        self._log_manual_review(task)
        return False
    
    def _log_healing_result(self, task: HealingTask, success: bool):
        """Log healing result to knowledge base."""
        knowledge = self._load_knowledge()
        
        entry = {
            "timestamp": datetime.now().isoformat(),
            "task_id": task.task_id,
            "file": str(task.target_file),
            "issue_type": task.issue_type,
            "severity": task.severity,
            "agent": task.agent_name,
            "success": success,
            "confidence": task.confidence
        }
        
        knowledge["healing_history"].append(entry)
        
        # Update agent performance
        if task.agent_name not in knowledge["agent_performances"]:
            knowledge["agent_performances"][task.agent_name] = {
                "attempts": 0,
                "successes": 0,
                "failures": 0
            }
        
        knowledge["agent_performances"][task.agent_name]["attempts"] += 1
        if success:
            knowledge["agent_performances"][task.agent_name]["successes"] += 1
        else:
            knowledge["agent_performances"][task.agent_name]["failures"] += 1
        
        self._save_knowledge(knowledge)
        
        # Also update learning engine
        self.learning_engine.record_fix_outcome(
            file_path=str(task.target_file),
            fix_type=task.issue_type,
            success=success,
            confidence=task.confidence
        )
    
    def _update_agent_performance(self, agent_name: str, status: str):
        """Update agent registration in knowledge base."""
        knowledge = self._load_knowledge()
        
        if "registered_agents" not in knowledge:
            knowledge["registered_agents"] = {}
        
        knowledge["registered_agents"][agent_name] = {
            "status": status,
            "registered_at": datetime.now().isoformat()
        }
        
        self._save_knowledge(knowledge)
    
    def _log_manual_review(self, task: HealingTask):
        """Log issue for manual review."""
        knowledge = self._load_knowledge()
        
        if "manual_review_queue" not in knowledge:
            knowledge["manual_review_queue"] = []
        
        knowledge["manual_review_queue"].append({
            "timestamp": datetime.now().isoformat(),
            "task_id": task.task_id,
            "file": str(task.target_file),
            "issue": task.issue_type,
            "severity": task.severity
        })
        
        self._save_knowledge(knowledge)
        
        # Alert ControllingManager if connected
        if self.controlling_manager:
            # This would trigger an alert in a full implementation
            pass
    
    def _load_knowledge(self) -> Dict:
        """Load knowledge base."""
        try:
            with open(self.knowledge_base_path, 'r') as f:
                return json.load(f)
        except:
            return {"healing_history": [], "agent_performances": {}}
    
    def _save_knowledge(self, knowledge: Dict):
        """Save knowledge base."""
        with open(self.knowledge_base_path, 'w') as f:
            json.dump(knowledge, f, indent=2)
    
    def get_healing_statistics(self) -> Dict:
        """Get statistics about healing operations."""
        knowledge = self._load_knowledge()
        
        history = knowledge.get("healing_history", [])
        performances = knowledge.get("agent_performances", {})
        
        total_attempts = len(history)
        successes = len([h for h in history if h.get("success")])
        failures = total_attempts - successes
        
        success_rate = (successes / total_attempts * 100) if total_attempts > 0 else 0
        
        return {
            "total_healing_attempts": total_attempts,
            "successful_fixes": successes,
            "failed_fixes": failures,
            "success_rate": f"{success_rate:.1f}%",
            "registered_agents": len(self.healing_agents),
            "agent_performances": performances,
            "manual_review_queue": len(knowledge.get("manual_review_queue", []))
        }
    
    def print_statistics(self):
        """Print healing statistics."""
        stats = self.get_healing_statistics()
        
        print("\n📊 Self-Healing Statistics")
        print("=" * 50)
        print(f"Total Attempts: {stats['total_healing_attempts']}")
        print(f"Success Rate: {stats['success_rate']}")
        print(f"Registered Agents: {stats['registered_agents']}")
        print(f"Manual Review Queue: {stats['manual_review_queue']}")
        
        if stats['agent_performances']:
            print("\nAgent Performances:")
            for agent, perf in stats['agent_performances'].items():
                rate = (perf['successes'] / perf['attempts'] * 100) if perf['attempts'] > 0 else 0
                print(f"  • {agent}: {rate:.0f}% success ({perf['successes']}/{perf['attempts']})")


async def demo_integration():
    """Demo the integration hub."""
    project_root = Path(__file__).parent.parent
    
    print("🚀 Self-Healing Integration Hub Demo")
    print("=" * 60)
    
    # Create hub
    hub = SelfHealingIntegrationHub(project_root)
    
    # Create and connect ControllingManager
    manager = ControllingManager(project_root=str(project_root))
    hub.connect_to_controlling_manager(manager)
    
    # Register a demo agent
    async def demo_agent(file_path: Path, issue_type: str) -> bool:
        print(f"   🤖 DemoAgent processing {file_path.name}")
        return True
    
    hub.register_healing_agent(demo_agent, "DemoAgent")
    
    # Print statistics
    hub.print_statistics()
    
    print("\n✅ Integration Hub ready!")
    
    return hub


if __name__ == "__main__":
    asyncio.run(demo_integration())
