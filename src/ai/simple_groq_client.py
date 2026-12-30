"""
Simple Groq Client for Design Workflow
Direct integration with working API
"""

import json
import os
from typing import Any, Dict, List

import requests
from dotenv import load_dotenv

load_dotenv(".env.development")
load_dotenv(".env")


class SimpleGroqClient:
    """Simple Groq API client that works"""

    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.base_url = "https://api.groq.com/openai/v1"
        self.model = "llama-3.3-70b-versatile"

        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")

    def get_text_response(self, system_prompt: str, user_prompt: str) -> str:
        """Get text response from Groq API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        data = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.7,
            "max_tokens": 2000,
        }

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=30,
            )

            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                return f"API Error: {response.status_code} - {response.text}"

        except Exception as e:
            return f"Connection Error: {str(e)}"

    def get_json_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """Get JSON response from Groq API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        data = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.3,
            "max_tokens": 2000,
            "response_format": {"type": "json_object"},
        }

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=30,
            )

            if response.status_code == 200:
                result = response.json()
                content = result["choices"][0]["message"]["content"]

                # Try to parse as JSON
                try:
                    return {"success": True, "content": json.loads(content)}
                except json.JSONDecodeError:
                    return {"success": True, "content": {"response": content}}
            else:
                return {
                    "success": False,
                    "error": f"API Error: {response.status_code} - {response.text}",
                }

        except Exception as e:
            return {"success": False, "error": f"Connection Error: {str(e)}"}


# Create a compatible GroqAPIClient class
class GroqAPIClient:
    """Compatible GroqAPIClient for existing code"""

    def __init__(self):
        self.client = SimpleGroqClient()

    def get_text_response(self, system_prompt: str, user_prompt: str) -> str:
        return self.client.get_text_response(system_prompt, user_prompt)

    def get_json_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        return self.client.get_json_response(system_prompt, user_prompt)
