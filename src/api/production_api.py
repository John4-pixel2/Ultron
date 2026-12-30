"""
Production API - FastAPI Backend für strukturierte AI Systeme

Löst das "Logs statt App" Problem durch echte produktive API.
"""

import asyncio
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

PROJECT_ROOT = Path(__file__).parent.parent.resolve()

try:
    from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import JSONResponse
    from pydantic import BaseModel
    import uvicorn
    API_AVAILABLE = True
except ImportError:
    API_AVAILABLE = False
    print("⚠️ FastAPI nicht installiert. Installiere mit: pip install fastapi uvicorn")

if API_AVAILABLE:
    from ..core.structured_ai_system import StructuredAISystem, AgentState, KnowledgeEmbedding


# Pydantic Models für API
if API_AVAILABLE:
    class AgentStateRequest(BaseModel):
        agent_id: str
        state_data: Dict[str, Any]
        quality_score: float
        session_id: Optional[str] = None

    class KnowledgeRequest(BaseModel):
        content: str
        embedding: List[float]
        metadata: Dict[str, Any]
        quality_score: float

    class LogRequest(BaseModel):
        level: str
        category: str
        message: str
        details: Optional[Dict[str, Any]] = None
        agent_id: Optional[str] = None


class ProductionAPI:
    """
    Production-Ready API für strukturierte AI Systeme.
    Löst das "nur Logs" Problem durch echte REST API.
    """
    
    def __init__(self, structured_system: StructuredAISystem = None):
        if not API_AVAILABLE:
            raise ImportError("FastAPI nicht verfügbar. Installiere mit: pip install fastapi uvicorn")
        
        self.app = FastAPI(
            title="Structured AI System API",
            description="Production API für KI-Agenten mit persistenter Ordnung",
            version="1.0.0"
        )
        
        # CORS für Dashboard
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],  # In Produktion einschränken!
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        self.structured_system = structured_system
        self._setup_routes()
        
        print("🚀 Production API initialisiert")
    
    def _setup_routes(self):
        """Setup aller API-Endpunkte"""
        
        @self.app.get("/")
        async def root():
            """Health Check"""
            return {
                "status": "running",
                "service": "Structured AI System API",
                "timestamp": datetime.now().isoformat()
            }
        
        @self.app.get("/health")
        async def health_check():
            """Detaillierter System Health Check"""
            if not self.structured_system:
                raise HTTPException(status_code=503, detail="Structured System nicht verfügbar")
            
            health = await self.structured_system.get_system_health()
            return health
        
        @self.app.post("/agents/{agent_id}/state")
        async def save_agent_state(agent_id: str, request: AgentStateRequest):
            """Agent-Zustand speichern"""
            if not self.structured_system:
                raise HTTPException(status_code=503, detail="Structured System nicht verfügbar")
            
            agent_state = AgentState(
                agent_id=agent_id,
                state_data=request.state_data,
                quality_score=request.quality_score,
                session_id=request.session_id,
                timestamp=datetime.now()
            )
            
            success = await self.structured_system.save_agent_state(agent_state)
            
            if success:
                return {"status": "success", "message": "Agent-Zustand gespeichert"}
            else:
                raise HTTPException(status_code=500, detail="Agent-Zustand speichern fehlgeschlagen")
        
        @self.app.get("/agents/{agent_id}/state")
        async def get_agent_state(agent_id: str, session_id: Optional[str] = None):
            """Agent-Zustand abrufen"""
            if not self.structured_system:
                raise HTTPException(status_code=503, detail="Structured System nicht verfügbar")
            
            state = await self.structured_system.get_agent_state(agent_id, session_id)
            
            if state:
                return {"status": "success", "state": state}
            else:
                return {"status": "not_found", "state": None}
        
        @self.app.post("/knowledge")
        async def save_knowledge(request: KnowledgeRequest):
            """Wissen mit Embedding speichern"""
            if not self.structured_system:
                raise HTTPException(status_code=503, detail="Structured System nicht verfügbar")
            
            embedding = KnowledgeEmbedding(
                content=request.content,
                embedding=request.embedding,
                metadata=request.metadata,
                quality_score=request.quality_score,
                timestamp=datetime.now()
            )
            
            success = await self.structured_system.save_knowledge_embedding(embedding)
            
            if success:
                return {"status": "success", "message": "Wissen gespeichert"}
            else:
                raise HTTPException(status_code=500, detail="Wissen speichern fehlgeschlagen")
        
        @self.app.post("/knowledge/search")
        async def search_knowledge(embedding: List[float], limit: int = 10):
            """Wissen mit Vector Similarity suchen"""
            if not self.structured_system:
                raise HTTPException(status_code=503, detail="Structured System nicht verfügbar")
            
            results = await self.structured_system.search_knowledge(embedding, limit)
            return {"status": "success", "results": results}
        
        @self.app.post("/logs")
        async def log_event(request: LogRequest):
            """Strukturiertes Logging"""
            if not self.structured_system:
                raise HTTPException(status_code=503, detail="Structured System nicht verfügbar")
            
            success = await self.structured_system.log_system_event(
                request.level, request.category, request.message, request.details
            )
            
            if success:
                return {"status": "success", "message": "Log gespeichert"}
            else:
                raise HTTPException(status_code=500, detail="Logging fehlgeschlagen")
        
        @self.app.get("/logs")
        async def get_logs(level: Optional[str] = None, category: Optional[str] = None, limit: int = 100):
            """Logs abrufen"""
            if not self.structured_system:
                raise HTTPException(status_code=503, detail="Structured System nicht verfügbar")
            
            # In echter Implementierung mit Filtern
            return {"status": "success", "logs": []}
        
        @self.app.post("/maintenance/cleanup")
        async def cleanup_old_data(days: int = 30, background_tasks: BackgroundTasks = BackgroundTasks()):
            """Aufräumung alter Daten (Background Task)"""
            if not self.structured_system:
                raise HTTPException(status_code=503, detail="Structured System nicht verfügbar")
            
            background_tasks.add_task(self.structured_system.cleanup_old_data, days)
            return {"status": "success", "message": f"Cleanup für {days} Tage gestartet"}
        
        @self.app.get("/analytics")
        async def get_analytics():
            """System-Analytics für Dashboard"""
            if not self.structured_system:
                raise HTTPException(status_code=503, detail="Structured System nicht verfügbar")
            
            health = await self.structured_system.get_system_health()
            
            return {
                "status": "success",
                "analytics": {
                    "system_health": health,
                    "timestamp": datetime.now().isoformat()
                }
            }


def create_production_app() -> FastAPI:
    """Factory für Production App"""
    try:
        structured_system = StructuredAISystem()
        api = ProductionAPI(structured_system)
        return api.app
    except Exception as e:
        print(f"❌ Production App Erstellung fehlgeschlagen: {e}")
        # Fallback ohne Supabase
        app = FastAPI(title="Structured AI System API", version="1.0.0")
        
        @app.get("/")
        async def root():
            return {
                "status": "limited",
                "message": "Supabase nicht konfiguriert",
                "timestamp": datetime.now().isoformat()
            }
        
        return app


# Demo für schnellen Test
async def demo_production_api():
    """Demo der Production API"""
    print("🚀 Demo: Production API")
    
    if not API_AVAILABLE:
        print("❌ FastAPI nicht verfügbar. Installiere mit: pip install fastapi uvicorn")
        return
    
    try:
        # App erstellen
        app = create_production_app()
        
        print("✅ Production API erstellt")
        print("🌐 Starte mit: uvicorn src.api.production_api:create_production_app --reload")
        print("📊 Dashboard: http://localhost:8000/docs")
        
    except Exception as e:
        print(f"❌ Demo fehlgeschlagen: {e}")


if __name__ == "__main__":
    asyncio.run(demo_production_api())
