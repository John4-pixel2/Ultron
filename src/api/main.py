"""
Main API Server - FastAPI Backend for Dashboard
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.routes.dashboard import router as dashboard_router

# Create FastAPI app
app = FastAPI(
    title="AI Command Center API",
    description="Backend API for unified AI dashboard",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:3000",
    ],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(dashboard_router, prefix="/api/dashboard", tags=["dashboard"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "AI Command Center API is running"}


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": "2026-03-14T14:30:00Z"}


if __name__ == "__main__":
    uvicorn.run(
        "src.api.main:app", host="0.0.0.0", port=8000, reload=True, log_level="info"
    )
