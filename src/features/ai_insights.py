"""Module for ai insights."""

from typing import Any, Dict, List


def load_ai_context(path="context_for_ai.txt"):
    """Loads context from a file, handling potential errors."""
    try:
        with open(path, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        return "Context file not found."


def generate_insights_prompt(user_transactions: List[Dict[str, Any]]) -> str:
    """Constructs a prompt for an AI to generate banking insights."""
    transactions_str = "\n".join([str(tx) for tx in user_transactions])
    prompt = f"\n    App context:\n    {load_ai_context()}\n\n    User activity:\n    {transactions_str}\n\n    Generate helpful banking insights based on the above.\n    "
    return prompt
