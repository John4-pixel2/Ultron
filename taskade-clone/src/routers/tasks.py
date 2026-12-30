"""
Tasks router - live Supabase CRUD.
"""
from fastapi import APIRouter
from typing import Optional
from pydantic import BaseModel
import uuid

from src.services.taskade_db import insert_row, select_rows, select_one, update_row, delete_row

router = APIRouter()


class TaskCreate(BaseModel):
    project_id: uuid.UUID
    title: str
    description: Optional[str] = None
    status: Optional[str] = "todo"
    priority: Optional[str] = "medium"


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None


@router.get("")
async def list_tasks(project_id: Optional[uuid.UUID] = None, status: Optional[str] = None):
    """Liste Tasks (echte Abfrage; 503 wenn Tabelle fehlt)."""
    return select_rows("tasks", {
        "project_id": str(project_id) if project_id else None,
        "status": status,
    })


@router.post("")
async def create_task(body: TaskCreate):
    return insert_row("tasks", body.dict(exclude_none=True))


@router.get("/{task_id}")
async def get_task(task_id: uuid.UUID):
    return select_one("tasks", task_id)


@router.put("/{task_id}")
async def update_task(task_id: uuid.UUID, body: TaskUpdate):
    return update_row("tasks", task_id, body.dict(exclude_none=True))


@router.delete("/{task_id}")
async def delete_task(task_id: uuid.UUID):
    return delete_row("tasks", task_id)


@router.get("/{task_id}/children")
async def get_child_tasks(task_id: uuid.UUID):
    return select_rows("tasks", {"parent_id": str(task_id)})
