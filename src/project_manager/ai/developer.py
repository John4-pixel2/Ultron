"""
Developer AI Module for Projektmanager Mastermind.

This module provides AI-powered code generation and modification capabilities.
"""

from typing import List, Optional, Tuple

from .base_client import BaseAPIClient


class DeveloperAI:
    """
    A specialized agent that takes a file, its content, and a natural language
    instruction, and proposes a new version of the file with the fix implemented.
    """

    def __init__(self, clients: List[BaseAPIClient]):
        """
        Initialize the DeveloperAI with a list of operational AI clients.

        Args:
            clients: A list of AI client instances that conform to the BaseAPIClient interface.
        """
        if not clients:
            raise ValueError(
                "DeveloperAI must be initialized with at least one AI client."
            )
        self.client = clients[0]

    def propose_fix(
        self, file_path: str, content: Optional[str], instruction: str
    ) -> Tuple[bool, str]:
        """
        Generate a code fix or modification based on the given instruction.

        Args:
            file_path: The path to the file to be modified.
            content: The current content of the file, or None if not available.
            instruction: Natural language instruction for the modification.

        Returns:
            Tuple[bool, str]: A tuple containing:
                - bool: Whether the operation was successful
                - str: The modified content or an error message
        """
        system_prompt = "You are an expert Python developer. Your task is to fix a single file based on a specific instruction.\n\n**CRITICAL RULES:**\n1.  You MUST return the complete, raw code for the entire file.\n2.  Do NOT add any explanations, comments, or markdown formatting like ```python ... ```."
        if not self.client or not self.client.is_available():
            return (False, "AI service is currently unavailable.")
        try:
            if file_path == "TBD_by_agent":
                user_prompt = instruction
            else:
                user_prompt = f"Based on the instruction, please provide the complete, corrected code for the file '{file_path}'.\n\nInstruction: {instruction}\n\nFile Content:\n```python\n{content}\n```"
            response = self.client.get_text_response(
                system_prompt=system_prompt, user_prompt=user_prompt
            )
            if response and response.get("success"):
                suggested_code = response.get("content")
                if suggested_code and isinstance(suggested_code, str):
                    if suggested_code.startswith("```python"):
                        suggested_code = suggested_code[len("```python") :].strip()
                    if suggested_code.endswith("```"):
                        suggested_code = suggested_code[:-3].strip()
                    return (True, suggested_code)
                return (
                    False,
                    "AI returned a successful but empty or invalid response.",
                )
            error_details = (
                response.get("error", "Unknown error from client")
                if response
                else "Client returned None"
            )
            return (
                False,
                f"DeveloperAI failed to get code from client: {error_details}",
            )
        except Exception as e:
            return (False, f"An unexpected error occurred in DeveloperAI: {e}")
