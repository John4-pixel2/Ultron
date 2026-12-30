"""
🚀 FastAPI Integration - Complete REST API for Master Sommelier
All features: /swarm, QnA, Metrics, Security
"""

from fastapi import FastAPI, HTTPException, Depends, Security, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
import os
import secrets
import sys
import time
import asyncio
import logging

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

from src.ai.commands.enhanced_swarm_command import execute_swarm_command
from src.ai.agents.qna_simulator import (
    qna_simulator, 
    DifficultyLevel, 
    QuestionCategory
)
from src.dashboard.dynamic_metrics_dashboard import dashboard, MetricType
from src.core.security_enhancement import security_system, Role, Permission

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="🍷 Master Sommelier API",
    description="Production-ready API for AI orchestration, QnA validation, real-time metrics, and security",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()] or [
    "http://127.0.0.1:8010", "http://localhost:8010",
    "http://127.0.0.1:8501", "http://localhost:8501",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Per-IP rate limit (fixed window, requests per minute). Protects the shared
# LLM-free stack from runaway callers / loops. SOMMELIER_RATE_LIMIT_RPM=0 disables.
RATE_LIMIT_RPM = int(os.getenv("SOMMELIER_RATE_LIMIT_RPM", "120") or "120")
_rate_windows: Dict[str, List[float]] = {}


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    if RATE_LIMIT_RPM <= 0 or request.url.path == "/health":
        return await call_next(request)
    ip = request.client.host if request.client else "unknown"
    now = time.time()
    state = _rate_windows.get(ip)
    if state is None or now >= state[0] + 60.0:
        state = [now, 0.0]
        _rate_windows[ip] = state
        if len(_rate_windows) > 10_000:
            for key in [k for k, v in _rate_windows.items() if now >= v[0] + 60.0]:
                _rate_windows.pop(key, None)
    state[1] += 1
    reset = int(state[0] + 60.0)
    if state[1] > RATE_LIMIT_RPM:
        retry_after = max(1, int(state[0] + 60.0 - now) + 1)
        return JSONResponse(
            status_code=429,
            content={"detail": f"Rate limit exceeded: more than {RATE_LIMIT_RPM} requests per minute. Retry in {retry_after}s."},
            headers={
                "Retry-After": str(retry_after),
                "X-RateLimit-Limit": str(RATE_LIMIT_RPM),
                "X-RateLimit-Remaining": "0",
                "X-RateLimit-Reset": str(reset),
            },
        )
    response = await call_next(request)
    response.headers["X-RateLimit-Limit"] = str(RATE_LIMIT_RPM)
    response.headers["X-RateLimit-Remaining"] = str(max(0, RATE_LIMIT_RPM - int(state[1])))
    response.headers["X-RateLimit-Reset"] = str(reset)
    return response

security_bearer = HTTPBearer()


class SwarmRequest(BaseModel):
    command: str = Field(..., description="Natural language swarm command")
    priority: Optional[str] = Field("medium", description="Priority: low, medium, high")


class QnASessionRequest(BaseModel):
    num_questions: int = Field(5, ge=1, le=20)
    difficulty: Optional[str] = Field(None, description="basic, intermediate, advanced, expert")
    category: Optional[str] = Field(None, description="technical, security, architecture, best_practices, troubleshooting")


class AnswerSubmission(BaseModel):
    session_id: str
    question_id: str
    answer_text: str
    language: str = Field("en", description="en or de")


class LoginRequest(BaseModel):
    username: str
    password: str


class UserCreateRequest(BaseModel):
    username: str
    email: str
    role: str = Field(..., description="admin, developer, analyst, viewer, guest")


async def get_current_user(credentials: HTTPAuthorizationCredentials = Security(security_bearer)):
    """Verify JWT token and extract user"""
    
    token = credentials.credentials
    result = security_system.jwt_manager.verify_token(token)
    
    if not result["valid"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    payload = result["payload"]
    user_id = payload.get("sub")
    
    user = security_system.users.get(user_id)
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    return user


@app.on_event("startup")
async def startup_event():
    """Initialize system on startup"""
    logger.info("🚀 Master Sommelier API starting...")
    
    await dashboard.start_live_monitoring()
    
    if not security_system.users:
        admin_password = os.getenv("SOMMELIER_ADMIN_PASSWORD", "").strip()
        if not admin_password:
            admin_password = secrets.token_urlsafe(24)
            logger.warning("⚠️ SOMMELIER_ADMIN_PASSWORD nicht gesetzt — Admin-Login mit Zufallspasswort deaktiviert")
        admin = await security_system.create_user(
            "admin", "admin@mastersommelier.ai", Role.ADMIN, password=admin_password
        )
        logger.info(f"✅ Default admin user created: {admin.username}")
    
    logger.info("✅ Master Sommelier API ready!")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("🛑 Master Sommelier API shutting down...")
    await dashboard.stop_live_monitoring()


@app.get("/", response_class=HTMLResponse)
async def root():
    """API landing page"""
    return """
    <html>
        <head>
            <title>Master Sommelier API</title>
            <style>
                body {
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                    max-width: 800px;
                    margin: 50px auto;
                    padding: 20px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                }
                h1 { font-size: 3em; margin-bottom: 10px; }
                a { color: #ffd93d; text-decoration: none; font-weight: bold; }
                .section { background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; margin: 20px 0; }
            </style>
        </head>
        <body>
            <h1>🍷 Master Sommelier API</h1>
            <p>Production-ready AI orchestration platform</p>
            
            <div class="section">
                <h2>📚 Documentation</h2>
                <p><a href="/api/docs">Interactive API Docs (Swagger)</a></p>
                <p><a href="/api/redoc">Alternative Docs (ReDoc)</a></p>
            </div>
            
            <div class="section">
                <h2>🔧 Features</h2>
                <ul>
                    <li>🐝 Swarm Orchestration with NLP</li>
                    <li>❓ QnA Simulator with Trust Scoring</li>
                    <li>📊 Live Metrics Dashboard</li>
                    <li>🔒 JWT Authentication & RLS</li>
                </ul>
            </div>
            
            <div class="section">
                <h2>🚀 Quick Start</h2>
                <p>1. Login: POST /api/auth/login</p>
                <p>2. Create Swarm: POST /api/swarm/execute</p>
                <p>3. View Metrics: GET /api/metrics/dashboard</p>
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
        "version": "2.0.0"
    }


@app.post("/api/auth/login")
async def login(request: LoginRequest):
    """
    Authenticate user and receive JWT tokens

    Default user: admin — password comes from env SOMMELIER_ADMIN_PASSWORD.
    """
    
    result = await security_system.authenticate_user(request.username, request.password)
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    return result


@app.post("/api/auth/users", dependencies=[Depends(get_current_user)])
async def create_user(
    request: UserCreateRequest,
    current_user = Depends(get_current_user)
):
    """Create new user (admin only)"""
    
    if current_user.role != Role.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    try:
        role = Role(request.role)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid role. Must be one of: {[r.value for r in Role]}"
        )
    
    user = await security_system.create_user(
        request.username,
        request.email,
        role
    )
    
    return {"success": True, "user": user}


@app.post("/api/swarm/execute", dependencies=[Depends(get_current_user)])
async def execute_swarm(
    request: SwarmRequest,
    current_user = Depends(get_current_user)
):
    """
    Execute swarm command with natural language processing
    
    Examples:
    - "Erstelle einen Swarm für Banking App Security"
    - "Create swarm to analyze payment vulnerabilities"
    - "/ask Sommelier How can I optimize this?"
    """
    
    if Permission.EXECUTE not in current_user.permissions:
        await security_system.audit_logger.log_action(
            user_id=current_user.id,
            action="execute_swarm",
            resource="swarm",
            details={"command": request.command, "role": current_user.role.value},
            success=False
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission 'execute' required to run swarm commands"
        )

    await security_system.audit_logger.log_action(
        user_id=current_user.id,
        action="execute_swarm",
        resource="swarm",
        details={"command": request.command},
        success=True
    )
    
    result = await execute_swarm_command(request.command)
    
    await dashboard.collector.record_metric(
        MetricType.SUCCESS_RATE,
        100.0 if result.get("success") else 0.0,
        {"swarm_command": True}
    )
    
    return result


@app.get("/api/swarm/status", dependencies=[Depends(get_current_user)])
async def get_swarm_status(current_user = Depends(get_current_user)):
    """Get status of all active swarms"""
    
    result = await execute_swarm_command("show swarm status")
    return result


@app.post("/api/qna/session/start", dependencies=[Depends(get_current_user)])
async def start_qna_session(
    request: QnASessionRequest,
    current_user = Depends(get_current_user)
):
    """
    Start new QnA validation session
    
    Returns list of questions to answer
    """
    
    session_id = f"session_{current_user.id}_{datetime.now().timestamp()}"
    
    difficulty = None
    if request.difficulty:
        try:
            difficulty = DifficultyLevel(request.difficulty)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid difficulty. Must be one of: {[d.value for d in DifficultyLevel]}"
            )
    
    category = None
    if request.category:
        try:
            category = QuestionCategory(request.category)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid category. Must be one of: {[c.value for c in QuestionCategory]}"
            )
    
    result = await qna_simulator.start_session(
        session_id,
        num_questions=request.num_questions,
        difficulty=difficulty,
        category=category
    )
    
    await security_system.audit_logger.log_action(
        user_id=current_user.id,
        action="start_qna_session",
        resource="qna",
        details={"session_id": session_id, "num_questions": request.num_questions},
        success=True
    )
    
    return result


@app.post("/api/qna/session/answer", dependencies=[Depends(get_current_user)])
async def submit_answer(
    request: AnswerSubmission,
    current_user = Depends(get_current_user)
):
    """
    Submit answer for validation
    
    Returns real-time validation with trust score, accuracy, and feedback
    """
    
    try:
        result = await qna_simulator.submit_answer(
            request.session_id,
            request.question_id,
            request.answer_text,
            request.language
        )
        
        await dashboard.collector.record_metric(
            MetricType.TRUST_SCORE,
            result.trust_score,
            {"qna_validation": True}
        )
        
        await dashboard.collector.record_metric(
            MetricType.ACCURACY,
            result.accuracy_score,
            {"qna_validation": True}
        )
        
        return {
            "validation_score": result.validation_score,
            "trust_score": result.trust_score,
            "accuracy_score": result.accuracy_score,
            "feedback_en": result.feedback_en,
            "feedback_de": result.feedback_de,
            "matched_keywords": result.matched_keywords,
            "missing_keywords": result.missing_keywords,
            "red_flags": result.red_flags,
            "confidence": result.confidence,
            "details": result.details
        }
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@app.get("/api/qna/session/{session_id}/end", dependencies=[Depends(get_current_user)])
async def end_qna_session(
    session_id: str,
    current_user = Depends(get_current_user)
):
    """
    End QnA session and get summary
    
    Returns performance summary with scores and breakdown
    """
    
    try:
        result = await qna_simulator.end_session(session_id)
        
        await security_system.audit_logger.log_action(
            user_id=current_user.id,
            action="end_qna_session",
            resource="qna",
            details={"session_id": session_id, "score": result.get("average_score")},
            success=True
        )
        
        return result
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@app.get("/api/metrics/dashboard", dependencies=[Depends(get_current_user)])
async def get_metrics_dashboard(current_user = Depends(get_current_user)):
    """
    Get complete dashboard data
    
    Includes:
    - Live metrics (trust score, accuracy, response time, etc.)
    - Predictive analytics with trend forecasting
    - Active alerts
    - System health status
    """
    
    data = await dashboard.get_dashboard_data()
    
    return data


@app.get("/api/metrics/dashboard/html", response_class=HTMLResponse)
async def get_metrics_dashboard_html():
    """
    Get futuristic HTML dashboard
    
    Dark mode, real-time updates, predictive trends
    """
    
    html = await dashboard.generate_html_dashboard()
    
    return html


@app.get("/api/metrics/live", dependencies=[Depends(get_current_user)])
async def get_live_metrics(current_user = Depends(get_current_user)):
    """Get current live metrics"""
    
    return {
        "timestamp": datetime.now().isoformat(),
        "metrics": {
            metric_type.value: dashboard.collector.current_metrics[metric_type]
            for metric_type in MetricType
        }
    }


@app.get("/api/metrics/alerts", dependencies=[Depends(get_current_user)])
async def get_alerts(current_user = Depends(get_current_user)):
    """Get active alerts"""
    
    alerts = dashboard.collector.get_active_alerts()
    
    return {
        "total_alerts": len(alerts),
        "alerts": [
            {
                "id": alert.id,
                "level": alert.level.value,
                "title": alert.title,
                "message": alert.message,
                "timestamp": alert.timestamp,
                "metric_type": alert.metric_type.value if alert.metric_type else None
            }
            for alert in alerts
        ]
    }


@app.post("/api/metrics/alerts/{alert_id}/resolve", dependencies=[Depends(get_current_user)])
async def resolve_alert(
    alert_id: str,
    current_user = Depends(get_current_user)
):
    """Resolve an alert"""
    
    success = dashboard.collector.resolve_alert(alert_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    await security_system.audit_logger.log_action(
        user_id=current_user.id,
        action="resolve_alert",
        resource="alerts",
        details={"alert_id": alert_id},
        success=True
    )
    
    return {"success": True, "alert_id": alert_id}


@app.get("/api/security/scan", dependencies=[Depends(get_current_user)])
async def run_security_scan(current_user = Depends(get_current_user)):
    """
    Run comprehensive security scan
    
    Scans:
    - File permissions
    - Dependencies
    - Sensitive data exposure
    """
    
    if current_user.role not in [Role.ADMIN, Role.DEVELOPER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin or Developer access required"
        )
    
    result = await security_system.run_security_scan()
    
    await security_system.audit_logger.log_action(
        user_id=current_user.id,
        action="security_scan",
        resource="security",
        details={"findings": result.get("total_findings")},
        success=True
    )
    
    return result


@app.get("/api/security/audit-log", dependencies=[Depends(get_current_user)])
async def get_audit_log(
    limit: int = 100,
    current_user = Depends(get_current_user)
):
    """Get audit log (admin only)"""
    
    if current_user.role != Role.ADMIN:
        user_logs = await security_system.audit_logger.get_user_activity(
            current_user.id, limit
        )
        return {
            "logs": [
                {
                    "timestamp": log.timestamp,
                    "action": log.action,
                    "resource": log.resource,
                    "success": log.success
                }
                for log in user_logs
            ]
        }
    
    all_logs = security_system.audit_logger.logs[-limit:]
    
    return {
        "logs": [
            {
                "id": log.id,
                "timestamp": log.timestamp,
                "user_id": log.user_id,
                "action": log.action,
                "resource": log.resource,
                "details": log.details,
                "success": log.success
            }
            for log in all_logs
        ]
    }


@app.get("/api/security/rls-sql", dependencies=[Depends(get_current_user)])
async def get_rls_sql(current_user = Depends(get_current_user)):
    """
    Get Row Level Security SQL policies
    
    Generate PostgreSQL/Supabase RLS policies
    """
    
    if current_user.role != Role.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    sql = security_system.generate_rls_sql()
    
    return {
        "sql": sql,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/system/status")
async def get_system_status():
    """Get overall system status (no auth required for monitoring)"""
    
    dashboard_data = await dashboard.get_dashboard_data()
    
    return {
        "timestamp": datetime.now().isoformat(),
        "status": dashboard_data["system_status"]["status"],
        "health": dashboard_data["system_status"]["average_health"],
        "active_users": len(security_system.users),
        "active_alerts": len(dashboard.collector.get_active_alerts()),
        "version": "2.0.0"
    }


if __name__ == "__main__":
    import uvicorn
    import os
    
    port = int(os.getenv("PORT", 8000))
    
    print(f"""
    🍷 Master Sommelier API
    ========================
    
    🚀 Starting server...
    
    📚 API Docs: http://localhost:{port}/api/docs
    📊 Dashboard: http://localhost:{port}/api/metrics/dashboard/html
    
    Default Login:
    - Username: admin
    - Password: (any - demo mode)
    """)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info"
    )
