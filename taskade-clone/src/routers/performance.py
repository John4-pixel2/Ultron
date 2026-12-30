"""
Performance monitoring router
"""

from fastapi import APIRouter

router = APIRouter()


@router.get("/stats")
async def get_performance_stats():
    """Get performance statistics"""
    # TODO: Implement with local monitoring
    return {
        "time_saved": 0,
        "money_saved": 0,
        "context_trimmed": 0,
        "command_traces": []
    }


@router.get("/dashboard")
async def get_dashboard_data():
    """Get dashboard data"""
    # TODO: Implement with local monitoring
    return {}
