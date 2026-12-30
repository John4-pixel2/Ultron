"""
Contextual Retriever Agent

This agent is responsible for reading file contents and using a pool of
secondary, cost-effective AI models to summarize them, providing essential
context to other agents without exceeding token limits.
"""

from pathlib import Path
from typing import Any, List

from src.utils.agent_log import log
from src.utils.file_utils import get_file_content_with_line_numbers


class ContextualRetrieverAgent:
    """Summarizes file content using a pool of available AI clients."""

    def __init__(self, clients: List[Any], project_root: Path):
        """Initializes the agent with a list of clients to try for summarization."""
        self.clients = clients
        self.project_root = project_root
        self.system_prompt = "Summarize the following code file in 3-5 bullet points, focusing on its main purpose and key functions. Your summary must be concise."
        self.max_content_length = 8000

    def _get_content_for_files(self, file_paths: List[str]) -> List[dict]:
        """Reads content for a list of files and returns a list of dictionaries."""
        file_contents = []
        for file_path in file_paths:
            full_path = self.project_root / file_path
            content = get_file_content_with_line_numbers(full_path)
            file_contents.append({"path": file_path, "content": content})
        return file_contents

    def _summarize_content(self, content: str) -> str:
        """
        Iterates through available clients to get a summary for a single piece of content.
        Returns the summary text or an error message.
        """
        if not content or "ERROR: File not found" in content:
            return content
        pruned_content = content[: self.max_content_length]
        for client in self.clients:
            if not hasattr(client, "is_available") or not client.is_available():
                continue
            response = client.get_text_response(self.system_prompt, pruned_content)
            if response and response.get("success"):
                message_object = response.get("content")
                if message_object and hasattr(message_object, "content"):
                    summary = message_object.content
                    if summary:
                        return summary
        return "Error: All clients failed to provide a summary."

    def get_summarized_context(self, file_paths: List[str]) -> str:
        """
        Reads multiple files and returns a concatenated string of their AI-powered summaries.
        This is the main entry point for the agent.
        """
        if not file_paths:
            return ""
        files_to_process = self._get_content_for_files(file_paths)
        final_summaries = []
        for file_data in files_to_process:
            file_path = file_data["path"]
            content = file_data.get("content")
            summary_text = self._summarize_content(content)
            final_summaries.append(f"--- File: {file_path} ---\n{summary_text}\n")
        return "\n".join(final_summaries)
