"""
System-Design & Performance Analysis Sub-Agent

This module contains a specialized AI agent responsible for high-level
analysis of project health, architecture, and performance trends.
"""
import json
from typing import Dict

from src.ai.grok_interface import GrokAPIClient
from src.config.settings import settings


class SystemDesignAgent:
    """A sub-agent that performs strategic analysis."""

    def __init__(self):
        """Initializes the SystemDesignAgent and its underlying API client."""
        try:
            self.client = GrokAPIClient(model=settings.get_ai_model())
            self._is_available = True
        except (ValueError, ImportError):
            self.client = None
            self._is_available = False

    def is_available(self) -> bool:
        """Checks if the AI client is properly configured and available."""
        return self._is_available

    def analyze_project_health(self, context_md_content: str, status_json_content: str) -> str:
        """
        Analyzes historical logs and current status to provide a strategic overview.
        """
        if not self.is_available():
            return 'Error: SystemDesignAgent is not available due to missing API key.'
        system_prompt = 'You are a "Chief Architect" AI. Your task is to analyze a comprehensive project context, including historical logs and the latest status report.\n\nYour goal is to identify high-level strategic insights, risks, and recommendations. Focus on:\n1.  **Trends:** Are there recurring errors or performance issues over time?\n2.  **Architectural Risks:** Do the identified code quality issues point to deeper design flaws?\n3.  **Strategic Recommendations:** What should the development team focus on next to improve project health and efficiency?\n\nProvide a concise, executive-level summary in Markdown format.'
        user_prompt = f'Please analyze the following project data and provide a strategic health report.\n\n<LATEST_STATUS_JSON>\n{status_json_content}\n</LATEST_STATUS_JSON>\n\n<HISTORICAL_CONTEXT_MD>\n{context_md_content}\n</HISTORICAL_CONTEXT_MD>\n'
        response = self.client.query(system_prompt, user_prompt, temperature=0.2, response_format=None)
        if response.get('error'):
            return f'Error during project health analysis: {response.get('details', response.get('raw_response'))}'
        return response.get('content', 'Error: Could not generate project health analysis.')
