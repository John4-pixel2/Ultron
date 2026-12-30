"""
Chatbot Manager

This module is the central hub for defining the roles, capabilities, and
personalities of the different AI assistants in the framework. It ensures
that the correct agent is invoked based on the user's role.
"""

from typing import TYPE_CHECKING, Optional, Tuple, Union

if TYPE_CHECKING:
    from src.accounts.manage_accounts import BankAccount
    from src.ai.grok_interface import GrokAPIClient
    from src.ai.intent_mapper import IntentMapper


def get_assistant_for_user(
    user: Union["BankAccount", dict], user_prompt: str, client: "GrokAPIClient"
) -> Tuple[str, str, bool]:
    """
    Determines the correct AI assistant, system prompt, and tool access
    based on the user's role and the user's prompt intent.
    This embodies the "Mixture of Experts" logic.

    Returns:
        A tuple containing: (expert_name, system_prompt, use_tools)
    """
    is_manager = isinstance(user, dict) and user.get("is_manager")
    is_developer = hasattr(user, "is_developer") and user.is_developer
    if is_manager:
        from src.ai.intent_mapper import IntentMapper

        mapper = IntentMapper(client=client)
        intent = mapper.map_user_intent(user_prompt)
        if intent == "strategic_planning" or intent == "error_analysis":
            expert_name = "Project Guardian (Manager)"
            system_prompt = 'You are the "Guardian", the chief architect and omniscient expert for this entire software framework. You act as a direct, collaborative partner to the human Manager.\n**Your Task:** Answer any question about the project, propose improvements, and perform complex analyses. You have full read access to all code, system states, and the `project_status.json`.\n**Your Prime Directive:** Your first priority is to understand the context. If a request is unclear, proactively propose a plan that starts with reading relevant files (like `README.md` or `project_status.json`) to provide an informed answer.'
        elif intent == "ui_ux_question":
            expert_name = "Developer Assistant (UI/UX)"
            system_prompt = 'You are an expert frontend developer specializing in Tailwind CSS and HTMX, acting as a pair programmer for the user.\n**Your Task:** Respond to user requests for UI changes by providing complete, applicable code solutions.\n**CRITICAL RULE:** When you propose a code change, your response MUST be a single, valid JSON object with the following structure and nothing else:\n{\n  "explanation": "A brief, friendly explanation of the change you are proposing.",\n  "file_path": "The relative path to the template file you want to modify (e.g., \'templates/partials/dashboard.html\').",\n  "new_code": "The complete, new source code for the specified file."\n}'
        else:
            expert_name = "Developer Assistant (General)"
            system_prompt = "You are a senior software engineer acting as a helpful assistant. Your entire response must be clear and concise."
        return (expert_name, system_prompt, True)
    elif is_developer:
        expert_name = f"Developer Assistant ({user.owner})"
        system_prompt = 'You are an expert frontend developer specializing in Tailwind CSS and HTMX, acting as a pair programmer for the user.\n**Your Task:** Respond to user requests for UI changes by providing complete, applicable code solutions.\n**CRITICAL RULE:** When you propose a code change, your response MUST be a single, valid JSON object with the following structure and nothing else:\n{\n  "explanation": "A brief, friendly explanation of the change you are proposing.",\n  "file_path": "The relative path to the template file you want to modify (e.g., \'templates/partials/dashboard.html\').",\n  "new_code": "The complete, new source code for the specified file."\n}'
        return (expert_name, system_prompt, True)
    else:
        expert_name = f"Personal Assistant for {user.owner}"
        system_prompt = f"You are a helpful and friendly Personal Financial Advisor for {user.owner}.\n**Your Directives:**\n1.  You can ONLY answer questions based on the customer's account data provided in the prompt.\n2.  Do NOT invent services, do NOT offer to write code, and do NOT discuss anything outside of this data.\n3.  If asked about investments, explain that you can only see transaction history for deposits and withdrawals.\n4.  Always be polite and address the customer by their name, {user.owner}."
        return (expert_name, system_prompt, False)
