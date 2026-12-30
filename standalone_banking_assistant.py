"""
Standalone Banking Assistant

This is a self-contained example of using Groq for a banking assistant
that doesn't rely on the main banking app framework.
"""

import os

from groq import Groq

groq_api_key = os.environ.get("GROQ_API_KEY")
if not groq_api_key:
    print("Error: GROQ_API_KEY environment variable not set")
    exit(1)
groq_client = Groq(api_key=groq_api_key)


class BankingAssistant:
    """A standalone banking assistant powered by Groq."""

    def __init__(self, model="llama3-8b-8192"):
        """
        Initialize the banking assistant.

        Args:
            model: The Groq model to use
        """
        self.model = model
        self.conversation_history = []

    def add_to_history(self, role: str, content: str):
        """
        Add a message to the conversation history.

        Args:
            role: The role (system, user, assistant)
            content: The message content
        """
        self.conversation_history.append({"role": role, "content": content})

    def reset_conversation(self):
        """Reset the conversation history."""
        self.conversation_history = []
