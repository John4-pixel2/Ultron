#!/usr/bin/env python3
"""
🌐 Hybrid API Endpoints
RESTful API für Master Sommelier + Verdent Integration
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import asyncio
import logging
from datetime import datetime

# Add project root to path
import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from integration.master_sommelier_verdant_bridge import (
    get_hybrid_bridge, 
    initialize_hybrid_bridge,
    HybridTaskResult
)

logger = logging.getLogger(__name__)

# FastAPI App
app = FastAPI(
    title="Master Sommelier + Verdent Hybrid API",
    description="Intelligente Task-Verteilung zwischen lokalen LLM und Verdent Multi-Agenten",
    version="2.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic Models
class TaskRequest(BaseModel):
    request: str = Field(..., description="Task in natürlicher Sprache")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Zusätzlicher Kontext")
    priority: str = Field(default="medium", description="Priority: low, medium, high")
    privacy_level: str = Field(default="auto", description="Privacy: auto, high, medium, low")

class TaskResponse(BaseModel):
    task_id: str
    original_request: str
    execution_engine: str
    analysis: Dict[str, Any]
    result: Dict[str, Any]
    execution_time: float
    success: bool
    confidence: float
    recommendations: List[str]

class MetricsResponse(BaseModel):
    total_requests: int
    local_executions: int
    verdant_executions: int
    hybrid_executions: int
    success_rate: float
    average_routing_time: float
    local_percentage: float
    verdent_percentage: float
    hybrid_percentage: float
    verdant_available: bool
    master_sommelier_available: bool

# Dependency
async def get_bridge():
    """Holt oder initialisiert die Hybrid Bridge"""
    bridge = get_hybrid_bridge()
    if not bridge:
        bridge = initialize_hybrid_bridge()
    return bridge

# API Endpoints

@app.get("/")
async def root():
    """Health Check"""
    return {
        "service": "Master Sommelier + Verdent Hybrid API",
        "status": "running",
        "timestamp": datetime.now().isoformat(),
        "version": "2.0.0"
    }

@app.post("/api/v2/hybrid/task", response_model=TaskResponse)
async def execute_hybrid_task(
    request: TaskRequest,
    background_tasks: BackgroundTasks,
    bridge = get_hybrid_bridge()
):
    """
    Führt Task mit intelligenter Engine-Auswahl aus
    """
    try:
        # Task ausführen
        result = await bridge.intelligent_task_distribution(
            request.request,
            request.context
        )
        
        # Recommendations generieren
        recommendations = []
        if result.execution_engine == "local":
            recommendations.append("Task war privacy-sensitiv - lokal ausgeführt")
        elif result.execution_engine == "verdant":
            recommendations.append("Komplexe Task - Verdent Multi-Agenten genutzt")
        else:
            recommendations.append("Hybrid-Ansatz - Lokale Analyse + Verdent Execution")
        
        if not result.success:
            recommendations.append("Task fehlgeschlagen - bitte erneut versuchen")
        
        # Background Task für Monitoring
        background_tasks.add_task(monitor_task_performance, result.task_id)
        
        return TaskResponse(
            task_id=result.task_id,
            original_request=result.original_request,
            execution_engine=result.execution_engine,
            analysis=result.analysis.__dict__,
            result=result.result,
            execution_time=result.execution_time,
            success=result.success,
            confidence=result.confidence,
            recommendations=recommendations
        )
        
    except Exception as e:
        logger.error(f"❌ Hybrid Task Ausführung fehlgeschlagen: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v2/hybrid/metrics", response_model=MetricsResponse)
async def get_hybrid_metrics(bridge = get_hybrid_bridge()):
    """Gibt Hybrid-System-Metriken zurück"""
    
    try:
        metrics = bridge.get_routing_metrics()
        return MetricsResponse(**metrics)
    except Exception as e:
        logger.error(f"❌ Metrics Abruf fehlgeschlagen: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v2/hybrid/insights")
async def get_proactive_insights(bridge = get_hybrid_bridge()):
    """Gibt proaktive Insights von beiden Systemen zurück"""
    
    try:
        insights = await bridge.get_proactive_insights()
        return {
            "insights": [
                {
                    "type": insight.type,
                    "title": insight.title,
                    "description": insight.description,
                    "confidence": insight.confidence,
                    "priority": insight.priority,
                    "action_items": insight.action_items,
                    "context": insight.context
                }
                for insight in insights
            ],
            "total_insights": len(insights),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Insights Abruf fehlgeschlagen: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v2/hybrid/engines")
async def get_available_engines():
    """Zeigt verfügbare Execution Engines"""
    
    bridge = get_hybrid_bridge()
    metrics = bridge.get_routing_metrics()
    
    return {
        "engines": [
            {
                "name": "master_sommelier",
                "description": "Lokale LLM-Ausführung mit Master Sommelier",
                "available": True,
                "best_for": ["Privacy-sensitive tasks", "Simple requests", "Quick analysis"]
            },
            {
                "name": "verdant",
                "description": "Multi-Agent Swarm mit Verdent AI",
                "available": metrics.get("verdant_available", False),
                "best_for": ["Complex tasks", "Parallel execution", "Multi-domain problems"]
            },
            {
                "name": "hybrid",
                "description": "Kombination aus lokaler Analyse + Verdent Execution",
                "available": True,
                "best_for": ["Medium complexity", "Balanced approach", "Learning tasks"]
            }
        ],
        "current_status": metrics
    }

@app.get("/api/v2/hybrid/health")
async def health_check():
    """Detaillierter Health Check"""
    
    bridge = get_hybrid_bridge()
    metrics = bridge.get_routing_metrics()
    
    health_status = {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "master_sommelier": {
                "status": "healthy" if metrics.get("master_sommelier_available") else "unhealthy",
                "description": "Lokale LLM Engine"
            },
            "verdant": {
                "status": "healthy" if metrics.get("verdant_available") else "unavailable",
                "description": "Multi-Agent System"
            },
            "hybrid_bridge": {
                "status": "healthy",
                "description": "Intelligent Routing Layer"
            }
        },
        "performance": {
            "total_requests": metrics.get("total_requests", 0),
            "success_rate": metrics.get("success_rate", 0.0),
            "average_response_time": metrics.get("average_routing_time", 0.0)
        }
    }
    
    # Overall Status bestimmen
    if not metrics.get("master_sommelier_available"):
        health_status["status"] = "degraded"
    elif metrics.get("success_rate", 0.0) < 0.8:
        health_status["status"] = "degraded"
    
    return health_status

# Background Tasks
async def monitor_task_performance(task_id: str):
    """Monitor Task Performance im Hintergrund"""
    
    await asyncio.sleep(5)  # Kurze Verzögerung
    
    try:
        bridge = get_hybrid_bridge()
        # Hier könnte man zusätzliche Performance-Metriken sammeln
        logger.info(f"📊 Task {task_id} Performance Monitoring abgeschlossen")
    except Exception as e:
        logger.error(f"❌ Task Monitoring fehlgeschlagen: {e}")

# Error Handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"❌ Global Exception: {exc}")
    return {
        "error": "Internal Server Error",
        "detail": str(exc),
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "integration.hybrid_api:app",
        host="0.0.0.0",
        port=8002,  # Neuer Port für Hybrid API
        reload=True,
        log_level="info"
    )
