import asyncio
import json
import os
import sys
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel

project_root = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
)
if project_root not in sys.path:
    sys.path.append(project_root)
from src.ai.autonomous.processes.dashboard_improvement import (
    DashboardImprovementProcess,
)

router = APIRouter()
PROCESSES: Dict[str, Any] = {}
KNOWLEDGE_BASE = Path(".knowledge")


class ImprovementRequest(BaseModel):
    description: str
    priority: str = "medium"
    metadata: Dict[str, Any] = {}


@router.post("/improvements/initiate")
async def initiate_improvement(request: ImprovementRequest):
    process_id = str(uuid.uuid4())
    process = DashboardImprovementProcess(KNOWLEDGE_BASE)
    PROCESSES[process_id] = {
        "process": process,
        "status": "initiated",
        "start_time": datetime.utcnow(),
        "request": request.dict(),
    }
    asyncio.create_task(_run_process(process_id, process))
    return {
        "process_id": process_id,
        "status": "started",
        "details": f"Improvement process {process_id} has been initiated",
    }


async def _run_process(process_id: str, process: DashboardImprovementProcess):
    try:
        result = await process.run()
        PROCESSES[process_id].update(
            {"status": "completed", "end_time": datetime.utcnow(), "result": result}
        )
    except Exception as e:
        PROCESSES[process_id].update(
            {"status": "failed", "error": str(e), "end_time": datetime.utcnow()}
        )


@router.get("/improvements/status/{process_id}")
async def get_status(process_id: str):
    if process_id not in PROCESSES:
        raise HTTPException(status_code=404, detail="Process not found")
    process_info = PROCESSES[process_id]
    return {
        "process_id": process_id,
        "status": process_info["status"],
        "start_time": process_info["start_time"],
        "end_time": process_info.get("end_time"),
        "progress": _calculate_progress(process_info),
    }


def _calculate_progress(process_info: Dict) -> float:
    return 0.0
