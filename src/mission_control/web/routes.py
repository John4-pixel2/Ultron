"""
Web routes for Mission Control Dashboard.
"""

from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from ...mission_control import get_mission_control

router = APIRouter()
BASE_DIR = Path(__file__).parent.parent.parent.parent
TEMPLATES_DIR = BASE_DIR / "templates"
templates = Jinja2Templates(directory=TEMPLATES_DIR)


@router.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Render the main dashboard."""
    mc = get_mission_control()
    goals = []
    for goal_id, goal in mc.goals.items():
        status = mc.get_goal_status(goal_id)
        goals.append(
            {
                "id": goal_id,
                "title": goal.title,
                "description": goal.description,
                "status": goal.status.value,
                "progress": goal.progress * 100,
                "priority": goal.priority.name,
                "is_blocked": status["is_blocked"],
                "blocked_by": status.get("blocked_by", []),
                "last_updated": goal.updated_at.isoformat(),
            }
        )
    goals.sort(key=lambda x: (x["priority"], -x["progress"]))
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "goals": goals,
            "total_goals": len(goals),
            "completed_goals": sum((1 for g in goals if g["status"] == "completed")),
            "in_progress_goals": sum(
                (1 for g in goals if g["status"] == "in_progress")
            ),
            "blocked_goals": sum((1 for g in goals if g["is_blocked"])),
        },
    )


@router.get("/api/goals")
async def get_goals():
    """API endpoint to get all goals with essential information."""
    mc = get_mission_control()
    goals = []
    for goal_id, goal in mc.goals.items():
        status = mc.get_goal_status(goal_id)
        goals.append(
            {
                "id": goal_id,
                "title": goal.title,
                "description": getattr(goal, "description", ""),
                "status": goal.status.value,
                "progress": goal.progress,
                "priority": goal.priority.name,
                "is_blocked": status["is_blocked"],
                "blocked_by": status.get("blocked_by", []),
                "last_updated": goal.updated_at.isoformat(),
                "start_date": getattr(goal, "start_date", None),
                "target_date": getattr(goal, "target_date", None),
            }
        )
    return {"goals": goals}


@router.get("/api/goals/{goal_id}")
async def get_goal(goal_id: str):
    """API endpoint to get a specific goal."""
    mc = get_mission_control()
    if goal_id not in mc.goals:
        raise HTTPException(status_code=404, detail="Goal not found")
    goal = mc.goals[goal_id]
    status = mc.get_goal_status(goal_id)
    return {
        "id": goal_id,
        "title": goal.title,
        "description": goal.description,
        "status": goal.status.value,
        "progress": goal.progress,
        "priority": goal.priority.name,
        "created_at": goal.created_at.isoformat(),
        "updated_at": goal.updated_at.isoformat(),
        "metrics": goal.metrics,
        "is_blocked": status["is_blocked"],
        "blocked_by": status.get("blocked_by", []),
    }


@router.get("/api/goals/{goal_id}/details")
async def get_goal_details(goal_id: str):
    """API endpoint to get detailed information about a specific goal."""
    mc = get_mission_control()
    if goal_id not in mc.goals:
        raise HTTPException(status_code=404, detail="Goal not found")
    goal = mc.goals[goal_id]
    status = mc.get_goal_status(goal_id)
    try:
        tasks = mc.get_goal_tasks(goal_id) if hasattr(mc, "get_goal_tasks") else []
    except Exception as e:
        tasks = []
        print(f"Error getting tasks: {e}")
    try:
        recent_activity = (
            mc.get_goal_activity(goal_id) if hasattr(mc, "get_goal_activity") else []
        )
    except Exception as e:
        recent_activity = []
        print(f"Error getting activity: {e}")
    return {
        "id": goal_id,
        "title": goal.title,
        "description": getattr(goal, "description", ""),
        "details": getattr(goal, "details", ""),
        "status": goal.status.value,
        "progress": goal.progress,
        "priority": goal.priority.name,
        "is_blocked": status["is_blocked"],
        "blocked_by": status.get("blocked_by", []),
        "start_date": getattr(goal, "start_date", None),
        "target_date": getattr(goal, "target_date", None),
        "dependencies": getattr(goal, "dependencies", []),
        "tasks": tasks,
        "recent_activity": recent_activity,
        "last_updated": goal.updated_at.isoformat(),
        "created_at": (
            goal.created_at.isoformat() if hasattr(goal, "created_at") else None
        ),
    }


@router.post("/api/goals/{goal_id}/progress")
async def update_goal_progress(goal_id: str, progress: float):
    """API endpoint to update goal progress."""
    mc = get_mission_control()
    if goal_id not in mc.goals:
        raise HTTPException(status_code=404, detail="Goal not found")
    mc.update_goal_progress(goal_id, progress)
    return {"status": "success", "progress": progress}
