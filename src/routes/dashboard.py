import os
from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates

try:
    import psutil
except ImportError:
    psutil = None
BASE_DIR = Path(__file__).parent.parent
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))
router = APIRouter()
SAMPLE_GOALS = [
    {
        "id": "1",
        "title": "Increase User Engagement",
        "description": "Improve user engagement metrics by 20% through targeted campaigns and feature updates.",
        "status": "IN_PROGRESS",
        "progress": 0.65,
        "priority": "HIGH",
    },
    {
        "id": "2",
        "title": "Q3 Product Launch",
        "description": "Successfully launch the new product line by the end of Q3.",
        "status": "NOT_STARTED",
        "progress": 0.1,
        "priority": "CRITICAL",
    },
    {
        "id": "3",
        "title": "Team Training Program",
        "description": "Complete training program for all team members on new technologies.",
        "status": "IN_PROGRESS",
        "progress": 0.4,
        "priority": "MEDIUM",
    },
    {
        "id": "4",
        "title": "Customer Satisfaction Improvement",
        "description": "Achieve 95% customer satisfaction rating through improved support and features.",
        "status": "COMPLETED",
        "progress": 1.0,
        "priority": "HIGH",
    },
]


@router.get("/")
async def dashboard(request: Request):
    """Render the main dashboard."""
    system_stats = {"cpu_usage": 0, "memory_usage": 0, "status": "MONITORING_OFFLINE"}
    if psutil:
        system_stats["cpu_usage"] = psutil.cpu_percent(interval=None)
        system_stats["memory_usage"] = psutil.virtual_memory().percent
        system_stats["status"] = "ACTIVE"
    return templates.TemplateResponse(
        "dashboard_new.html",
        {
            "request": request,
            "goals": SAMPLE_GOALS,
            "page_title": "Dashboard Overview",
            "user": {"name": "Admin User", "role": "Administrator"},
            "system_stats": system_stats,
        },
    )


@router.get("/goals")
async def goals_list(request: Request):
    """List all goals."""
    return templates.TemplateResponse(
        "goals.html",
        {
            "request": request,
            "goals": SAMPLE_GOALS,
            "page_title": "Goals",
            "user": {"name": "Admin User", "role": "Administrator"},
        },
    )
