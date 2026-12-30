import asyncio
import logging
import os
import signal
import sys
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from ai.agents.learning_agent import LearningAgent
from ai.agents.self_healing_agent import SelfHealingAgent
from ai.evolution_monitor import EvolutionMonitor

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("app.log")],
)
logger = logging.getLogger(__name__)
app = FastAPI(title="AI Swarm Platform")
learning_agent = LearningAgent()
self_healing_agent = SelfHealingAgent()
evolution_monitor = EvolutionMonitor(learning_agent)
monitoring_task = None
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
os.makedirs("src/static", exist_ok=True)
app.mount("/static", StaticFiles(directory="src/static"), name="static")


def handle_shutdown(signum, frame):
    logger.info("Shutting down...")
    if monitoring_task:
        monitoring_task.cancel()
    sys.exit(0)


signal.signal(signal.SIGINT, handle_shutdown)
signal.signal(signal.SIGTERM, handle_shutdown)


@app.post("/api/learn")
async def learn(pattern: dict, solution: dict):
    try:
        logger.info(f"Learning new pattern: {pattern}")
        pattern_id = await learning_agent.learn(pattern, solution)
        evolution_monitor.metrics["patterns_learned"] += 1
        return {"status": "success", "pattern_id": pattern_id}
    except Exception as e:
        logger.error(f"Error in learn endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/suggest")
async def suggest_solution(error_type: str, endpoint: str, method: str):
    try:
        logger.info(f"Getting suggestion for: {error_type} at {endpoint} ({method})")
        pattern = {"error_type": error_type, "endpoint": endpoint, "method": method}
        solution = await learning_agent.find_solution(pattern)
        if solution:
            return {"status": "success", "solution": solution}
        return {"status": "no_solution_found"}
    except Exception as e:
        logger.error(f"Error in suggest endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/evolution/metrics")
async def get_evolution_metrics():
    try:
        logger.info("Fetching evolution metrics")
        metrics = evolution_monitor.get_metrics()
        logger.debug(f"Returning metrics: {metrics}")
        return metrics
    except Exception as e:
        logger.error(f"Error getting evolution metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting metrics: {str(e)}")


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
    }


@app.get("/metrics")
async def metrics():
    return {"metrics": evolution_monitor.get_metrics()}


@app.get("/", response_class=HTMLResponse)
async def home():
    return """<!DOCTYPE html>
<html><head><title>AI Swarm Platform</title></head>
<body><h1>Dashboard</h1><p>AI Swarm Platform is running.</p>
<nav><a href="/goals">Goals</a> | <a href="/roadmap">Roadmap</a> | <a href="/health">Health</a></nav>
</body></html>"""


@app.get("/goals", response_class=HTMLResponse)
async def goals_page():
    return """<!DOCTYPE html>
<html><head><title>Goals</title></head>
<body><h1>Goals</h1><p>Project goals and milestones.</p>
<nav><a href="/">Dashboard</a> | <a href="/roadmap">Roadmap</a></nav>
</body></html>"""


@app.get("/roadmap", response_class=HTMLResponse)
async def roadmap_page():
    return """<!DOCTYPE html>
<html><head><title>Roadmap</title></head>
<body><h1>Roadmap</h1><p>Project roadmap and planning.</p>
<nav><a href="/">Dashboard</a> | <a href="/goals">Goals</a></nav>
</body></html>"""


@app.middleware("http")
async def error_handling_middleware(request: Request, call_next):
    try:
        response = await call_next(request)
        return response
    except Exception as e:
        error_info = {
            "url": str(request.url),
            "method": request.method,
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat(),
        }
        logger.error(f"Error processing request: {error_info}")
        evolution_monitor.record_outcome(False)
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": "An error occurred",
                "error": str(e),
            },
        )


@app.on_event("startup")
async def startup_event():
    global monitoring_task
    try:
        monitoring_task = asyncio.create_task(evolution_monitor.start_monitoring())
        logger.info("AI Swarm Platform started successfully")
    except Exception as e:
        logger.error(f"Error during startup: {str(e)}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    if monitoring_task:
        monitoring_task.cancel()
        try:
            await monitoring_task
        except asyncio.CancelledError:
            pass
    logger.info("AI Swarm Platform shutdown complete")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8002, reload=True, log_level="info")
