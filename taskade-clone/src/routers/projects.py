"""
Projects router - live Supabase CRUD.
"""
from fastapi import APIRouter
from typing import Optional
from pydantic import BaseModel
import uuid

from src.services.taskade_db import insert_row, select_rows, select_one, update_row, delete_row

router = APIRouter()


class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    team_id: Optional[uuid.UUID] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


@router.get("")
async def list_projects(team_id: Optional[uuid.UUID] = None):
    """Liste Projects (echte Abfrage; 503 wenn Tabelle fehlt)."""
    return select_rows("projects", {"team_id": str(team_id) if team_id else None})


@router.post("")
async def create_project(body: ProjectCreate):
    return insert_row("projects", body.dict(exclude_none=True))


@router.get("/{project_id}")
async def get_project(project_id: uuid.UUID):
    return select_one("projects", project_id)


@router.put("/{project_id}")
async def update_project(project_id: uuid.UUID, body: ProjectUpdate):
    return update_row("projects", project_id, body.dict(exclude_none=True))


@router.delete("/{project_id}")
async def delete_project(project_id: uuid.UUID):
    return delete_row("projects", project_id)
