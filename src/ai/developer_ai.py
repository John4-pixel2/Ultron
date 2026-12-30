"""
This module defines the DeveloperAI agent, which is responsible for generating
code fixes based on instructions from the TriageAgent/Architect.
"""

from typing import Any, List, Optional, Tuple

from src.ai.base_client import BaseAPIClient


class DeveloperAI:
    """
    A specialized agent that takes a file, its content, and a natural language
    instruction, and proposes a new version of the file with the fix implemented.
    """

    def __init__(self, clients: List[BaseAPIClient]):
        """
        Initializes the DeveloperAI with a list of operational AI clients.

        Args:
            clients: A list of AI client instances that conform to the BaseAPIClient interface.
        """
        if not clients:
            raise ValueError(
                "DeveloperAI must be initialized with at least one AI client."
            )
        self.clients = clients[0]

    def propose_fix(
        self,
        file_path: str,
        content: Optional[str],
        instruction: str,
        knowledge_context: Optional[str] = None,
    ) -> Tuple[bool, str]:
        """
        Uses the AI client to generate a code fix or identify a file path.

        Args:
            file_path: The path to the file to be fixed, or 'TBD_by_agent'.
            content: The current content of the file, or None if in deduction mode.
            instruction: The natural language instruction for the fix or analysis.

        Returns:
            A tuple (success, content), where content is either the new file
            content, the identified file path, or an error message.
        """
        system_prompt = "You are an expert Python developer. Your task is to fix a single file based on a specific instruction.\n\n**CRITICAL RULES:**\n1.  You MUST return the complete, raw code for the entire file.\n2.  Do NOT add any explanations, comments, or markdown formatting like ```python ... ```."
        knowledge_section = (
            f"\n\nRelevant successful project knowledge:\n{knowledge_context}"
            if knowledge_context
            else ""
        )
        if file_path == "TBD_by_agent":
            user_prompt = instruction + knowledge_section
        else:
            user_prompt = f"Based on the instruction, please provide the complete, corrected code for the file '{file_path}'.\n\nInstruction: {instruction}{knowledge_section}\n\nFile Content:\n```python\n{content}\n```\n"
        try:
            response_dict = self.clients.get_text_response(
                system_prompt=system_prompt, user_prompt=user_prompt
            )
            if response_dict and response_dict.get("success"):
                suggested_code = response_dict.get("content")
                if suggested_code and isinstance(suggested_code, str):
                    if suggested_code.startswith("```python"):
                        suggested_code = suggested_code[len("```python") :].strip()
                    if suggested_code.endswith("```"):
                        suggested_code = suggested_code[:-3].strip()
                    return (True, suggested_code)
                else:
                    return (
                        False,
                        "AI returned a successful but empty or invalid response.",
                    )
            else:
                error_details = (
                    response_dict.get("error", "Unknown error from client")
                    if response_dict
                    else "Client returned None"
                )
                return (
                    False,
                    f"DeveloperAI failed to get code from client: {error_details}",
                )
        except Exception as e:
            return (False, f"An unexpected error occurred in DeveloperAI: {e}")
