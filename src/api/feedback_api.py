"""
Feedback API - Backend for Developer Chatbubble
Handles feedback collection, analysis, and process improvement
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import asdict

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))

from src.ui.developer_chatbubble import DeveloperChatbubble, FeedbackType, FeedbackPriority

# Initialize FastAPI
app = FastAPI(title="Developer Feedback API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global chatbubble instance
chatbubble = DeveloperChatbubble()

# Pydantic models
class FeedbackRequest(BaseModel):
    message: str
    page: str
    user_action: Optional[str] = None
    feedback_type: Optional[str] = "general"
    context: Optional[Dict[str, Any]] = None

class FeedbackResponse(BaseModel):
    success: bool
    feedback_id: str
    message: str
    suggested_actions: Optional[List[str]] = None

class ProcessImprovement(BaseModel):
    type: str
    issue: str
    suggestion: str
    priority: str
    frequency: Optional[int] = None

class ProcessImprovementsResponse(BaseModel):
    improvements: List[ProcessImprovement]
    total_feedback: int
    critical_issues: int

# Feedback storage
FEEDBACK_FILE = Path("data/feedback.json")

def load_feedback_history() -> List[Dict]:
    """Load feedback history from file"""
    if FEEDBACK_FILE.exists():
        with open(FEEDBACK_FILE, 'r') as f:
            return json.load(f)
    return []

def save_feedback_history(feedback_data: List[Dict]):
    """Save feedback history to file"""
    FEEDBACK_FILE.parent.mkdir(exist_ok=True)
    with open(FEEDBACK_FILE, 'w') as f:
        json.dump(feedback_data, f, indent=2, default=str)

@app.post("/api/feedback", response_model=FeedbackResponse)
async def submit_feedback(request: FeedbackRequest):
    """Submit new feedback"""
    try:
        # Determine feedback type
        feedback_type = FeedbackType.QUESTION
        if request.feedback_type:
            try:
                feedback_type = FeedbackType(request.feedback_type.lower())
            except ValueError:
                feedback_type = FeedbackType.QUESTION
        
        # Capture feedback
        feedback = chatbubble.capture_feedback(
            feedback_type=feedback_type,
            message=request.message,
            page=request.page,
            user_action=request.user_action or "manual_submission",
            context=request.context or {}
        )
        
        # Save to history
        history = load_feedback_history()
        history.append(asdict(feedback))
        save_feedback_history(history)
        
        # Generate response
        suggested_actions = []
        if feedback.context.get("suggested_fixes"):
            suggested_actions = feedback.context["suggested_fixes"]
        
        return FeedbackResponse(
            success=True,
            feedback_id=f"fb_{int(feedback.timestamp.timestamp())}",
            message="Feedback received! Thank you for helping us improve.",
            suggested_actions=suggested_actions
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/feedback/summary")
async def get_feedback_summary():
    """Get feedback summary and statistics"""
    try:
        summary = chatbubble.get_feedback_summary()
        return {
            "success": True,
            "summary": summary
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/feedback/improvements", response_model=ProcessImprovementsResponse)
async def get_process_improvements():
    """Get process improvement suggestions"""
    try:
        improvements = chatbubble.generate_process_improvements()
        summary = chatbubble.get_feedback_summary()
        
        improvement_models = []
        for imp in improvements:
            improvement_models.append(ProcessImprovement(**imp))
        
        return ProcessImprovementsResponse(
            improvements=improvement_models,
            total_feedback=summary["total_feedback"],
            critical_issues=len(summary["recent_critical"])
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/feedback/history")
async def get_feedback_history(limit: int = 50):
    """Get recent feedback history"""
    try:
        history = load_feedback_history()
        # Return most recent feedback
        recent = sorted(history, key=lambda x: x.get('timestamp', ''), reverse=True)[:limit]
        return {
            "success": True,
            "feedback": recent,
            "total": len(history)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/feedback/{feedback_id}")
async def resolve_feedback(feedback_id: str):
    """Mark feedback as resolved"""
    try:
        history = load_feedback_history()
        
        # Find and update feedback
        for item in history:
            if item.get('feedback_id') == feedback_id:
                item['resolved'] = True
                item['resolved_at'] = datetime.now().isoformat()
                save_feedback_history(history)
                return {"success": True, "message": "Feedback marked as resolved"}
        
        raise HTTPException(status_code=404, detail="Feedback not found")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "feedback_count": len(chatbubble.feedback_queue)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
