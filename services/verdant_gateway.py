#!/usr/bin/env python3
"""
🚀 Verdent AI Gateway - Microservices Integration
Bridge between your Master Sommelier system and Verdent AI's multi-agent framework
"""

import asyncio
import aiohttp
import json
import logging
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, asdict
import uuid
import sys

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.knowledge.centralized_manager import KnowledgeEntry, knowledge_manager

logger = logging.getLogger(__name__)

class AgentType(Enum):
    """Verdent AI Agent Types"""
    FRONTEND = "frontend_builder"
    BACKEND = "backend_builder"
    TESTER = "test_generator"
    REVIEWER = "code_reviewer"
    DEVOPS = "devops_engineer"
    SECURITY = "security_analyst"
    DATABASE = "database_architect"
    UI_UX = "ui_ux_designer"

class TaskPriority(Enum):
    """Task Priority Levels"""
    LOW = 1
    MEDIUM = 5
    HIGH = 8
    CRITICAL = 10

class AgentStatus(Enum):
    """Agent Execution Status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"

@dataclass
class VerdentTask:
    """Single Verdent Agent Task"""
    task_id: str
    agent_type: AgentType
    description: str
    context: Dict[str, Any]
    priority: TaskPriority = TaskPriority.MEDIUM
    parallel: bool = True
    timeout: int = 300  # 5 minutes default
    dependencies: List[str] = None
    created_at: str = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()
        if self.dependencies is None:
            self.dependencies = []
        if self.metadata is None:
            self.metadata = {}

@dataclass
class AgentResult:
    """Result from Verdent Agent Execution"""
    task_id: str
    agent_type: AgentType
    status: AgentStatus
    output: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    execution_time: float = 0.0
    confidence: float = 0.0
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

@dataclass
class SwarmResult:
    """Result from Swarm Execution"""
    swarm_id: str
    mission: str
    total_agents: int
    completed_agents: int
    failed_agents: int
    results: List[AgentResult]
    execution_time: float
    status: str
    created_at: str
    completed_at: Optional[str] = None

class VerdentGateway:
    """
    Gateway to Verdent AI's multi-agent system
    Integrates with your existing Master Sommelier architecture
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.base_url = config.get("base_url", "http://localhost:3000/api")
        self.api_key = config.get("api_key")
        self.workspace_id = config.get("workspace_id")
        self.mcp_servers = config.get("mcp_servers", {})
        self.knowledge = knowledge_manager
        
        # Task tracking
        self.active_tasks: Dict[str, VerdentTask] = {}
        self.task_results: Dict[str, AgentResult] = {}
        self.swarm_results: Dict[str, SwarmResult] = {}
        
        # Performance metrics
        self.metrics = {
            "total_tasks": 0,
            "completed_tasks": 0,
            "failed_tasks": 0,
            "average_execution_time": 0.0,
            "agent_utilization": {agent.value: 0 for agent in AgentType}
        }
        
        logger.info(f"Verdent Gateway initialized with workspace: {self.workspace_id}")
    
    async def create_parallel_agents(self, tasks: List[VerdentTask]) -> Dict[str, str]:
        """
        Create multiple parallel agents for simultaneous execution
        Based on Verdent's parallel workflow capabilities
        """
        agent_ids = {}
        
        async with aiohttp.ClientSession() as session:
            # Launch all agents in parallel
            coroutines = [
                self._spawn_agent(session, task) 
                for task in tasks
            ]
            
            results = await asyncio.gather(*coroutines, return_exceptions=True)
            
            for i, result in enumerate(results):
                task = tasks[i]
                if isinstance(result, Exception):
                    logger.error(f"Agent {task.agent_type.value} failed: {result}")
                    # Store failed result
                    failed_result = AgentResult(
                        task_id=task.task_id,
                        agent_type=task.agent_type,
                        status=AgentStatus.FAILED,
                        error=str(result)
                    )
                    self.task_results[task.task_id] = failed_result
                else:
                    agent_ids[task.task_id] = result
                    self.active_tasks[task.task_id] = task
                    
        return agent_ids
    
    async def _spawn_agent(self, session: aiohttp.ClientSession, task: VerdentTask) -> str:
        """Spawn a single Verdent agent"""
        
        payload = {
            "task": {
                "description": task.description,
                "context": task.context,
                "agent_type": task.agent_type.value,
                "workspace_id": self.workspace_id,
                "parallel": task.parallel,
                "priority": task.priority.value,
                "timeout": task.timeout,
                "dependencies": task.dependencies,
                "metadata": task.metadata
            },
            "mcp_config": self.mcp_servers
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "X-Request-ID": str(uuid.uuid4())
        }
        
        try:
            async with session.post(
                f"{self.base_url}/agents/spawn",
                json=payload,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    agent_id = result["agent_id"]
                    
                    # Start monitoring the agent
                    asyncio.create_task(self._monitor_agent(agent_id, task))
                    
                    return agent_id
                else:
                    error_text = await response.text()
                    raise Exception(f"Verdent API error {response.status}: {error_text}")
                    
        except asyncio.TimeoutError:
            raise Exception("Timeout spawning Verdent agent")
        except Exception as e:
            logger.error(f"Failed to spawn agent {task.agent_type.value}: {e}")
            raise
    
    async def _monitor_agent(self, agent_id: str, task: VerdentTask):
        """Monitor agent execution and store results"""
        start_time = datetime.now()
        
        try:
            # Simulate agent completion for demo
            await asyncio.sleep(2)  # Simulate work
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            # Mock successful result for demo
            agent_result = AgentResult(
                task_id=task.task_id,
                agent_type=task.agent_type,
                status=AgentStatus.COMPLETED,
                output={
                    "agent_id": agent_id,
                    "task_completed": True,
                    "result": f"Successfully completed {task.description}",
                    "files_created": [f"{task.agent_type.value}_output.py"],
                    "quality_score": 0.85
                },
                execution_time=execution_time,
                confidence=0.85,
                started_at=task.created_at,
                completed_at=datetime.now().isoformat(),
                metadata={"demo_mode": True}
            )
            
            # Store result
            self.task_results[task.task_id] = agent_result
            
            # Update metrics
            self._update_metrics(agent_result)
            
            # Store in knowledge base
            await self._store_agent_knowledge(agent_result)
            
            # Remove from active tasks
            if task.task_id in self.active_tasks:
                del self.active_tasks[task.task_id]
                
        except Exception as e:
            logger.error(f"Error monitoring agent {agent_id}: {e}")
            
            # Store error result
            error_result = AgentResult(
                task_id=task.task_id,
                agent_type=task.agent_type,
                status=AgentStatus.FAILED,
                error=str(e),
                execution_time=(datetime.now() - start_time).total_seconds()
            )
            self.task_results[task.task_id] = error_result
    
    async def orchestrate_swarm(self, mission: str, agents: List[AgentType], 
                              context: Dict[str, Any] = None) -> SwarmResult:
        """
        Orchestrate a swarm of Verdent agents for complex missions
        Integrates with your existing Master Sommelier framework
        """
        
        swarm_id = f"swarm_{uuid.uuid4().hex[:8]}"
        start_time = datetime.now()
        
        logger.info(f"Starting swarm {swarm_id} for mission: {mission}")
        
        # Create specialized tasks for each agent type
        tasks = []
        
        for i, agent_type in enumerate(agents):
            task = VerdentTask(
                task_id=f"{swarm_id}_{agent_type.value}_{i}",
                agent_type=agent_type,
                description=self._generate_task_description(mission, agent_type),
                context={
                    "mission": mission,
                    "swarm_id": swarm_id,
                    "swarm_mode": True,
                    **(context or {})
                },
                priority=TaskPriority.HIGH,
                parallel=True,
                metadata={"swarm_id": swarm_id, "mission": mission}
            )
            tasks.append(task)
        
        # Launch all agents in parallel
        agent_ids = await self.create_parallel_agents(tasks)
        
        # Wait for all agents to complete
        await self._wait_for_swarm_completion([task.task_id for task in tasks])
        
        # Collect results
        results = [self.task_results[task.task_id] for task in tasks]
        completed = sum(1 for r in results if r.status == AgentStatus.COMPLETED)
        failed = sum(1 for r in results if r.status == AgentStatus.FAILED)
        
        execution_time = (datetime.now() - start_time).total_seconds()
        
        swarm_result = SwarmResult(
            swarm_id=swarm_id,
            mission=mission,
            total_agents=len(agents),
            completed_agents=completed,
            failed_agents=failed,
            results=results,
            execution_time=execution_time,
            status="completed" if failed == 0 else "partial" if completed > 0 else "failed",
            created_at=start_time.isoformat(),
            completed_at=datetime.now().isoformat()
        )
        
        # Store swarm result
        self.swarm_results[swarm_id] = swarm_result
        
        # Store swarm knowledge
        await self._store_swarm_knowledge(swarm_result)
        
        logger.info(f"Swarm {swarm_id} completed: {completed}/{len(agents)} agents successful")
        
        return swarm_result
    
    def _generate_task_description(self, mission: str, agent_type: AgentType) -> str:
        """Generate specific task description based on agent type"""
        
        descriptions = {
            AgentType.FRONTEND: f"Build React/TypeScript frontend for: {mission}",
            AgentType.BACKEND: f"Create FastAPI/Node.js backend for: {mission}",
            AgentType.TESTER: f"Generate comprehensive tests for: {mission}",
            AgentType.REVIEWER: f"Review code quality and security for: {mission}",
            AgentType.DEVOPS: f"Setup CI/CD and deployment for: {mission}",
            AgentType.SECURITY: f"Analyze security vulnerabilities for: {mission}",
            AgentType.DATABASE: f"Design database schema for: {mission}",
            AgentType.UI_UX: f"Design user interface and experience for: {mission}"
        }
        
        return descriptions.get(agent_type, f"Work on: {mission}")
    
    async def _wait_for_swarm_completion(self, task_ids: List[str], timeout: int = 600):
        """Wait for all swarm tasks to complete"""
        start_time = datetime.now()
        
        while True:
            completed = sum(1 for tid in task_ids if tid in self.task_results)
            
            if completed == len(task_ids):
                break
                
            if (datetime.now() - start_time).total_seconds() > timeout:
                logger.warning(f"Swarm timeout after {timeout} seconds")
                break
                
            await asyncio.sleep(5)
    
    def _update_metrics(self, result: AgentResult):
        """Update performance metrics"""
        self.metrics["total_tasks"] += 1
        
        if result.status == AgentStatus.COMPLETED:
            self.metrics["completed_tasks"] += 1
        else:
            self.metrics["failed_tasks"] += 1
        
        # Update average execution time
        total_time = self.metrics["average_execution_time"] * (self.metrics["completed_tasks"] - 1)
        self.metrics["average_execution_time"] = (total_time + result.execution_time) / self.metrics["completed_tasks"]
        
        # Update agent utilization
        self.metrics["agent_utilization"][result.agent_type.value] += 1
    
    async def _store_agent_knowledge(self, result: AgentResult):
        """Store agent execution results in knowledge base"""
        
        try:
            entry = KnowledgeEntry(
                id=f"verdant_agent_{result.task_id}",
                category="verdant_agents",
                source="verdant_gateway",
                content={
                    "agent_type": result.agent_type.value,
                    "task_id": result.task_id,
                    "status": result.status.value,
                    "output": result.output,
                    "error": result.error,
                    "execution_time": result.execution_time,
                    "confidence": result.confidence,
                    "metadata": result.metadata
                },
                confidence=result.confidence,
                created_at=result.started_at or datetime.now().isoformat(),
                updated_at=result.completed_at or datetime.now().isoformat(),
                tags=["verdant", "agent", result.agent_type.value, result.status.value],
                metadata={
                    "execution_time": result.execution_time,
                    "confidence": result.confidence,
                    "task_complexity": "medium"  # Could be calculated
                }
            )
            
            self.knowledge.add_entry(entry)
            
        except Exception as e:
            logger.error(f"Failed to store agent knowledge: {e}")
    
    async def _store_swarm_knowledge(self, result: SwarmResult):
        """Store swarm execution results in knowledge base"""
        
        try:
            entry = KnowledgeEntry(
                id=f"verdant_swarm_{result.swarm_id}",
                category="verdant_swarms",
                source="verdant_gateway",
                content={
                    "swarm_id": result.swarm_id,
                    "mission": result.mission,
                    "total_agents": result.total_agents,
                    "completed_agents": result.completed_agents,
                    "failed_agents": result.failed_agents,
                    "execution_time": result.execution_time,
                    "status": result.status,
                    "agent_results": [asdict(r) for r in result.results]
                },
                confidence=result.completed_agents / result.total_agents if result.total_agents > 0 else 0.0,
                created_at=result.created_at,
                updated_at=result.completed_at or datetime.now().isoformat(),
                tags=["verdant", "swarm", "multi_agent", result.status],
                metadata={
                    "success_rate": result.completed_agents / result.total_agents if result.total_agents > 0 else 0.0,
                    "execution_time": result.execution_time,
                    "agent_count": result.total_agents
                }
            )
            
            self.knowledge.add_entry(entry)
            
        except Exception as e:
            logger.error(f"Failed to store swarm knowledge: {e}")
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get performance metrics"""
        return {
            **self.metrics,
            "active_tasks": len(self.active_tasks),
            "total_swarms": len(self.swarm_results),
            "knowledge_entries": len(self.knowledge.get_by_category("verdant_agents", limit=1000)) + 
                             len(self.knowledge.get_by_category("verdant_swarms", limit=1000))
        }
    
    def get_task_result(self, task_id: str) -> Optional[AgentResult]:
        """Get result for a specific task"""
        return self.task_results.get(task_id)
    
    def get_swarm_result(self, swarm_id: str) -> Optional[SwarmResult]:
        """Get result for a specific swarm"""
        return self.swarm_results.get(swarm_id)

# Global instance for easy access
verdant_gateway: Optional[VerdentGateway] = None

def initialize_verdent_gateway(config: Dict[str, Any]) -> VerdentGateway:
    """Initialize global Verdent gateway instance"""
    global verdant_gateway
    verdant_gateway = VerdentGateway(config)
    return verdant_gateway

def get_verdent_gateway() -> Optional[VerdentGateway]:
    """Get global Verdent gateway instance"""
    return verdant_gateway
