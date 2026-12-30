"""
Generic AI Chat Module
Handles the interaction loop with the Groq API.
"""

import json
import os

from app_utils.i18n.get_text import get_text

try:
    from groq import Groq
except ImportError:
    Groq = None


def start_ai_chat(
    user_name: str,
    system_prompt: str,
    user_input: str,
    context_data: dict | None = None,
) -> str:
    """
    Handles a single AI chat turn. It takes user input and returns the AI's response.
    This is now a non-interactive function suitable for a web server or CLI loop.

    Args:
        user_name (str): The name of the user interacting with the AI.
        system_prompt (str): The initial instruction defining the AI's role.
        user_input (str): The user's current message.
        context_data (dict, optional): A dictionary containing structured data to be prepended to the system prompt.

    Returns:
        str: The AI's response message.
    """
    if not Groq:
        return get_text("ai_chat_not_available")
    try:
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    except Exception as e:
        return f"Error initializing Groq client: {e}"
    if context_data:
        context_str = json.dumps(context_data, indent=2)
        user_input = (
            f"CONTEXT:\n```json\n{context_str}\n```\n\nUSER QUESTION:\n{user_input}"
        )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_input},
    ]
    completion = client.chat.completions.create(
        model="llama3-8b-8192", messages=messages, temperature=0.5
    )
    return completion.choices[0].message.content
