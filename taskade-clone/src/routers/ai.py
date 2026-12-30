"""
AI router - unified multi-provider LLM features (reuses UnifiedLLMClient).
"""
import logging
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

from src.services.llm_gateway import chat_completion
from src.services.taskade_db import insert_row, select_one

logger = logging.getLogger(__name__)
router = APIRouter()


class ChatRequest(BaseModel):
    prompt: str
    task_id: Optional[str] = None
    project_id: Optional[str] = None


class SuggestRequest(BaseModel):
    project_id: Optional[str] = None


class SummarizeRequest(BaseModel):
    project_id: Optional[str] = None


def _context_for(task_id: Optional[str], project_id: Optional[str]) -> str:
    parts = []
    for kind, ident in (("Task", task_id), ("Project", project_id)):
        if not ident:
            continue
        try:
            table = "tasks" if kind == "Task" else "projects"
            row = select_one(table, ident)
            title = row.get("title") or row.get("name") or ""
            parts.append(f"{kind}: {title} - {row.get('description') or ''}".strip())
        except Exception:
            parts.append(f"{kind} ID {ident} (Details derzeit nicht verfuegbar)")
    return ("\n".join(parts) + "\n") if parts else ""


def _log_interaction(prompt: str, response: str, tokens: int,
                     task_id: Optional[str] = None, project_id: Optional[str] = None) -> None:
    """Persist to ai_interactions when the table exists; never break chat."""
    try:
        insert_row("ai_interactions", {
            "prompt": prompt[:2000],
            "response": (response or "")[:4000],
            "tokens_used": tokens or 0,
            "task_id": task_id,
            "project_id": project_id,
        })
    except Exception as e:
        logger.debug("ai_interactions nicht verfuegbar: %s", e)


@router.post("/chat")
async def ai_chat(request: ChatRequest):
    """AI chat with optional task/project context."""
    system_prompt = ("You are an AI assistant for a project management tool. "
                     "Help users with tasks, projects, and team collaboration. "
                     "Be concise and practical.")
    user_prompt = _context_for(request.task_id, request.project_id) + request.prompt
    result = await chat_completion(system_prompt, user_prompt)
    _log_interaction(request.prompt, result.get("content", ""), result.get("tokens_used", 0),
                     request.task_id, request.project_id)
    return {
        "response": result.get("content") or result.get("error", "no response"),
        "success": result.get("success", False),
        "tokens_used": result.get("tokens_used", 0),
        "cost": result.get("cost", 0.0),
        "provider": result.get("provider"),
        "model": result.get("model"),
    }


@router.post("/suggest")
async def ai_suggest(request: SuggestRequest = None):
    """AI task suggestions for a project."""
    project_id = request.project_id if request else None
    context = _context_for(None, project_id)
    system_prompt = ("You are an AI assistant for project management. "
                      "Suggest exactly 5 concrete, actionable tasks as a numbered list.")
    user_prompt = context + "Suggest 5 tasks for this project."
    result = await chat_completion(system_prompt, user_prompt)
    _log_interaction(user_prompt, result.get("content", ""), result.get("tokens_used", 0),
                     None, project_id)
    return {"success": result.get("success", False),
            "suggestions": result.get("content") or result.get("error"),
            "tokens_used": result.get("tokens_used", 0), "cost": result.get("cost", 0.0),
            "model": result.get("model")}


@router.post("/summarize")
async def ai_summarize(request: SummarizeRequest = None):
    """AI summary of project progress."""
    project_id = request.project_id if request else None
    context = _context_for(None, project_id)
    system_prompt = ("You are an AI assistant for project management. "
                     "Summarize project progress and status in 5 bullet points.")
    user_prompt = context + "Summarize the current project status."
    result = await chat_completion(system_prompt, user_prompt)
    _log_interaction(user_prompt, result.get("content", ""), result.get("tokens_used", 0),
                     None, project_id)
    return {"success": result.get("success", False),
            "summary": result.get("content") or result.get("error"),
            "tokens_used": result.get("tokens_used", 0), "cost": result.get("cost", 0.0),
            "model": result.get("model")}


@router.post("/analyze")
async def ai_analyze():
    """AI analysis of provided content."""
    system_prompt = ("You are an AI assistant for project management. "
                     "Analyze the given content and extract key information as bullet points.")
    user_prompt = "Analyze the attached project artifacts and list risks, owners, and next steps."
    result = await chat_completion(system_prompt, user_prompt)
    return {"success": result.get("success", False),
            "analysis": result.get("content") or result.get("error"),
            "tokens_used": result.get("tokens_used", 0), "cost": result.get("cost", 0.0),
            "model": result.get("model")}
