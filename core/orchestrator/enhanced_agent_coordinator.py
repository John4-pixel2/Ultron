#!/usr/bin/env python3
"""
🍷 Enhanced Agent Coordinator
Verbesserte Multi-Agent-Koordination mit Parallel-Execution und Error-Recovery
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import json

# Add project root to path
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
import sys
sys.path.insert(0, str(PROJECT_ROOT))

from core.agents.base_agent import BaseAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AgentState(Enum):
    """Agent-Status für Koordination"""
    IDLE = "idle"
    BUSY = "busy"
    ERROR = "error"
    COMPLETED = "completed"


@dataclass
class AgentTask:
    """Task für einen einzelnen Agenten"""
    agent_name: str
    task_description: str
    task_data: Dict[str, Any]
    priority: int = 5
    dependencies: List[str] = None
    timeout_seconds: int = 300
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []


@dataclass
class AgentExecutionResult:
    """Ergebnis einer Agent-Ausführung"""
    agent_name: str
    success: bool
    result: Any
    execution_time: float
    error: Optional[str] = None
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


class EnhancedAgentCoordinator:
    """
    Verbesserter Agent-Koordinator mit:
    - Parallel-Execution ohne Konflikte
    - Dependency-Management
    - Error-Recovery
    - Resource-Tracking
    """
    
    def __init__(self, available_agents: Dict[str, BaseAgent]):
        self.available_agents = available_agents
        self.agent_states: Dict[str, AgentState] = {
            name: AgentState.IDLE for name in available_agents.keys()
        }
        self.active_tasks: Dict[str, AgentTask] = {}
        self.execution_history: List[AgentExecutionResult] = []
        self.task_queue: List[AgentTask] = []
        self.error_recovery_attempts: Dict[str, int] = {}
        self.max_recovery_attempts = 3
        
        logger.info(f"🍷 Enhanced Agent Coordinator initialized with {len(available_agents)} agents")
    
    def _get_agent(self, agent_name: str) -> Optional[BaseAgent]:
        """Holt einen Agenten sicher"""
        return self.available_agents.get(agent_name)
    
    def _update_agent_state(self, agent_name: str, state: AgentState):
        """Aktualisiert den Agent-Status"""
        if agent_name in self.agent_states:
            self.agent_states[agent_name] = state
            logger.debug(f"Agent {agent_name} state updated to {state.value}")
    
    def _can_execute_task(self, task: AgentTask) -> Tuple[bool, str]:
        """
        Prüft ob ein Task ausgeführt werden kann
        
        Returns:
            (can_execute, reason)
        """
        # Agent verfügbar?
        agent = self._get_agent(task.agent_name)
        if not agent:
            return False, f"Agent {task.agent_name} not found"
        
        # Agent nicht busy?
        if self.agent_states.get(task.agent_name) == AgentState.BUSY:
            return False, f"Agent {task.agent_name} is busy"
        
        # Dependencies erfüllt?
        for dep_agent in task.dependencies:
            if self.agent_states.get(dep_agent) != AgentState.COMPLETED:
                return False, f"Dependency {dep_agent} not completed"
        
        return True, "Task can be executed"
    
    async def _execute_single_task(self, task: AgentTask) -> AgentExecutionResult:
        """
        Führt einen einzelnen Task aus
        
        Args:
            task: Der auszuführende Task
            
        Returns:
            AgentExecutionResult
        """
        agent_name = task.agent_name
        agent = self._get_agent(agent_name)
        
        if not agent:
            return AgentExecutionResult(
                agent_name=agent_name,
                success=False,
                result=None,
                execution_time=0.0,
                error=f"Agent {agent_name} not found"
            )
        
        self._update_agent_state(agent_name, AgentState.BUSY)
        start_time = datetime.now()
        
        try:
            # Timeout-Handling
            result = await asyncio.wait_for(
                agent.handle_message(task.task_description),
                timeout=task.timeout_seconds
            )
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            execution_result = AgentExecutionResult(
                agent_name=agent_name,
                success=True,
                result=result,
                execution_time=execution_time
            )
            
            self._update_agent_state(agent_name, AgentState.COMPLETED)
            logger.info(f"✅ Agent {agent_name} completed task in {execution_time:.2f}s")
            
        except asyncio.TimeoutError:
            execution_time = (datetime.now() - start_time).total_seconds()
            execution_result = AgentExecutionResult(
                agent_name=agent_name,
                success=False,
                result=None,
                execution_time=execution_time,
                error=f"Task timeout after {task.timeout_seconds}s"
            )
            self._update_agent_state(agent_name, AgentState.ERROR)
            logger.error(f"⏱️ Agent {agent_name} timeout after {execution_time:.2f}s")
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            execution_result = AgentExecutionResult(
                agent_name=agent_name,
                success=False,
                result=None,
                execution_time=execution_time,
                error=str(e)
            )
            self._update_agent_state(agent_name, AgentState.ERROR)
            logger.error(f"❌ Agent {agent_name} failed: {e}")
        
        # In History speichern
        self.execution_history.append(execution_result)
        
        # Error-Recovery Counter zurücksetzen bei Erfolg
        if execution_result.success:
            self.error_recovery_attempts[agent_name] = 0
        
        return execution_result
    
    async def _attempt_error_recovery(self, failed_result: AgentExecutionResult) -> Optional[AgentExecutionResult]:
        """
        Versucht Error-Recovery für fehlgeschlagene Tasks
        
        Args:
            failed_result: Das fehlgeschlagene Ergebnis
            
        Returns:
            AgentExecutionResult oder None wenn Recovery nicht möglich
        """
        agent_name = failed_result.agent_name
        
        # Recovery-Counter erhöhen
        self.error_recovery_attempts[agent_name] = self.error_recovery_attempts.get(agent_name, 0) + 1
        
        if self.error_recovery_attempts[agent_name] > self.max_recovery_attempts:
            logger.warning(f"🛑 Max recovery attempts ({self.max_recovery_attempts}) reached for {agent_name}")
            return None
        
        logger.info(f"🔄 Attempting error recovery {self.error_recovery_attempts[agent_name]}/{self.max_recovery_attempts} for {agent_name}")
        
        # Agent-Status zurücksetzen
        self._update_agent_state(agent_name, AgentState.IDLE)
        
        # Kurze Pause vor Retry
        await asyncio.sleep(2 ** self.error_recovery_attempts[agent_name])  # Exponential backoff
        
        # Task neu ausführen (wäre in Realität mit Original-Task-Daten)
        # Hier vereinfacht mit leiem Task
        recovery_task = AgentTask(
            agent_name=agent_name,
            task_description="Recovery attempt",
            task_data={}
        )
        
        return await self._execute_single_task(recovery_task)
    
    async def execute_tasks_parallel(self, tasks: List[AgentTask]) -> List[AgentExecutionResult]:
        """
        Führt Tasks parallel aus (ohne Dependencies)
        
        Args:
            tasks: Liste der Tasks
            
        Returns:
            Liste von AgentExecutionResult
        """
        logger.info(f"🚀 Executing {len(tasks)} tasks in parallel")
        
        # Tasks filtern die ausgeführt werden können
        executable_tasks = []
        for task in tasks:
            can_execute, reason = self._can_execute_task(task)
            if can_execute:
                executable_tasks.append(task)
            else:
                logger.warning(f"⚠️ Task for {task.agent_name} cannot execute: {reason}")
        
        # Parallel execution
        results = await asyncio.gather(
            *[self._execute_single_task(task) for task in executable_tasks],
            return_exceptions=True
        )
        
        # Results verarbeiten
        final_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"❌ Exception in task {i}: {result}")
                final_results.append(AgentExecutionResult(
                    agent_name=executable_tasks[i].agent_name,
                    success=False,
                    result=None,
                    execution_time=0.0,
                    error=str(result)
                ))
            else:
                final_results.append(result)
        
        # Error-Recovery für fehlgeschlagene Tasks
        for result in final_results:
            if not result.success:
                recovery_result = await self._attempt_error_recovery(result)
                if recovery_result and recovery_result.success:
                    # Original-Ergebnis mit Recovery-Ergebnis ersetzen
                    final_results[final_results.index(result)] = recovery_result
        
        return final_results
    
    async def execute_tasks_sequential(self, tasks: List[AgentTask]) -> List[AgentExecutionResult]:
        """
        Führt Tasks sequentiell aus (mit Dependencies)
        
        Args:
            tasks: Liste der Tasks (sortiert nach Dependencies)
            
        Returns:
            Liste von AgentExecutionResult
        """
        logger.info(f"🚀 Executing {len(tasks)} tasks sequentially")
        
        results = []
        
        for task in tasks:
            # Warten auf Dependencies
            for dep_agent in task.dependencies:
                while self.agent_states.get(dep_agent) != AgentState.COMPLETED:
                    await asyncio.sleep(0.5)
            
            # Task ausführen
            can_execute, reason = self._can_execute_task(task)
            if can_execute:
                result = await self._execute_single_task(task)
                results.append(result)
            else:
                logger.warning(f"⚠️ Task for {task.agent_name} cannot execute: {reason}")
                results.append(AgentExecutionResult(
                    agent_name=task.agent_name,
                    success=False,
                    result=None,
                    execution_time=0.0,
                    error=reason
                ))
        
        return results
    
    async def execute_tasks_smart(self, tasks: List[AgentTask]) -> List[AgentExecutionResult]:
        """
        Intelligente Task-Ausführung:
        - Parallel wo möglich
        - Sequentiell wo nötig (Dependencies)
        
        Args:
            tasks: Liste der Tasks
            
        Returns:
            Liste von AgentExecutionResult
        """
        logger.info(f"🚀 Executing {len(tasks)} tasks with smart scheduling")
        
        # Tasks in Dependency-Levels aufteilen
        levels = self._organize_tasks_by_dependency_levels(tasks)
        
        all_results = []
        
        for level_num, level_tasks in enumerate(levels):
            logger.info(f"📋 Executing dependency level {level_num} with {len(level_tasks)} tasks")
            
            # Tasks innerhalb eines Levels parallel ausführen
            level_results = await self.execute_tasks_parallel(level_tasks)
            all_results.extend(level_results)
        
        return all_results
    
    def _organize_tasks_by_dependency_levels(self, tasks: List[AgentTask]) -> List[List[AgentTask]]:
        """
        Organisiert Tasks in Dependency-Levels für parallele Ausführung
        
        Args:
            tasks: Liste der Tasks
            
        Returns:
            Liste von Task-Listen (jede Liste = ein Dependency-Level)
        """
        levels = []
        remaining_tasks = tasks.copy()
        
        while remaining_tasks:
            # Finde Tasks ohne Dependencies oder deren Dependencies bereits erfüllt
            current_level = []
            completed_agents = set()
            
            # Berechne bereits completed Agents aus vorherigen Levels
            for level in levels:
                for task in level:
                    completed_agents.add(task.agent_name)
            
            # Finde Tasks whose dependencies are all in completed_agents
            for task in remaining_tasks[:]:
                deps_satisfied = all(dep in completed_agents for dep in task.dependencies)
                if deps_satisfied:
                    current_level.append(task)
                    remaining_tasks.remove(task)
            
            if not current_level:
                # Circular dependency oder kein Fortschritt
                logger.warning("⚠️ No tasks can be executed - possible circular dependency")
                current_level = remaining_tasks[:1]  # Force one task
                remaining_tasks = remaining_tasks[1:]
            
            levels.append(current_level)
        
        return levels
    
    def get_agent_status_report(self) -> Dict[str, Any]:
        """
        Gibt einen detaillierten Status-Report zurück
        
        Returns:
            Status-Report Dictionary
        """
        successful_executions = sum(1 for r in self.execution_history if r.success)
        total_executions = len(self.execution_history)
        success_rate = successful_executions / total_executions if total_executions > 0 else 0.0
        
        avg_execution_time = (
            sum(r.execution_time for r in self.execution_history) / total_executions
            if total_executions > 0 else 0.0
        )
        
        return {
            "total_agents": len(self.available_agents),
            "agent_states": {name: state.value for name, state in self.agent_states.items()},
            "active_tasks": len(self.active_tasks),
            "queued_tasks": len(self.task_queue),
            "total_executions": total_executions,
            "successful_executions": successful_executions,
            "success_rate": success_rate,
            "avg_execution_time": avg_execution_time,
            "error_recovery_attempts": dict(self.error_recovery_attempts)
        }
    
    def reset_agent_states(self):
        """Setzt alle Agent-States zurück"""
        for agent_name in self.agent_states:
            self.agent_states[agent_name] = AgentState.IDLE
        logger.info("🔄 All agent states reset to IDLE")


# Convenience Functions
def create_standard_task_pipeline(objective: str) -> List[AgentTask]:
    """
    Erstellt eine Standard Task-Pipeline für ein Objective
    
    Args:
        objective: Das zu verarbeitende Objective
        
    Returns:
        Liste von AgentTasks
    """
    objective_lower = objective.lower()
    
    tasks = []
    
    # Research Phase
    if any(word in objective_lower for word in ["analyse", "research", "untersuche"]):
        tasks.append(AgentTask(
            agent_name="ContextualRetrieverAgent",
            task_description=f"Research: {objective}",
            task_data={"objective": objective, "phase": "research"},
            priority=1
        ))
    
    # Planning Phase
    if any(word in objective_lower for word in ["plan", "design", "architektur"]):
        tasks.append(AgentTask(
            agent_name="ArchitectAgent",
            task_description=f"Planning: {objective}",
            task_data={"objective": objective, "phase": "planning"},
            priority=2,
            dependencies=["ContextualRetrieverAgent"] if tasks else []
        ))
    
    # Execution Phase
    if any(word in objective_lower for word in ["code", "implement", "entwickeln"]):
        tasks.append(AgentTask(
            agent_name="CodeAuditorAgent",
            task_description=f"Execution: {objective}",
            task_data={"objective": objective, "phase": "execution"},
            priority=3,
            dependencies=["ArchitectAgent"] if len(tasks) >= 2 else []
        ))
    
    # Validation Phase
    if any(word in objective_lower for word in ["test", "validiere", "prüfe"]):
        tasks.append(AgentTask(
            agent_name="TruthValidatorAgent",
            task_description=f"Validation: {objective}",
            task_data={"objective": objective, "phase": "validation"},
            priority=4,
            dependencies=["CodeAuditorAgent"] if len(tasks) >= 3 else []
        ))
    
    # Default: Alle Phasen
    if not tasks:
        tasks = [
            AgentTask(
                agent_name="ContextualRetrieverAgent",
                task_description=f"Research: {objective}",
                task_data={"objective": objective},
                priority=1
            ),
            AgentTask(
                agent_name="ArchitectAgent",
                task_description=f"Planning: {objective}",
                task_data={"objective": objective},
                priority=2,
                dependencies=["ContextualRetrieverAgent"]
            ),
            AgentTask(
                agent_name="CodeAuditorAgent",
                task_description=f"Execution: {objective}",
                task_data={"objective": objective},
                priority=3,
                dependencies=["ArchitectAgent"]
            )
        ]
    
    return tasks


# Example Usage
if __name__ == "__main__":
    async def example_usage():
        # Mock Agents für Demo
        from core.agents.shadow_sommelier_agent import ShadowSommelierAgent
        
        mock_agents = {
            "ShadowSommelierAgent": ShadowSommelierAgent(),
            "ContextualRetrieverAgent": ShadowSommelierAgent(name="ContextualRetrieverAgent"),
            "ArchitectAgent": ShadowSommelierAgent(name="ArchitectAgent"),
            "CodeAuditorAgent": ShadowSommelierAgent(name="CodeAuditorAgent")
        }
        
        coordinator = EnhancedAgentCoordinator(mock_agents)
        
        # Standard Task Pipeline erstellen
        objective = "Analysiere die Swarm-Orchestrator Implementierung"
        tasks = create_standard_task_pipeline(objective)
        
        print(f"📋 Created {len(tasks)} tasks for objective: {objective}")
        
        # Smart Execution
        results = await coordinator.execute_tasks_smart(tasks)
        
        print(f"\n✅ Execution completed with {len(results)} results")
        
        # Status Report
        report = coordinator.get_agent_status_report()
        print(f"\n📊 Status Report:")
        print(json.dumps(report, indent=2, default=str))
    
    asyncio.run(example_usage())
