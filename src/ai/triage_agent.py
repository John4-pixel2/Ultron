"""
Module for the TriageAgent, a specialized agent responsible for analyzing
a list of Pylint issues and creating a prioritized, actionable refactoring plan
using a list of available AI clients.
"""

import json
import logging
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, ValidationError
from src.ai.code_mapper import CodeMapper
from src.ai.contextual_retriever_agent import ContextualRetrieverAgent


class RefactoringStep(BaseModel):
    """Defines the structure for a single step in the refactoring plan."""

    file_path: str = Field(
        ..., description="The relative path to the file that needs to be fixed."
    )
    instruction: str = Field(
        ..., description="A clear, one-sentence instruction for the developer AI."
    )


class RefactoringPlan(BaseModel):
    """Defines the structure of the final refactoring plan from the AI."""

    fix_plan: List[RefactoringStep]


class TriageAgent:
    """A specialized agent for creating refactoring plans from linting data, with client failover."""

    def __init__(
        self,
        clients: List[Any],
        retriever: ContextualRetrieverAgent,
        mapper: CodeMapper,
        supabase_agent=None,
    ):
        """Initializes the agent with a list of AI clients to try in order."""
        if not clients:
            raise ValueError(
                "TriageAgent must be initialized with at least one AI client."
            )
        self.clients = clients
        self.retriever = retriever
        self.mapper = mapper
        self.supabase_agent = supabase_agent
        if self.supabase_agent and hasattr(self.supabase_agent, "log_agent_activity"):
            self.supabase_agent.log_agent_activity(
                agent_type="TriageAgent",
                activity="initialization",
                metadata={
                    "clients_available": len(clients),
                    "retriever_available": retriever is not None,
                    "mapper_available": mapper is not None,
                },
            )

    def create_refactoring_plan(
        self, failed_candidates: Dict
    ) -> Optional[List[RefactoringStep]]:
        """
        Analyzes Pylint failures and creates a structured refactoring plan.
        It attempts to use a list of clients sequentially until one succeeds.
        Logs the analysis to Supabase if available.
        """
        if self.supabase_agent and hasattr(self.supabase_agent, "log_agent_activity"):
            self.supabase_agent.log_agent_activity(
                agent_type="TriageAgent",
                activity="refactoring_plan_started",
                metadata={
                    "files_with_issues": len(failed_candidates),
                    "total_issues": sum(
                        (len(issues) for issues in failed_candidates.values())
                    ),
                },
            )
        system_prompt = 'You are a "Triage Architect" AI. Your ONLY task is to analyze a JSON object of Pylint issues and create a prioritized refactoring plan.\n\n**Your Directives:**\n1.  **Analyze Urgency:** Prioritize issues that affect runtime behavior (e.g., `undefined-variable`) over style issues (e.g., `missing-docstring`).\n2.  **Group by File:** Group instructions for the same file together if logical.\n3.  **Create Actionable Instructions:** For each issue, create a clear, one-sentence instruction for another AI to execute.\n4.  **Limit the Plan:** To ensure focus, create a plan with a maximum of 5 steps for the most critical issues.\n\n**CRITICAL RESPONSE FORMAT:**\nYour response MUST be a single JSON object with one key: \'fix_plan\'. The value of \'fix_plan\' must be a list of dictionaries. Each dictionary must have \'file_path\' and \'instruction\' keys. If there are no actionable issues, return an empty list.\n\nExample Output:\n{\n  "fix_plan": [\n    {"file_path": "src/core/main.py", "instruction": "Fix the \'undefined-variable\' error for \'user_id\' on line 42 by initializing it earlier."},\n    {"file_path": "src/utils/helpers.py", "instruction": "Add a module-level docstring to the file to fix the \'missing-module-docstring\' issue."}\n  ]\n}\n'
        if not failed_candidates:
            return []
        sorted_files = sorted(failed_candidates.items(), key=lambda item: len(item[1]))
        target_files_for_plan = dict(sorted_files[:3])
        logging.info(
            f"--- 🤔 TriageAgent: Prioritizing {len(target_files_for_plan)} files with the fewest issues for this cycle. ---"
        )
        for file, issues in target_files_for_plan.items():
            logging.info(f"  - Target: {file} ({len(issues)} issues)")
        issues_for_prompt = json.dumps(target_files_for_plan, indent=2)
        user_prompt = f"Here is a prioritized list of Pylint issues... Please create a refactoring plan:\n\n{issues_for_prompt}"
        for i, client in enumerate(self.clients):
            if not hasattr(client, "is_available") or not client.is_available():
                logging.warning(
                    f"TriageAgent: Client {i + 1} ({type(client).__name__}) is not available. Skipping."
                )
                continue
            logging.info(
                f"TriageAgent: Attempting to create plan with client {i + 1} ({type(client).__name__})..."
            )
            response = None
            try:
                response = client.get_json_response(system_prompt, user_prompt)
                if not response.get("success"):
                    logging.warning(
                        f"TriageAgent: Client {i + 1} failed. Response: {response}"
                    )
                    continue
                plan_data = response.get("content")
                if not plan_data:
                    logging.warning(
                        f"TriageAgent: Client {i + 1} returned a successful response but with no content."
                    )
                    continue
                plan = RefactoringPlan.model_validate(plan_data)
                logging.info(
                    f"✅ TriageAgent successfully created a plan using client {i + 1}."
                )
                return plan.fix_plan
            except ValidationError as e:
                logging.error(
                    f"TriageAgent failed to validate the AI's plan from client {i + 1}. Error: {e}. Response: {response.get('content')}"
                )
                continue
            except Exception as e:
                logging.error(
                    f"An unexpected error occurred with client {i + 1} in TriageAgent: {e}"
                )
                continue
        logging.error(
            "🔴 TriageAgent: All configured AI clients failed to generate a plan."
        )
        return None

    def break_down_strategic_task(
        self, strategic_plan: Dict[str, Any]
    ) -> List[Dict[str, str]]:
        """
        Takes a high-level strategic plan and breaks it down into concrete,
        step-by-step instructions for the DeveloperAI, using client failover.
        """
        system_prompt = 'You are a world-class \'Principal Software Architect\'. Your task is to take a high-level objective and break it down into a logical, sequential list of smaller, concrete tasks for a developer to implement. Each task must be a clear instruction that can be executed on a single file.\n\n**CRITICAL RESPONSE FORMAT:**\nYour response MUST be a single JSON object with one key: \'plan\'. The value of \'plan\' must be a list of dictionaries. Each dictionary must have \'file_path\' (the relative path to the file to be modified) and \'instruction\' (the specific change to be made).\n\nExample Output:\n{\n  "plan": [\n    {"file_path": "src/utils/file_utils.py", "instruction": "Add a new function `read_json_file` that handles JSON parsing and error handling."},\n    {"file_path": "src/main.py", "instruction": "Refactor the main function to use the new `read_json_file` utility."}\n  ]\n}\n'
        objective = "\n".join(
            [f"- {task}" for task in strategic_plan.get("task_plan", [])]
        )
        user_prompt = f"Based on the following high-level objectives, create a detailed implementation plan:\n\n{objective}"
        logging.info(
            "--- 🤔 TriageAgent: Breaking down strategic plan into concrete steps... ---"
        )
        for i, client in enumerate(self.clients):
            if not hasattr(client, "is_available") or not client.is_available():
                logging.warning(
                    f"TriageAgent: Client {i + 1} ({type(client).__name__}) is not available. Skipping."
                )
                continue
            logging.info(
                f"TriageAgent: Attempting with client {i + 1} ({type(client).__name__})..."
            )
            try:
                response = client.get_json_response(system_prompt, user_prompt)
                if response and response.get("success"):
                    plan_data = response.get("content", {}).get("plan", [])
                    for step in plan_data:
                        step["description"] = step.get("instruction", "No description")
                    if self.supabase_agent and hasattr(
                        self.supabase_agent, "log_agent_activity"
                    ):
                        self.supabase_agent.log_agent_activity(
                            agent_type="TriageAgent",
                            activity="refactoring_plan_created",
                            metadata={
                                "plan_steps": len(plan_data),
                                "client_used": client.__class__.__name__,
                                "client_index": i,
                            },
                        )
                    logging.info(
                        f"✅ TriageAgent successfully created a detailed plan with {len(plan_data)} steps."
                    )
                    return plan_data
                else:
                    error_msg = f"Client {i + 1} failed. Response: {response}"
                    logging.warning(f"TriageAgent: {error_msg}")
                    if self.supabase_agent and hasattr(
                        self.supabase_agent, "log_agent_activity"
                    ):
                        self.supabase_agent.log_agent_activity(
                            agent_type="TriageAgent",
                            activity="refactoring_plan_failed",
                            metadata={
                                "error": str(error_msg)[:500],
                                "client_used": client.__class__.__name__,
                                "client_index": i,
                            },
                        )
            except Exception as e:
                logging.error(
                    f"An unexpected error occurred with client {i + 1} in TriageAgent: {e}"
                )
        logging.error(
            "🔴 TriageAgent: All configured AI clients failed to generate a detailed plan."
        )
        return []
