"""
Banking App Prompt Utilities

This module contains various prompt templates and utilities for using LLMs
(specifically Groq) to enhance the banking application with AI capabilities.
"""

import os

from groq import Groq

try:
    groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
except Exception as e:
    print(f"Error initializing Groq client: {e}")
    groq_client = None
TRANSACTION_ANALYSIS_PROMPT = "\nYou are a financial analysis assistant for a banking application.\nAnalyze the following transaction data and provide insights:\n\n{transaction_data}\n\nFocus on:\n1. Unusual spending patterns\n2. Potential savings opportunities\n3. Budget category recommendations\n"
FRAUD_DETECTION_PROMPT = "\nYou are a fraud detection system for a banking application.\nReview the following transaction and determine if it appears suspicious:\n\n{transaction_details}\n\nConsider:\n- Transaction location vs. user's normal locations\n- Transaction amount vs. typical spending\n- Merchant category and history\n- Time of transaction\n\nRate suspicion level from 1-10 and explain your reasoning.\n"
FINANCIAL_ADVISOR_PROMPT = "\nYou are a financial advisor assistant for a banking application.\nBased on the following user financial profile, provide personalized advice:\n\n{user_financial_profile}\n\nInclude:\n1. Short-term recommendations (next 30 days)\n2. Medium-term goals (3-6 months)\n3. Long-term financial planning advice\n"


def ask_groq(
    prompt_template: str,
    variables: Dict[str, str],
    system_message: str = "You are a helpful banking assistant.",
    model: str = "llama3-8b-8192",
    temperature: float = 0.2,
    max_tokens: int = 1000,
) -> str:
    """
    Send a prompt to Groq API with variable substitution.

    Args:
        prompt_template: The template string with {variable} placeholders
        variables: Dictionary of variables to substitute into the template
        system_message: The system message to set context
        model: The Groq model to use
        temperature: Controls randomness (0-1)
        max_tokens: Maximum tokens in the response

    Returns:
        The model's response as a string
    """
    if not groq_client:
        return "Groq client not initialized. Cannot make API call."
    filled_prompt = prompt_template.format(**variables)
    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": filled_prompt},
            ],
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"Error communicating with Groq API: {e}"
