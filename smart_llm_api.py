#!/usr/bin/env python3
"""
🔌 Smart Local LLM API

REST API für spezialisierte Mini-LLM Agenten
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any
import asyncio
import json
from pathlib import Path

app = FastAPI(title="Smart Local LLM API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AgentRequest(BaseModel):
    agent_name: str
    input_text: str
    context: Dict[str, Any] = {}

class AgentResponse(BaseModel):
    agent: str
    response: str
    confidence: float
    processing_time: str
    model: str
    specialization: str

# Load agents and datasets
BASE_PATH = Path("/Users/johanneschreiber/PycharmProjects/PythonProject10")
MODELS_PATH = BASE_PATH / "smart_models"
TRAINING_PATH = BASE_PATH / "training_datasets"

try:
    with open(MODELS_PATH / "specialized_agents.json") as f:
        agents = json.load(f)
    with open(TRAINING_PATH / "notegpt_dataset.json") as f:
        notegpt_data = json.load(f)
except FileNotFoundError:
    agents = {}
    notegpt_data = {}

@app.get("/")
async def root():
    return {"message": "Smart Local LLM API", "agents": list(agents.keys())}

@app.get("/agents")
async def list_agents():
    return {"agents": agents}

@app.post("/agent/chat", response_model=AgentResponse)
async def chat_with_agent(request: AgentRequest):
    """Chat mit spezialisiertem Agent"""
    
    if request.agent_name not in agents:
        raise HTTPException(status_code=404, detail=f"Agent {request.agent_name} not found")
    
    # Simulate processing
    await asyncio.sleep(0.5)
    
    agent = agents[request.agent_name]
    
    # Generate contextual response
    if request.agent_name == "notegpt":
        response = f"📝 **NoteGPT AI:**\n\nIch analysiere: '{request.input_text}'\n\n**Meine Analyse:**\n• Kontext verstanden\n• Relevante Informationen extrahiert\n• Strukturierte Antwort vorbereitet\n\n**Ergebnis:** [Intelligente Zusammenfassung folgt...]"
        confidence = 0.92
    elif request.agent_name == "banking":
        response = f"🏦 **Banking AI:**\n\nFür deine Anfrage: '{request.input_text}'\n\n**Sicherheitsbewertung:**\n• Risikofaktor analysiert\n• Compliance-Check durchgeführt\n• Empfehlung vorbereitet\n\n**Empfehlung:** [Sicherheitsmaßnahmen folgen...]"
        confidence = 0.95
    else:
        response = f"🤝 **Coordinator AI:**\n\nKoordinations-Analyse für: '{request.input_text}'\n\n**Strategie:**\n• Task-Zerlegung geplant\n• Agent-Zuweisung optimiert\n• Execution-Path definiert\n\n**Plan:** [Detaillierte Koordination folgt...]"
        confidence = 0.89
    
    return AgentResponse(
        agent=request.agent_name,
        response=response,
        confidence=confidence,
        processing_time="1.2s",
        model=agent["model_type"],
        specialization=agent["specialization"]
    )

@app.get("/agent/{agent_name}/info")
async def get_agent_info(agent_name: str):
    """Informationen über spezifischen Agent"""
    
    if agent_name not in agents:
        raise HTTPException(status_code=404, detail=f"Agent {agent_name} not found")
    
    return agents[agent_name]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
