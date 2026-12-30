"""
Paperclip Swarm Bridge
Integrates our Swarm Coordinator with Paperclip agent management
"""

import requests
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class PaperclipSwarmBridge:
    """Bridge between Swarm Coordinator and Paperclip"""
    
    def __init__(self, paperclip_url: str = "http://127.0.0.1:3100"):
        self.paperclip_url = paperclip_url
        self.api_url = f"{paperclip_url}/api"
        self.jwt_token = None
    
    def _get_headers(self) -> Dict[str, str]:
        """Get headers for API requests"""
        headers = {
            "Content-Type": "application/json"
        }
        if self.jwt_token:
            headers["Authorization"] = f"Bearer {self.jwt_token}"
        return headers
    
    def check_health(self) -> bool:
        """Check if Paperclip is healthy"""
        try:
            response = requests.get(f"{self.api_url}/health", timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Paperclip health check failed: {e}")
            return False
    
    def register_swarm_agent(self, agent_id: str, agent_type: str, 
                            capabilities: List[str], model: str) -> Dict:
        """Register a swarm agent in Paperclip"""
        try:
            payload = {
                "agent_id": agent_id,
                "agent_type": agent_type,
                "capabilities": capabilities,
                "model": model,
                "status": "active",
                "registered_at": datetime.now().isoformat()
            }
            
            response = requests.post(
                f"{self.api_url}/agents",
                headers=self._get_headers(),
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                return {"success": True, "data": response.json()}
            else:
                return {"success": False, "error": response.text}
                
        except Exception as e:
            logger.error(f"Failed to register agent: {e}")
            return {"success": False, "error": str(e)}
    
    def log_agent_activity(self, agent_id: str, activity_type: str, 
                          details: Dict, model_used: str) -> Dict:
        """Log agent activity to Paperclip"""
        try:
            payload = {
                "agent_id": agent_id,
                "activity_type": activity_type,
                "details": details,
                "model_used": model_used,
                "timestamp": datetime.now().isoformat()
            }
            
            response = requests.post(
                f"{self.api_url}/activities",
                headers=self._get_headers(),
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                return {"success": True, "data": response.json()}
            else:
                return {"success": False, "error": response.text}
                
        except Exception as e:
            logger.error(f"Failed to log activity: {e}")
            return {"success": False, "error": str(e)}
    
    def report_model_usage(self, agent_id: str, model: str, 
                          tokens_used: int, cost: float = 0.0) -> Dict:
        """Report model usage for cost tracking"""
        try:
            payload = {
                "agent_id": agent_id,
                "model": model,
                "tokens_used": tokens_used,
                "cost": cost,
                "timestamp": datetime.now().isoformat()
            }
            
            response = requests.post(
                f"{self.api_url}/usage",
                headers=self._get_headers(),
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                return {"success": True, "data": response.json()}
            else:
                return {"success": False, "error": response.text}
                
        except Exception as e:
            logger.error(f"Failed to report usage: {e}")
            return {"success": False, "error": str(e)}
    
    def get_agent_status(self, agent_id: str) -> Dict:
        """Get agent status from Paperclip"""
        try:
            response = requests.get(
                f"{self.api_url}/agents/{agent_id}",
                headers=self._get_headers(),
                timeout=10
            )
            
            if response.status_code == 200:
                return {"success": True, "data": response.json()}
            else:
                return {"success": False, "error": response.text}
                
        except Exception as e:
            logger.error(f"Failed to get agent status: {e}")
            return {"success": False, "error": str(e)}


class SwarmCoordinatorWithPaperclip:
    """Swarm Coordinator with Paperclip integration"""
    
    def __init__(self, paperclip_url: str = "http://127.0.0.1:3100"):
        from src.ai.swarm_coordinator import SwarmCoordinator
        self.swarm_coordinator = SwarmCoordinator()
        self.paperclip_bridge = PaperclipSwarmBridge(paperclip_url)
        self.paperclip_enabled = self.paperclip_bridge.check_health()
        
        if self.paperclip_enabled:
            logger.info("✅ Paperclip integration enabled")
            self._register_all_agents()
        else:
            logger.warning("⚠️  Paperclip not available, running without integration")
    
    def _register_all_agents(self):
        """Register all swarm agents in Paperclip"""
        from src.ai.agent_types import AgentType
        
        agent_mappings = {
            AgentType.DEVELOPER: {
                "capabilities": ["ui_development", "streamlit", "react"],
                "model": "qwen/qwen3-coder:free"
            },
            AgentType.TESTER: {
                "capabilities": ["validation", "quality_check", "testing"],
                "model": "auto"
            },
            AgentType.ANALYZER: {
                "capabilities": ["learning", "knowledge_acquisition"],
                "model": "auto"
            }
        }
        
        for agent_type, config in agent_mappings.items():
            agent_id = f"swarm_{agent_type.name.lower()}"
            result = self.paperclip_bridge.register_swarm_agent(
                agent_id=agent_id,
                agent_type=agent_type.name,
                capabilities=config["capabilities"],
                model=config["model"]
            )
            
            if result["success"]:
                logger.info(f"✅ Registered {agent_id} in Paperclip")
            else:
                logger.warning(f"⚠️  Failed to register {agent_id}")
    
    def delegate_task_with_tracking(self, agent_type, description: str, 
                                   priority: int = 1) -> str:
        """Delegate task with Paperclip tracking"""
        # Delegate to swarm coordinator
        task_id = self.swarm_coordinator.delegate_task(agent_type, description, priority)
        
        # Log to Paperclip if enabled
        if self.paperclip_enabled:
            agent_id = f"swarm_{agent_type.name.lower()}"
            
            # Get model for this agent
            from src.ai.unified_llm_client import get_llm_client
            client = get_llm_client(agent_type=agent_id)
            model = client.model
            
            self.paperclip_bridge.log_agent_activity(
                agent_id=agent_id,
                activity_type="task_delegation",
                details={
                    "task_id": task_id,
                    "description": description,
                    "priority": priority
                },
                model_used=model
            )
        
        return task_id
    
    def report_model_usage(self, agent_id: str, model: str, 
                          tokens_used: int, cost: float = 0.0):
        """Report model usage to Paperclip"""
        if self.paperclip_enabled:
            self.paperclip_bridge.report_model_usage(
                agent_id=agent_id,
                model=model,
                tokens_used=tokens_used,
                cost=cost
            )
