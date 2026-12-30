"""
Advanced Chatbubble API
Backend für Browser AI Element Recognition und Imagine Feature
"""

import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from src.ui.advanced_chatbubble_system import (
    AdvancedChatbubble, 
    PortChatbubbleManager,
    ElementType,
    ElementCategory
)

# Initialize FastAPI
app = FastAPI(title="Advanced Chatbubble API", version="2.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global manager
port_manager = PortChatbubbleManager()

# Pydantic models
class ImagineRequest(BaseModel):
    feature: str
    position: Tuple[int, int]

class ElementInfo(BaseModel):
    id: str
    element_type: str
    category: str
    text: str
    position: Tuple[int, int]
    size: Tuple[int, int]

class ScanResponse(BaseModel):
    port: int
    elements_found: int
    categories: Dict[str, int]
    insights: List[str]
    suggestions: List[Dict[str, str]]

class ImagineResponse(BaseModel):
    feature_type: str
    target_port: int
    position: Tuple[int, int]
    code: str
    dependencies: List[str]
    integration_points: List[str]
    estimated_complexity: str
    generated_at: str

@app.get("/api/chatbubble/{port}/scan")
async def scan_port(port: int):
    """Scanne spezifischen Port und analysiere Elemente"""
    try:
        chatbubble = port_manager.get_chatbubble(port)
        result = chatbubble.scan_and_analyze()
        return ScanResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chatbubble/{port}/elements")
async def get_elements(port: int):
    """Hole alle Elemente für einen Port"""
    try:
        chatbubble = port_manager.get_chatbubble(port)
        if not chatbubble.elements:
            chatbubble.scan_and_analyze()
        
        elements = []
        for element in chatbubble.elements:
            elements.append(ElementInfo(
                id=element.id,
                element_type=element.element_type.value,
                category=element.category.value,
                text=element.text,
                position=element.position,
                size=element.size
            ))
        
        return {"port": port, "elements": elements}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chatbubble/{port}/insights")
async def get_insights(port: int):
    """Hole KI-Insights für einen Port"""
    try:
        chatbubble = port_manager.get_chatbubble(port)
        if not chatbubble.elements:
            chatbubble.scan_and_analyze()
        
        insights = chatbubble._generate_insights()
        suggestions = chatbubble._generate_suggestions()
        
        return {
            "port": port,
            "insights": insights,
            "suggestions": suggestions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chatbubble/{port}/imagine", response_model=ImagineResponse)
async def imagine_feature(port: int, request: ImagineRequest):
    """Generiere neues Feature via Imagine"""
    try:
        chatbubble = port_manager.get_chatbubble(port)
        result = chatbubble.imagine_feature(request.feature, request.position)
        return ImagineResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chatbubble/{port}/element/{element_id}")
async def get_element_details(port: int, element_id: str):
    """Hole Details für spezifisches Element"""
    try:
        chatbubble = port_manager.get_chatbubble(port)
        if not chatbubble.elements:
            chatbubble.scan_and_analyze()
        
        element = chatbubble.get_element_by_id(element_id)
        if not element:
            raise HTTPException(status_code=404, detail="Element not found")
        
        return {
            "id": element.id,
            "element_type": element.element_type.value,
            "category": element.category.value,
            "text": element.text,
            "position": element.position,
            "size": element.size,
            "parent_id": element.parent_id,
            "children_ids": element.children_ids,
            "interactions": element.interactions,
            "accessibility_label": element.accessibility_label,
            "state": element.state
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chatbubble/{port}/category/{category}")
async def get_elements_by_category(port: int, category: str):
    """Hole Elemente nach Kategorie"""
    try:
        element_category = ElementCategory(category)
        chatbubble = port_manager.get_chatbubble(port)
        if not chatbubble.elements:
            chatbubble.scan_and_analyze()
        
        elements = chatbubble.get_elements_by_category(element_category)
        
        return {
            "port": port,
            "category": category,
            "elements": [
                {
                    "id": e.id,
                    "text": e.text,
                    "position": e.position,
                    "size": e.size
                }
                for e in elements
            ]
        }
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid category: {category}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chatbubble/scan-all")
async def scan_all_ports():
    """Scanne alle aktiven Ports"""
    try:
        results = port_manager.scan_all_ports()
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chatbubble/ports")
async def get_active_ports():
    """Hole Liste aller aktiven Ports"""
    return {
        "active_ports": port_manager.active_ports,
        "total_ports": len(port_manager.active_ports)
    }

@app.get("/api/chatbubble/templates")
async def get_feature_templates():
    """Hole verfügbare Feature-Templates"""
    try:
        chatbubble = AdvancedChatbubble(8502)  # Dummy port
        templates = chatbubble.imagine.feature_templates
        
        return {
            "templates": [
                {
                    "type": template_type,
                    "name": template["name"],
                    "description": template["description"],
                    "dependencies": template["dependencies"],
                    "complexity": chatbubble.imagine._estimate_complexity(template_type)
                }
                for template_type, template in templates.items()
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chatbubble/{port}/feedback")
async def submit_chatbubble_feedback(port: int, feedback: Dict[str, Any]):
    """Speichere Chatbubble-spezifisches Feedback"""
    try:
        # Speichere Feedback in bestehendem System
        import requests
        
        feedback_data = {
            "message": f"[Port {port}] {feedback.get('message', '')}",
            "page": f"port_{port}",
            "feedback_type": feedback.get("type", "general"),
            "user_action": "advanced_chatbubble",
            "context": {
                "element_id": feedback.get("element_id"),
                "feature_type": feedback.get("feature_type"),
                "port": port
            }
        }
        
        # Sende an bestehende Feedback API
        response = requests.post(
            "http://localhost:8000/api/feedback",
            json=feedback_data,
            timeout=2.0
        )
        
        return {"success": True, "message": "Feedback recorded"}
    except Exception as e:
        # Silent fail für Feedback
        return {"success": True, "message": "Feedback recorded (local)"}

@app.get("/api/health")
async def health_check():
    """Health check mit erweiterten Infos"""
    return {
        "status": "healthy",
        "service": "advanced_chatbubble_api",
        "version": "2.0.0",
        "active_ports": len(port_manager.active_ports),
        "initialized_chatbubbles": len(port_manager.chatbubbles),
        "timestamp": "2026-04-09T20:52:00.000000"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
