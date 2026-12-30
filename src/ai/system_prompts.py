"""
Centralized system prompts for AI agents.
"""

def get_prompt(key: str, **kwargs) -> str:
    """
    Retrieves and formats a system prompt.
    
    Args:
        key: The key of the prompt to retrieve.
        **kwargs: The values to format into the prompt.
        
    Returns:
        The formatted prompt string.
    """
    prompts = {
        "conflict_analysis": "Analyze the provided context and identify potential CONFLICTS between the different plans and roadmaps. Describe the conflicts clearly in plain text.",
        "json_formatting": "You are a JSON formatting expert. Convert the following text analysis into a JSON object with a single key 'conflicts', which is a list of strings.",
        "json_formatting_user": "Text to format:\n---\n{text_analysis}\n---\n\nYour output MUST be only the JSON object and nothing else."
    }
    return prompts.get(key, "").format(**kwargs)