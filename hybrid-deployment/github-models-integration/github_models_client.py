"""GitHub Models Integration for AI Prototyping"""
from typing import Dict, List, Optional, Any
import os
import requests

class GitHubModelsClient:
    def __init__(self):
        self.token = os.getenv("GITHUB_TOKEN", "")
        self.base_url = "https://api.github.com/models"
        self.headers = {"Authorization": f"Bearer {self.token}", "Accept": "application/vnd.github+json"}

    async def list_models(self) -> List[Dict[str, Any]]:
        """List available AI models"""
        try:
            resp = requests.get(self.base_url, headers=self.headers)
            return resp.json() if resp.status_code == 200 else []
        except Exception as e:
            return [{"error": str(e)}]

    async def generate_code(self, prompt: str, model: str = "gpt-4") -> Dict[str, Any]:
        """Generate code using GitHub Models"""
        payload = {"model": model, "messages": [{"role": "user", "content": prompt}]}
        try:
            resp = requests.post(f"{self.base_url}/generate", headers=self.headers, json=payload)
            return resp.json() if resp.status_code == 200 else {"error": resp.text}
        except Exception as e:
            return {"error": str(e)}

    async def compare_models(self, task: str) -> Dict[str, Any]:
        """Compare different models for same task"""
        models = ["gpt-4", "claude-3-sonnet", "llama-3-70b"]
        results = {}
        for m in models:
            results[m] = await self.generate_code(task, m)
        return results
