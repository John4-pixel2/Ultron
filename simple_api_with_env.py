#!/usr/bin/env python3
"""
Simple API mit korrektem Environment Loading
Löst das Supabase Konfigurationsproblem
"""

import sys
import os
from pathlib import Path

# Environment laden
sys.path.append(str(Path.cwd()))
from load_env import load_env_file
load_env_file()

from fastapi import FastAPI
from supabase import create_client
import uvicorn

app = FastAPI(title="Structured AI System API")

@app.get("/")
async def root():
    """Root Endpoint mit Supabase Status"""
    try:
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_KEY")
        
        print(f"DEBUG: SUPABASE_URL = {supabase_url}")
        print(f"DEBUG: SUPABASE_KEY = {supabase_key[:20] if supabase_key else 'None'}...")
        
        if not supabase_url or not supabase_key:
            return {
                "status": "limited",
                "message": "Supabase nicht konfiguriert",
                "timestamp": "2026-04-22T00:36:57.032652",
                "debug": {
                    "url_found": bool(supabase_url),
                    "key_found": bool(supabase_key)
                }
            }
        
        # Supabase Connection Test
        client = create_client(supabase_url, supabase_key)
        
        # Teste agent_activities Tabelle
        result = client.table('agent_activities').select('*').limit(1).execute()
        
        return {
            "status": "healthy",
            "message": "Supabase verbunden",
            "timestamp": "2026-04-22T00:36:57.032652",
            "database": "connected",
            "debug": {
                "url": supabase_url[:30] + "...",
                "table_data": result.data[:1] if result.data else None
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "message": f"Supabase Fehler: {str(e)}",
            "timestamp": "2026-04-22T00:36:57.032652",
            "debug": {
                "error_type": type(e).__name__,
                "error_details": str(e)
            }
        }

@app.get("/health")
async def health_check():
    """Health Check Endpoint"""
    return await root()

@app.get("/docs")
async def docs():
    """Docs Redirect"""
    return {"redirect": "/docs"}

@app.post("/agents/{agent_id}/state")
async def save_agent_state(agent_id: str, state_data: dict):
    """Agent State speichern"""
    try:
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_KEY")
        
        if not supabase_url or not supabase_key:
            return {"error": "Supabase nicht konfiguriert"}
        
        client = create_client(supabase_url, supabase_key)
        
        # In agent_activities speichern (als Fallback)
        result = client.table('agent_activities').insert({
            'agent_type': agent_id,
            'activity': 'state_update',
            'metadata': state_data,
            'session_id': 'api_session'
        }).execute()
        
        return {
            "success": True,
            "message": "Agent State gespeichert",
            "data": result.data
        }
        
    except Exception as e:
        return {"error": f"Speichern fehlgeschlagen: {e}"}

@app.get("/agents/{agent_id}/state")
async def get_agent_state(agent_id: str):
    """Agent State abrufen"""
    try:
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_KEY")
        
        if not supabase_url or not supabase_key:
            return {"error": "Supabase nicht konfiguriert"}
        
        client = create_client(supabase_url, supabase_key)
        
        # Aus agent_activities abrufen
        result = client.table('agent_activities').select('*').eq('agent_type', agent_id).order('created_at', desc=True).limit(1).execute()
        
        return {
            "success": True,
            "data": result.data[0] if result.data else None
        }
        
    except Exception as e:
        return {"error": f"Abrufen fehlgeschlagen: {e}"}

if __name__ == "__main__":
    print("Starte Simple API mit Environment Loading...")
    print(f"Working Directory: {Path.cwd()}")
    print(f"Python Path: {sys.path[:3]}...")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
