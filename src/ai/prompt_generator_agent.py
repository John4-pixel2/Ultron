"""
Prompt Generator Agent

This agent embodies the AQUAL-Prompting Framework. It takes a high-level
objective and transforms it into a structured, detailed prompt for other
generative agents, ensuring high-quality, goal-aligned output.
"""
from typing import Any, Dict

from src.ai.base_llm_client import BaseLLMClient
from src.utils.agent_log import log


class PromptGeneratorAgent:
    """An agent that creates structured prompts from high-level goals."""

    def __init__(self, client: BaseLLMClient):
        self.client = client
        self.system_prompt = "You are a 'Principal Product Manager' and an expert in the AQUAL-Prompting Framework. Your task is to take a high-level feature request and convert it into a structured prompt with four sections: [Task], [User Journey], [Technology], and [Design Direction]. Be specific and detailed in each section to eliminate ambiguity for the developer agent."

    def generate_structured_prompt(self, high_level_goal: str) -> str:
        """
        Generates a structured, AQUAL-compliant prompt.
        """
        log('PromptGenerator', f"Generating structured prompt for goal: '{high_level_goal}'")
        response = self.client.get_text_response(self.system_prompt, high_level_goal)
        if response.get('success'):
            structured_prompt = response.get('content').content
            log('PromptGenerator', 'Successfully generated structured prompt.')
            return structured_prompt
        else:
            log('PromptGenerator', f'Failed to generate prompt: {response.get('error')}', level='error')
            return f'[Task]: Implement the following goal: {high_level_goal}'
