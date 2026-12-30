import datetime
import json
import logging
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
try:
    from groq import Groq
except ImportError:
    Groq = None

from src.accounts.manage_accounts import BankAccount
from src.ai.chatbot_manager import EXPERTS, get_expert_details
from src.ai.knowledge_base import (
    save_failed_interaction,
    save_knowledge_summary,
    save_successful_interaction,
)
from src.ai.safe_executor import SafeExecutor

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

# --- Refactored Helper Functions for _execute_ai_task ---


def _get_ai_expert(
    user_request: str, client: Any, user: Optional[BankAccount]
) -> Tuple[str, str, str, str]:
    """Selects the appropriate AI expert and returns their details."""
    return get_expert_details(user_request, client, user=user)


def _load_context_for_expert(
    expert_name: str, user_request: str, system_prompt: str
) -> Tuple[str, bool]:
    """Loads relevant context for the selected AI expert."""
    large_context_loaded = False
    if expert_name == "Generalist Developer":
        file_match = re.search("([\\w/.-]+\\.py)", user_request)
        if file_match:
            file_path_str = file_match.group(1)
            target_file_path = PROJECT_ROOT / file_path_str
            if target_file_path.exists():
                print(
                    f"Context found: Loading content of '{file_path_str}' for the AI."
                )
                try:
                    with open(target_file_path, "r", encoding="utf-8") as f:
                        file_content = f.read()
                    context_prompt = f"\nYou have been asked to modify the file '{file_path_str}'.\nHere is its current, full content. Use this as the basis for your refactoring.\nDo not invent new content; modify the existing code.\n\n--- START {file_path_str} ---\n{file_content}\n--- END {file_path_str} ---"
                    system_prompt = context_prompt + "\n\n" + system_prompt
                    large_context_loaded = True
                except Exception as e:
                    print(f"Warning: Could not load context for '{file_path_str}': {e}")
    # Add other expert context loading logic here...
    return system_prompt, large_context_loaded


def _manage_chat_history(
    memory_file: str, user_request: str, ai_response: Optional[str] = None
) -> List[Dict]:
    """Manages reading and writing of chat history."""
    chat_history = []
    if memory_file and os.path.exists(memory_file):
        try:
            with open(memory_file, "r", encoding="utf-8") as f:
                content = f.read()
                if content:
                    chat_history = json.loads(content)
        except (json.JSONDecodeError, FileNotFoundError):
            print(
                f"Warning: Could not read or parse memory file {memory_file}. Starting fresh."
            )
            chat_history = []

    chat_history.append({"role": "user", "content": user_request})
    if ai_response:
        chat_history.append({"role": "assistant", "content": ai_response})

    if memory_file:
        with open(memory_file, "w", encoding="utf-8") as f:
            json.dump(chat_history, f, indent=2)

    return chat_history


def _execute_plan(ai_plan: str, user_request: str):
    """Handles the execution of the AI's plan, including user confirmation and feedback."""
    raw_commands = re.findall("```(?:bash|sh)\\n(.*?)\\n```", ai_plan, re.DOTALL)
    commands = [cmd.strip() for cmd in raw_commands]
    if not commands:
        print(
            "\nNo executable commands found in the AI's plan. The session will now end."
        )
        return

    print("\nThis plan contains executable commands.")
    if (
        input("Do you want to proceed with executing this plan? (yes/no): ")
        .lower()
        .strip()
        != "yes"
    ):
        print("Plan execution aborted by user.")
        handle_plan_feedback(user_request, ai_plan)
        return

    executor = SafeExecutor(project_root=PROJECT_ROOT)
    execution_status = executor.run_interactive_plan(commands)

    if execution_status == "aborted":
        handle_plan_feedback(user_request, ai_plan)
    elif execution_status == "error":
        print(
            "The plan was halted due to an error. No feedback will be collected at this time."
        )
    elif execution_status == "completed":
        print("✅ Plan completed successfully. Saving to knowledge base.")
        save_successful_interaction(user_prompt=user_request, ai_solution=ai_plan)

    executor.cleanup()
    print("\n--- Plan Execution Finished ---")


def _execute_ai_task(user_request: str, user: Optional[BankAccount] = None):
    """Core logic to process a single request with an AI expert."""
    try:
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        expert_name, reason, system_prompt, memory_file = _get_ai_expert(
            user_request, client, user
        )

        print(
            f"\n--- 🧠 AI Routing Decision ---\nExpert/Strategy: {expert_name}\nReason: {reason}\n--------------------------"
        )

        system_prompt, large_context_loaded = _load_context_for_expert(
            expert_name, user_request, system_prompt
        )

        chat_history = _manage_chat_history(memory_file, user_request)

        history_length = 1 if large_context_loaded else 10
        messages = [{"role": "system", "content": system_prompt}] + chat_history[
            -history_length:
        ]

        print("AI is thinking about a plan...")
        completion = client.chat.completions.create(
            model="llama3-70b-8192", messages=messages, temperature=0.1
        )
        ai_plan_response = completion.choices[0].message.content

        _manage_chat_history(memory_file, user_request, ai_plan_response)

        print("\n--- AI Plan ---\n" + ai_plan_response + "\n-----------------")

        _execute_plan(ai_plan_response, user_request)

    except KeyboardInterrupt:
        print("\nAI Assistant session terminated by user.")
    except Exception as e:
        logging.error(f"An error occurred in the AI Assistant: {e}", exc_info=True)
        print("Ein unerwarteter Fehler ist aufgetreten. Die Sitzung wird beendet.")


# --- Other functions remain the same ---
def _add_knowledge_interactive():
    # ... (implementation unchanged)
    pass


def run_dev_tools_menu(banking_system_instance, user: Optional[BankAccount] = None):
    # ... (implementation unchanged)
    pass


def handle_plan_feedback(user_request: str, ai_plan: str):
    # ... (implementation unchanged)
    pass


def show_secret_log():
    # ... (implementation unchanged)
    pass


def create_test_transaction(banking_system_instance):
    # ... (implementation unchanged)
    pass


def _run_interactive_ai_developer_assistant(user: Optional[BankAccount] = None):
    # ... (implementation unchanged)
    pass


def _get_memory_file_for_expert(expert_name: str) -> str:
    # ... (implementation unchanged)
    pass


if __name__ == "__main__":
    print(
        "Developer Tools module loaded and experts enhanced. To use the tools, import and call `run_dev_tools_menu` from another script."
    )
