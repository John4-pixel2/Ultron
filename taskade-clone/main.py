#!/usr/bin/env python3
"""
Taskade Clone - Main FastAPI Application
Based on TASKADE_CLONE_SPEC.md
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from src.routers import teams, projects, tasks, ai, performance, mcp
from src.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    # Startup
    print("🚀 Taskade Clone starting up...")
    print(f"📊 Supabase URL: {settings.supabase_url}")
    print(f"🤖 FreeLLM URL: {settings.freellm_url}")
    yield
    # Shutdown
    print("🛑 Taskade Clone shutting down...")


# Create FastAPI app
app = FastAPI(
    title="Taskade Clone",
    description="AI-powered project management tool",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(teams.router, prefix="/api/teams", tags=["teams"])
app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
app.include_router(tasks.router, prefix="/api/tasks", tags=["tasks"])
app.include_router(ai.router, prefix="/api/ai", tags=["ai"])
app.include_router(performance.router, prefix="/api/performance", tags=["performance"])
app.include_router(mcp.router, prefix="/mcp", tags=["mcp"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Taskade Clone API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
