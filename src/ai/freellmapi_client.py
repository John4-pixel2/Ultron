"""
FreeLLMAPI Client for Agent Factory
Implements the IsAClient protocol for integration with AgentFactory
"""

import os
from typing import Dict, Any, Optional
from src.ai.unified_llm_client import UnifiedLLMClient, LLMProvider


class FreeLLMAPIClient:
    """FreeLLMAPI client that implements the IsAClient protocol"""
    
    client_name = "FreeLLMAPI"
    SUPPORTS_SIMULATION = True
    
    def __init__(self, model: str = "auto", env: str = None, simulation_mode: bool = False):
        """
        Initialize FreeLLMAPI client
        
        Args:
            model: Model name to use (default: "auto" for automatic selection)
            env: Environment (not used, kept for compatibility)
            simulation_mode: Force simulation mode
        """
        self.model = model or "auto"
        self.simulation_mode = simulation_mode
        self.env = env or os.getenv('ENV', 'development')
        
        # Initialize the unified LLM client
        self.unified_client = UnifiedLLMClient(
            model=self.model,
            simulation_mode=simulation_mode,
            enable_cost_tracking=True
        )
        
        # Check if we're using FreeLLMAPI
        self.using_freellmapi = (self.unified_client.get_provider() == LLMProvider.FREE_LLM_API)
        
    def is_available(self) -> bool:
        """Check if the client is available"""
        return self.unified_client.is_available()
    
    def check_model_availability(self) -> dict:
        """Check model availability and return status"""
        try:
            if self.simulation_mode:
                return {'status': 'ok', 'mode': 'simulation'}
            
            if self.using_freellmapi:
                return {'status': 'ok', 'mode': 'freellmapi', 'model': self.model}
            else:
                return {'status': 'degraded', 'mode': 'fallback', 'reason': 'FreeLLMAPI not available, using fallback'}
        except Exception as e:
            return {'status': 'error', 'error': str(e)}
    
    def get_text_response(self, system_prompt: str, user_prompt: str, **kwargs) -> dict:
        """Get text response from LLM"""
        try:
            response = self.unified_client.get_text_response(system_prompt, user_prompt)
            
            # Add provider info
            response['provider'] = self.unified_client.get_provider().value
            response['client_name'] = self.client_name
            response['model'] = self.model
            
            return response
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'provider': 'error',
                'client_name': self.client_name,
                'model': self.model
            }
    
    def get_json_response(self, system_prompt: str, user_prompt: str, **kwargs) -> dict:
        """Get JSON response from LLM"""
        try:
            response = self.unified_client.get_json_response(system_prompt, user_prompt)
            
            # Add provider info
            response['provider'] = self.unified_client.get_provider().value
            response['client_name'] = self.client_name
            response['model'] = self.model
            
            return response
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'provider': 'error',
                'client_name': self.client_name,
                'model': self.model
            }
    
    def get_available_models(self) -> list:
        """Get list of available models from FreeLLMAPI"""
        if not self.using_freellmapi:
            return []
        
        try:
            import requests
            free_llm_url = os.getenv('FREE_LLM_API_URL', 'http://localhost:3001/v1')
            free_llm_key = os.getenv('FREE_LLM_API_KEY')
            
            headers = {
                "Authorization": f"Bearer {free_llm_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.get(f"{free_llm_url}/models", headers=headers, timeout=10)
            if response.status_code == 200:
                models = response.json()
                return [model.get('id') for model in models.get('data', [])]
            return []
        except Exception:
            return []
    
    def set_model(self, model: str):
        """Change the model for this client"""
        self.model = model
        # Reinitialize with new model
        self.unified_client = UnifiedLLMClient(
            model=self.model,
            simulation_mode=self.simulation_mode,
            enable_cost_tracking=True
        )
        self.using_freellmapi = (self.unified_client.get_provider() == LLMProvider.FREE_LLM_API)
