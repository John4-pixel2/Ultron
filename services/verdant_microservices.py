#!/usr/bin/env python3
"""
🌐 Verdent Microservices API
FastAPI endpoints for Verdent AI integration with your existing system
"""

import asyncio
import logging
from datetime import datetime
from typing import List, Optional, Dict, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import uvicorn

# Import Verdent components
from .verdant_gateway import (
    VerdentGateway, 
    VerdentTask, 
    AgentType, 
    TaskPriority, 
    AgentStatus,
    initialize_verdent_gateway,
    get_verdent_gateway
)
from ..config.verdant_mcp_config import get_mcp_config_for_environment

logger = logging.getLogger(__name__)

# Global task registry for monitoring
task_registry = {}
swarm_registry = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting Verdent Microservices API...")
    
    # Initialize Verdent Gateway
    config = {
        "base_url": "http://localhost:3000/api",
        "api_key": "your_verdent_api_key",  # Should come from env
        "workspace_id": "your_workspace_id",  # Should come from env
        "mcp_servers": get_mcp_config_for_environment("development")["mcpServers"]
    }
    
    initialize_verdent_gateway(config)
    logger.info("Verdent Gateway initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Verdent Microservices API...")

# Create FastAPI app
app = FastAPI(
    title="Verdent Gateway API",
    description="Microservices API for Verdent AI multi-agent system",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for API
class TaskRequest(BaseModel):
    mission: str = Field(..., description="Mission description for agents")
    agents: List[str] = Field(..., description="List of agent types to deploy")
    priority: int = Field(default=5, description="Task priority (1-10)")
    parallel: bool = Field(default=True, description="Run agents in parallel")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Additional context")
    timeout: Optional[int] = Field(default=300, description="Task timeout in seconds")

class AgentStatusResponse(BaseModel):
    agent_id: str
    task_id: str
    agent_type: str
    status: str
    progress: float = Field(default=0.0, description="Progress percentage (0-100)")
    output: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    execution_time: float = Field(default=0.0)
    confidence: float = Field(default=0.0)

class SwarmStatusResponse(BaseModel):
    swarm_id: str
    mission: str
    total_agents: int
    completed_agents: int
    failed_agents: int
    status: str
    execution_time: float
    results: List[AgentStatusResponse]

class MetricsResponse(BaseModel):
    total_tasks: int
    completed_tasks: int
    failed_tasks: int
    average_execution_time: float
    active_tasks: int
    total_swarms: int
    agent_utilization: Dict[str, int]
    knowledge_entries: int

# Dependency to get Verdent Gateway
async def get_verdent() -> VerdentGateway:
    gateway = get_verdent_gateway()
    if not gateway:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Verdent Gateway not initialized"
        )
    return gateway

# API Endpoints

@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint"""
    return {
        "service": "Verdent Gateway API",
        "status": "running",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check"""
    gateway = get_verdent_gateway()
    
    if not gateway:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "error": "Verdent Gateway not initialized"
            }
        )
    
    metrics = gateway.get_metrics()
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "gateway_metrics": metrics,
        "mcp_servers": len(gateway.mcp_servers)
    }

@app.post("/api/v1/verdant/swarm", tags=["Swarm Operations"])
async def create_swarm(
    request: TaskRequest, 
    background_tasks: BackgroundTasks,
    verdant: VerdentGateway = Depends(get_verdent)
):
    """
    Create a swarm of Verdent agents for parallel execution
    """
    try:
        # Convert string agent types to enum
        agent_types = []
        for agent_str in request.agents:
            try:
                agent_types.append(AgentType(agent_str))
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid agent type: {agent_str}. Valid types: {[a.value for a in AgentType]}"
                )
        
        # Launch swarm
        swarm_result = await verdant.orchestrate_swarm(
            mission=request.mission,
            agents=agent_types,
            context=request.context or {}
        )
        
        # Store in registry
        task_id = f"swarm_{datetime.now().timestamp()}"
        swarm_registry[task_id] = {
            "swarm_id": swarm_result.swarm_id,
            "mission": request.mission,
            "agents": request.agents,
            "status": "completed" if swarm_result.failed_agents == 0 else "partial",
            "created_at": datetime.now().isoformat(),
            "result": swarm_result
        }
        
        # Start background monitoring if needed
        background_tasks.add_task(monitor_swarm_health, swarm_result.swarm_id)
        
        return {
            "task_id": task_id,
            "swarm_id": swarm_result.swarm_id,
            "agent_ids": [r.task_id for r in swarm_result.results],
            "status": "initiated",
            "total_agents": swarm_result.total_agents,
            "completed_agents": swarm_result.completed_agents,
            "failed_agents": swarm_result.failed_agents,
            "execution_time": swarm_result.execution_time,
            "mission": request.mission
        }
        
    except Exception as e:
        logger.error(f"Swarm creation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Swarm creation failed: {str(e)}"
        )

