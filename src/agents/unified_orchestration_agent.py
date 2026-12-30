#!/usr/bin/env python3
"""
🎯 Unified Orchestration Layer Agent
Beseitigt Agent Chaos und ermöglicht True Emergence (10x Lever)
"""

import sys
import asyncio
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

from src.ai.mission_control import Mission, MissionStatus
from src.ai.master_sommelier_orchestrator import MasterSommelierOrchestrator
from hotel.harness.audit.logger import DecisionLogger
from src.core.system_audit_orchestrator import SystemAuditOrchestrator


class AgentStatus(Enum):
    """Agent Status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    DEPRECATED = "deprecated"
    BROKEN = "broken"


class AgentCapability(Enum):
    """Agent Capabilities"""
    CODE_ANALYSIS = "code_analysis"
    STRATEGY = "strategy"
    AUTOMATION = "automation"
    LEARNING = "learning"
    AUDIT = "audit"
    ORCHESTRATION = "orchestration"


@dataclass
class RegisteredAgent:
    """Ein registrierter Agent"""
    agent_id: str
    name: str
    description: str
    status: AgentStatus
    capabilities: List[AgentCapability]
    file_path: str
    last_used: str
    success_rate: float
    usage_count: int
    dependencies: List[str]
    metadata: Dict[str, Any]


class UnifiedOrchestrationAgent:
    """
    🎯 Unified Orchestration Layer Agent
    
    Kombiniert:
    - Mission Control (Tracking)
    - Master Sommelier Orchestrator (Strategie)
    - DecisionLogger (Audit)
    - SystemAuditOrchestrator (System-Tracking)
    
    Aufgaben:
    1. Agent Registry erstellen
    2. Master Orchestrator bauen
    3. Task Routing
    4. Learning Feedback Loop
    5. Agent Chaos beseitigen (10x Lever)
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.logger = DecisionLogger()
        self.orchestrator = SystemAuditOrchestrator()
        self.master_sommelier = MasterSommelierOrchestrator()
        self.registry_db_path = self.workspace_path / "data" / "agent_registry.json"
        self.agents: Dict[str, RegisteredAgent] = {}
        self.task_queue: List[Dict] = []
        self.execution_history: List[Dict] = []
        
        self._load_registry()
    
    def _load_registry(self):
        """Lädt Agent Registry aus JSON-Datei"""
        if self.registry_db_path.exists():
            try:
                import json
                with open(self.registry_db_path, 'r') as f:
                    data = json.load(f)
                    for agent_id, agent_data in data.items():
                        # Convert enums back
                        agent_data['status'] = AgentStatus(agent_data['status'])
                        agent_data['capabilities'] = [AgentCapability(c) for c in agent_data['capabilities']]
                        self.agents[agent_id] = RegisteredAgent(**agent_data)
                print(f"✅ Loaded {len(self.agents)} agents from registry")
            except Exception as e:
                print(f"⚠️ Could not load registry: {e}")
    
    def _save_registry(self):
        """Speichert Agent Registry in JSON-Datei"""
        self.registry_db_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            import json
            data = {}
            for agent_id, agent in self.agents.items():
                agent_dict = {
                    'agent_id': agent.agent_id,
                    'name': agent.name,
                    'description': agent.description,
                    'status': agent.status.value,
                    'capabilities': [c.value for c in agent.capabilities],
                    'file_path': agent.file_path,
                    'last_used': agent.last_used,
                    'success_rate': agent.success_rate,
                    'usage_count': agent.usage_count,
                    'dependencies': agent.dependencies,
                    'metadata': agent.metadata
                }
                data[agent_id] = agent_dict
            
            with open(self.registry_db_path, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"✅ Saved {len(self.agents)} agents to registry")
        except Exception as e:
            print(f"❌ Could not save registry: {e}")
    
    async def register_agent(
        self,
        name: str,
        description: str,
        file_path: str,
        capabilities: List[AgentCapability],
        dependencies: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Registriert einen neuen Agent
        
        Returns:
            agent_id
        """
        with Mission(f"Register agent: {name}") as mission:
            mission.set_status(MissionStatus.RUNNING, "Registering agent")
            
            agent_id = f"agent_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            new_agent = RegisteredAgent(
                agent_id=agent_id,
                name=name,
                description=description,
                status=AgentStatus.ACTIVE,
                capabilities=capabilities,
                file_path=file_path,
                last_used=datetime.now().isoformat(),
                success_rate=1.0,
                usage_count=0,
                dependencies=dependencies or [],
                metadata=metadata or {}
            )
            
            self.agents[agent_id] = new_agent
            self._save_registry()
            
            # Im Audit System tracken
            self.orchestrator.add_path(
                name=name,
                path=file_path,
                description=description,
                status="active"
            )
            
            self.logger.log(
                actor="UnifiedOrchestrationAgent",
                zone="agent_registry",
                action="register_agent",
                payload=f"Registered agent: {name}",
                result=agent_id
            )
            
            mission.set_status(MissionStatus.COMPLETED_SUCCESSFULLY, "Agent registered")
            
            return agent_id
    
    async def route_task(self, task: str, required_capability: Optional[AgentCapability] = None) -> Optional[str]:
        """
        Routet eine Aufgabe an den besten Agent
        
        Returns:
            agent_id oder None
        """
        with Mission(f"Route task: {task[:50]}...") as mission:
            mission.set_status(MissionStatus.RUNNING, "Routing task")
            
            # 1. Filtere Agents nach Capability
            candidates = []
            for agent_id, agent in self.agents.items():
                if agent.status != AgentStatus.ACTIVE:
                    continue
                
                if required_capability and required_capability not in agent.capabilities:
                    continue
                
                candidates.append((agent_id, agent))
            
            if not candidates:
                mission.set_status(MissionStatus.FAILED_WITH_EXCEPTION, "No suitable agent found")
                return None
            
            # 2. Wähle besten Agent (Success Rate + Usage Count)
            best_agent_id, best_agent = max(
                candidates,
                key=lambda x: (x[1].success_rate, x[1].usage_count)
            )
            
            # 3. Update Agent Stats
            best_agent.usage_count += 1
            best_agent.last_used = datetime.now().isoformat()
            self._save_registry()
            
            self.logger.log(
                actor="UnifiedOrchestrationAgent",
                zone="task_routing",
                action="route_task",
                payload=f"Routed task to: {best_agent.name}",
                result=best_agent_id
            )
            
            mission.set_status(MissionStatus.COMPLETED_SUCCESSFULLY, "Task routed")
            
            return best_agent_id
    
    async def execute_task(self, task: str, agent_id: str) -> Dict[str, Any]:
        """
        Führt eine Aufgabe mit einem Agent aus
        
        Returns:
            Dict mit Ergebnis
        """
        with Mission(f"Execute task with agent: {agent_id}") as mission:
            mission.set_status(MissionStatus.RUNNING, "Executing task")
            
            if agent_id not in self.agents:
                mission.set_status(MissionStatus.FAILED_WITH_EXCEPTION, "Agent not found")
                return {"success": False, "error": "Agent not found"}
            
            agent = self.agents[agent_id]
            
            # Hier würde der Agent tatsächlich ausgeführt werden
            # Für Demo: Simuliere Ausführung
            result = {
                "success": True,
                "agent_name": agent.name,
                "task": task,
                "execution_time": 0.5,
                "timestamp": datetime.now().isoformat()
            }
            
            # Update Success Rate
            if result["success"]:
                current_success = agent.success_rate * (agent.usage_count - 1)
                agent.success_rate = (current_success + 1) / agent.usage_count
            
            self._save_registry()
            
            # In Execution History speichern
            self.execution_history.append({
                "timestamp": datetime.now().isoformat(),
                "agent_id": agent_id,
                "task": task,
                "result": result
            })
            
            self.logger.log(
                actor="UnifiedOrchestrationAgent",
                zone="task_execution",
                action="execute_task",
                payload=f"Executed task with: {agent.name}",
                result=str(result["success"])
            )
            
            mission.set_status(MissionStatus.COMPLETED_SUCCESSFULLY, "Task executed")
            
            return result
    
    async def learning_feedback_loop(self) -> Dict[str, Any]:
        """
        Führt den Learning Feedback Loop durch
        
        Returns:
            Dict mit Insights
        """
        with Mission("Learning Feedback Loop") as mission:
            mission.set_status(MissionStatus.RUNNING, "Analyzing execution history")
            
            # 1. Analysiere Execution History
            insights = []
            
            if not self.execution_history:
                insights.append("No execution history available")
            else:
                # Success Rate pro Agent
                agent_success = {}
                for entry in self.execution_history:
                    agent_id = entry["agent_id"]
                    if agent_id not in agent_success:
                        agent_success[agent_id] = {"total": 0, "success": 0}
                    agent_success[agent_id]["total"] += 1
                    if entry["result"]["success"]:
                        agent_success[agent_id]["success"] += 1
                
                for agent_id, stats in agent_success.items():
                    success_rate = stats["success"] / stats["total"] if stats["total"] > 0 else 0
                    if success_rate < 0.5:
                        insights.append(f"Agent {agent_id} has low success rate: {success_rate:.2f}")
                        # Agent deaktivieren oder optimieren
                        if agent_id in self.agents:
                            self.agents[agent_id].status = AgentStatus.INACTIVE
                
                self._save_registry()
            
            # 2. Master Sommelier um strategische Empfehlungen fragen
            if insights:
                # Note: MasterSommelierOrchestrator has process_user_request, not create_strategic_plan
                plan = await self.master_sommelier.process_user_request(
                    f"Optimize agent performance based on insights: {insights}"
                )
                strategic_recommendations = plan.get("strategic_recommendations", []) if isinstance(plan, dict) else []
            else:
                strategic_recommendations = []
            
            self.logger.log(
                actor="UnifiedOrchestrationAgent",
                zone="learning_loop",
                action="learning_feedback",
                payload=f"Generated {len(insights)} insights",
                result=str(len(strategic_recommendations))
            )
            
            mission.set_status(MissionStatus.COMPLETED_SUCCESSFULLY, "Learning loop complete")
            
            return {
                "insights": insights,
                "strategic_recommendations": strategic_recommendations,
                "timestamp": datetime.now().isoformat()
            }
    
    def get_agents_by_capability(self, capability: AgentCapability) -> List[RegisteredAgent]:
        """
        Gibt alle Agents mit einer Capability zurück
        
        Returns:
            Liste von Agents
        """
        return [agent for agent in self.agents.values() if capability in agent.capabilities]
    
    def get_top_agents(self, limit: int = 10) -> List[RegisteredAgent]:
        """
        Gibt die Top-Agents nach Success Rate zurück
        
        Returns:
            Liste von Agents sortiert nach Success Rate
        """
        active_agents = [a for a in self.agents.values() if a.status == AgentStatus.ACTIVE]
        sorted_agents = sorted(
            active_agents,
            key=lambda a: (a.success_rate, a.usage_count),
            reverse=True
        )
        return sorted_agents[:limit]
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Gibt Statistiken über die Agent Registry zurück
        
        Returns:
            Dict mit Statistiken
        """
        total_agents = len(self.agents)
        active_agents = len([a for a in self.agents.values() if a.status == AgentStatus.ACTIVE])
        
        if total_agents == 0:
            return {
                "total_agents": 0,
                "active_agents": 0,
                "average_success_rate": 0.0,
                "total_executions": len(self.execution_history),
                "capabilities": {}
            }
        
        avg_success_rate = sum(a.success_rate for a in self.agents.values()) / total_agents
        
        capabilities = {}
        for agent in self.agents.values():
            for cap in agent.capabilities:
                if cap.value not in capabilities:
                    capabilities[cap.value] = 0
                capabilities[cap.value] += 1
        
        return {
            "total_agents": total_agents,
            "active_agents": active_agents,
            "average_success_rate": avg_success_rate,
            "total_executions": len(self.execution_history),
            "capabilities": capabilities
        }


async def main():
    """Demo: Unified Orchestration Agent in Aktion"""
    agent = UnifiedOrchestrationAgent()
    
    print("🎯 Unified Orchestration Layer Agent Demo\n")
    
    # 1. Agent registrieren
    print("1. Registering agents...")
    agent_id1 = await agent.register_agent(
        name="Code Analyzer",
        description="Analyzes code structure and patterns",
        file_path="src/ai/code_analyzer.py",
        capabilities=[AgentCapability.CODE_ANALYSIS, AgentCapability.AUDIT]
    )
    print(f"   Registered: {agent_id1}")
    
    agent_id2 = await agent.register_agent(
        name="Strategic Advisor",
        description="Provides strategic recommendations",
        file_path="src/ai/master_sommelier_orchestrator.py",
        capabilities=[AgentCapability.STRATEGY, AgentCapability.ORCHESTRATION]
    )
    print(f"   Registered: {agent_id2}\n")
    
    # 2. Task routen
    print("2. Routing task...")
    routed_agent = await agent.route_task(
        "Analyze code structure",
        required_capability=AgentCapability.CODE_ANALYSIS
    )
    print(f"   Routed to: {routed_agent}\n")
    
    # 3. Task ausführen
    print("3. Executing task...")
    if routed_agent:
        result = await agent.execute_task("Analyze code structure", routed_agent)
        print(f"   Success: {result['success']}")
        print(f"   Agent: {result['agent_name']}\n")
    
    # 4. Learning Feedback Loop
    print("4. Learning feedback loop...")
    insights = await agent.learning_feedback_loop()
    print(f"   Insights: {len(insights['insights'])}")
    print(f"   Recommendations: {len(insights['strategic_recommendations'])}\n")
    
    # 5. Statistiken
    print("5. Statistics:")
    stats = agent.get_statistics()
    print(f"   Total agents: {stats['total_agents']}")
    print(f"   Active agents: {stats['active_agents']}")
    print(f"   Average success rate: {stats['average_success_rate']:.2f}")
    print(f"   Total executions: {stats['total_executions']}")
    print(f"   Capabilities: {stats['capabilities']}\n")


if __name__ == "__main__":
    asyncio.run(main())
