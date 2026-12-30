"""
Teams router - live Supabase CRUD.
"""
from fastapi import APIRouter
from typing import Optional
from pydantic import BaseModel
import uuid

from src.services.taskade_db import insert_row, select_rows, select_one, update_row, delete_row

router = APIRouter()


class TeamCreate(BaseModel):
    name: str
    description: Optional[str] = None


class TeamUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


@router.get("")
async def list_teams():
    """Liste Teams (echte Abfrage; 503 wenn Tabelle fehlt)."""
    return select_rows("teams")


@router.post("")
async def create_team(body: TeamCreate):
    return insert_row("teams", body.dict(exclude_none=True))


@router.get("/{team_id}")
async def get_team(team_id: uuid.UUID):
    return select_one("teams", team_id)


@router.put("/{team_id}")
async def update_team(team_id: uuid.UUID, body: TeamUpdate):
    return update_row("teams", team_id, body.dict(exclude_none=True))


@router.delete("/{team_id}")
async def delete_team(team_id: uuid.UUID):
    return delete_row("teams", team_id)
