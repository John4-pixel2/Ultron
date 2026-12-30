"""
FreeLLM Client for Taskade Clone
"""

import httpx
from typing import Dict, Any, Optional
from src.config import settings


class FreeLLMClient:
    """FreeLLM API client"""
    
    def __init__(self):
        self.base_url = settings.freellm_url
        self.api_key = settings.freellm_api_key
        self.client = httpx.AsyncClient(timeout=60.0)
    
    async def chat_completion(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str = "auto"
    ) -> Dict[str, Any]:
        """
        Send chat completion request to FreeLLM
        
        Args:
            system_prompt: System prompt
            user_prompt: User prompt
            model: Model name (default: auto)
        
        Returns:
            Response with content, tokens_used, cost
        """
        try:
            response = await self.client.post(
                self.base_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 2000
                }
            )
            
            response.raise_for_status()
            data = response.json()
            
            # Extract content
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            
            # Extract usage
            usage = data.get("usage", {})
            tokens_used = usage.get("total_tokens", 0)
            
            # Calculate cost (approximate: $0.001 per 1K tokens)
            cost = (tokens_used / 1000) * 0.001
            
            return {
                "success": True,
                "content": content,
                "tokens_used": tokens_used,
                "cost": cost,
                "model": data.get("model", model)
            }
            
        except httpx.HTTPError as e:
            return {
                "success": False,
                "error": f"HTTP error: {str(e)}",
                "content": "",
                "tokens_used": 0,
                "cost": 0
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Error: {str(e)}",
                "content": "",
                "tokens_used": 0,
                "cost": 0
            }
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


# Global client instance
_freellm_client: Optional[FreeLLMClient] = None


def get_freellm_client() -> FreeLLMClient:
    """Get or create FreeLLM client instance"""
    global _freellm_client
    if _freellm_client is None:
        _freellm_client = FreeLLMClient()
    return _freellm_client