@app.get("/api/v1/verdant/task/{task_id}", tags=["Task Monitoring"])
async def get_task_status(
    task_id: str,
    verdant: VerdentGateway = Depends(get_verdent)
):
    """Get status of a running task"""
    
    # Check swarm registry first
    if task_id in swarm_registry:
        swarm_info = swarm_registry[task_id]
        return {
            "task_id": task_id,
            "type": "swarm",
            "status": swarm_info["status"],
            "mission": swarm_info["mission"],
            "result": swarm_info["result"],
            "created_at": swarm_info["created_at"]
        }
    
    # Check individual task
    result = verdant.get_task_result(task_id)
    if result:
        return {
            "task_id": task_id,
            "type": "agent",
            "status": result.status.value,
            "agent_type": result.agent_type.value,
            "output": result.output,
            "error": result.error,
            "execution_time": result.execution_time,
            "confidence": result.confidence,
            "started_at": result.started_at,
            "completed_at": result.completed_at
        }
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Task not found"
    )

@app.get("/api/v1/verdant/metrics", tags=["Monitoring"])
async def get_metrics(
    verdant: VerdentGateway = Depends(get_verdent)
):
    """Get system metrics and performance data"""
    
    metrics = verdant.get_metrics()
    
    return MetricsResponse(**metrics)

@app.get("/api/v1/verdant/agents", tags=["Agent Management"])
async def list_agent_types():
    """List available agent types"""
    
    return {
        "agent_types": [
            {
                "type": agent.value,
                "description": get_agent_description(agent)
            }
            for agent in AgentType
        ]
    }

# Background tasks
async def monitor_swarm_health(swarm_id: str):
    """Monitor swarm health and performance"""
    
    verdant = get_verdent_gateway()
    if not verdant:
        return
    
    # Monitor for a reasonable time period
    for _ in range(60):  # Monitor for 5 minutes (60 * 5 seconds)
        await asyncio.sleep(5)
        
        result = verdant.get_swarm_result(swarm_id)
        if result and result.completed_at:
            # Swarm completed, log performance
            logger.info(f"Swarm {swarm_id} completed in {result.execution_time:.2f}s")
            break

# Utility functions
def get_agent_description(agent_type: AgentType) -> str:
    """Get description for agent type"""
    
    descriptions = {
        AgentType.FRONTEND: "Builds React/TypeScript frontend applications",
        AgentType.BACKEND: "Creates FastAPI/Node.js backend services",
        AgentType.TESTER: "Generates comprehensive test suites",
        AgentType.REVIEWER: "Reviews code quality and security",
        AgentType.DEVOPS: "Sets up CI/CD and deployment pipelines",
        AgentType.SECURITY: "Analyzes security vulnerabilities",
        AgentType.DATABASE: "Designs database schemas and migrations",
        AgentType.UI_UX: "Designs user interfaces and experiences"
    }
    
    return descriptions.get(agent_type, "Unknown agent type")

# Error handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Global exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "Internal server error", "detail": str(exc)}
    )

# Run application
if __name__ == "__main__":
    uvicorn.run(
        "services.verdant_microservices:app",
        host="0.0.0.0",
        port=8001,  # Different port to avoid conflicts
        reload=True,
        log_level="info"
    )
