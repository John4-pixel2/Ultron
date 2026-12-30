#!/usr/bin/env python3
"""
🍷 Master Sommelier API - Minimal Standalone Version
Quick start version without heavy dependencies
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Dict, Any, List
from datetime import datetime
import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="🍷 Master Sommelier API (Minimal)",
    description="Lightweight version for quick testing",
    version="2.0.0-minimal"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SwarmRequest(BaseModel):
    command: str
    priority: str = "medium"


class SimpleResponse(BaseModel):
    success: bool
    message: str
    data: Dict[str, Any] = {}


@app.get("/", response_class=HTMLResponse)
async def root():
    """Landing page"""
    return """
    <html>
        <head>
            <title>Master Sommelier API (Minimal)</title>
            <style>
                body {
                    font-family: system-ui, -apple-system, sans-serif;
                    max-width: 800px;
                    margin: 50px auto;
                    padding: 20px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                }
                h1 { font-size: 3em; }
                .card { background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; margin: 20px 0; }
                a { color: #ffd93d; text-decoration: none; font-weight: bold; }
                code { background: rgba(0,0,0,0.3); padding: 2px 8px; border-radius: 4px; }
            </style>
        </head>
        <body>
            <h1>🍷 Master Sommelier API</h1>
            <p>Minimal standalone version for quick testing</p>
            
            <div class="card">
                <h2>🚀 Quick Start</h2>
                <p>This is a lightweight version that runs without heavy dependencies.</p>
                <p>API Docs: <a href="/docs">/docs</a></p>
            </div>
            
            <div class="card">
                <h2>📋 Available Endpoints</h2>
                <ul>
                    <li>GET /health - Health check</li>
                    <li>POST /api/swarm/execute - Execute swarm command</li>
                    <li>GET /api/system/status - System status</li>
                </ul>
            </div>
            
            <div class="card">
                <h2>💡 Example Usage</h2>
                <pre><code>curl -X POST http://localhost:8000/api/swarm/execute \\
  -H "Content-Type: application/json" \\
  -d '{"command": "Create swarm for testing"}'</code></pre>
            </div>
            
            <div class="card">
                <h2>📦 Full Version</h2>
                <p>To install the full version with all features:</p>
                <pre><code>./quick_install.sh</code></pre>
            </div>
        </body>
    </html>
    """


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "2.0.0-minimal"
    }


@app.post("/api/swarm/execute")
async def execute_swarm(request: SwarmRequest) -> SimpleResponse:
    """
    Execute swarm command (minimal version)
    
    This is a mock implementation for testing.
    Install full version for real swarm orchestration.
    """
    
    logger.info(f"📝 Received swarm command: {request.command}")
    
    # Parse command
    command_lower = request.command.lower()
    
    if "create" in command_lower or "erstelle" in command_lower:
        action = "create"
    elif "status" in command_lower:
        action = "status"
    elif "stop" in command_lower:
        action = "stop"
    else:
        action = "unknown"
    
    # Simulate processing
    await asyncio.sleep(0.1)
    
    return SimpleResponse(
        success=True,
        message=f"Swarm command processed: {action}",
        data={
            "command": request.command,
            "action": action,
            "priority": request.priority,
            "timestamp": datetime.now().isoformat(),
            "note": "This is a minimal mock implementation. Install full version for real orchestration."
        }
    )


@app.get("/api/swarm/status")
async def swarm_status() -> SimpleResponse:
    """Get swarm status"""
    return SimpleResponse(
        success=True,
        message="Swarm status retrieved",
        data={
            "active_swarms": 0,
            "completed_tasks": 0,
            "note": "Install full version for real metrics"
        }
    )


@app.get("/api/system/status")
async def system_status():
    """System status"""
    return {
        "timestamp": datetime.now().isoformat(),
        "status": "healthy",
        "version": "2.0.0-minimal",
        "mode": "minimal",
        "note": "Run './quick_install.sh' for full features"
    }


if __name__ == "__main__":
    import uvicorn
    
    print("""
    🍷 Master Sommelier API (Minimal Version)
    =========================================
    
    🚀 Starting lightweight API server...
    
    📚 API Docs: http://localhost:8000/docs
    🏠 Home: http://localhost:8000
    
    ℹ️  This is a minimal version for quick testing.
    ℹ️  For full features, run: ./quick_install.sh
    
    Press Ctrl+C to stop
    """)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
