"""
Code-Mapper Sub-Agent

This module contains a specialized AI agent responsible for analyzing multiple
code files and creating a structured "map" of their relationships.
"""

from typing import Dict

from src.ai.grok_interface import GrokAPIClient


class CodeMapper:
    """A sub-agent that creates a high-level map of code interactions."""

    def __init__(self):
        self.client = GrokAPIClient(model="llama3-70b-8192")

    def create_code_map(self, file_contents: Dict[str, str], user_goal: str) -> str:
        """
        Analyzes multiple file contents and generates a structured map.
        """
        system_prompt = "You are a \"Code-Mapper\" AI. Your task is to analyze the content of several code files and a user's high-level goal. Create a concise, structured Markdown summary that maps the relationships between the files.\n\n**Your Analysis Must Focus On:**\n1.  **Key Entities:** Identify the main classes and functions in each file.\n2.  **Connections:** Show how they are connected (e.g., \"File A's `handle_request` function calls File B's `process_data` function\").\n3.  **Relevance to Goal:** Briefly explain how this map relates to the user's stated goal.\n\nYour output MUST be a well-formatted Markdown document. Do not include the full code, only the map of interactions."
        context_str = "\n\n".join(
            [
                f"--- File: {path} ---\n```python\n{content}\n```"
                for path, content in file_contents.items()
            ]
        )
        user_prompt = f"User Goal: {user_goal}\n\n{context_str}\n\nCreate a code map based on the above files and goal."
        response = self.client.chat_completion(
            system_prompt=system_prompt, user_prompt=user_prompt, max_tokens=2000
        )
        return response.choices[0].message.content
