#!/usr/bin/env python3
"""LLM Capability Manager - Zentrale Übersicht aller LLM-Systeme."""

import psutil
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Dict, List, Set

class Capability(Enum):
    TEXT = "text"
    CODE = "code"
    VISION = "vision"

@dataclass
class LLMSystem:
    id: str
    name: str
    capabilities: Set[Capability]
    status: str

class LLMCapabilityManager:
    def __init__(self):
        self.systems: Dict[str, LLMSystem] = {}
        self.resources = self._check_resources()
        self._init_systems()
    
    def _check_resources(self):
        mem = psutil.virtual_memory()
        return {"memory_gb": mem.total / (1024**3), "cpu_cores": psutil.cpu_count()}
    
    def _init_systems(self):
        self.systems["freellm"] = LLMSystem("freellm", "FreeLLM", {Capability.TEXT, Capability.CODE}, "available")
        self.systems["openrouter"] = LLMSystem("openrouter", "OpenRouter", {Capability.TEXT, Capability.CODE, Capability.VISION}, "available")
        
        try:
            from airllm import AutoModel
            self.systems["airllm"] = LLMSystem("airllm", "AIRLLM", {Capability.TEXT, Capability.CODE}, "available")
        except:
            self.systems["airllm"] = LLMSystem("airllm", "AIRLLM", {Capability.TEXT, Capability.CODE}, "unavailable")
    
    def find_vision_models(self) -> List[str]:
        return ["gemini-4-carbon (OpenRouter)", "qwen4-max (OpenRouter)", "pixtral-large-2502 (OpenRouter)"]
    
    def get_overview(self) -> Dict:
        return {
            "systems": {k: {"name": v.name, "status": v.status} for k, v in self.systems.items()},
            "resources": self.resources,
            "vision_models": self.find_vision_models()
        }

if __name__ == "__main__":
    mgr = LLMCapabilityManager()
    print(mgr.get_overview())
