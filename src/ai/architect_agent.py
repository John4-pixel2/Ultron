"""
Architect Agent

This agent is responsible for creating high-level, strategic refactoring plans
based on the goals defined in the evolution_roadmap.json. It breaks down
a large objective into a series of concrete, actionable tasks for the
Developer agent.
"""
from typing import Any, Dict, List, Tuple

from src.ai.base_client import BaseAPIClient
from src.ai.task import Task
from src.utils.agent_log import log


class ArchitectAgent:
    """An agent that creates high-level implementation plans."""

    def __init__(self, client: BaseAPIClient):
        self.client = client
        self.system_prompt = 'You are a world-class \'Principal Software Architect\'. Your task is to take a high-level objective and break it down into a logical, sequential list of smaller, concrete tasks for a developer to implement. Each task must be a clear instruction that can be executed on a single file. Your response MUST be a single JSON object containing a single key \'plan\', which is a list of task objects. Each task object must have two keys: \'file_path\' (the relative path to the file to be modified) and \'instruction\' (the specific change to be made). Example: {"plan": [{"file_path": "src/utils/file_utils.py", "instruction": "Add a new function `read_json_file` that handles JSON parsing and error handling."}]}'

    def create_refactoring_plan(self, tasks: List[Task]) -> List[Task]:
        """
        Creates a refactoring plan based on a list of high-level tasks.
        """
        objective = '\n'.join([f'- {task.description}' for task in tasks])
        user_prompt = f'Based on the following high-level objective, create a detailed implementation plan:\n\n{objective}'
        log('Architect', 'Creating a new refactoring plan...')
        response = self.client.get_json_response(self.system_prompt, user_prompt)
        if response.get('success'):
            plan_data = response.get('content', {}).get('plan', [])
            plan_tasks = [Task(description=item['instruction'], context={'file_path': item['file_path']}) for item in plan_data]
            log('Architect', f'Successfully created a plan with {len(plan_tasks)} steps.')
            return plan_tasks
        else:
            log('Architect', f'Failed to create a plan: {response.get('error')}', level='error')
            return []

    def create_strategic_plan(self, mission_prompt: str) -> Tuple[bool, Dict[str, Any]]:
        """
        Uses the AI client to generate a high-level strategic plan based on a mission.

        Args:
            mission_prompt: The full prompt describing the mission and expected output format.

        Returns:
            A tuple (success, content), where content is the structured plan
            or an error dictionary.
        """
        try:
            response = self.client.get_json_response(system_prompt=mission_prompt, user_prompt='Generate the strategic plan based on the mission defined in the system prompt.')
            if response and response.get('success'):
                return (True, response.get('content'))
            error_details = response.get('error', 'Unknown error from client') if response else 'Client returned None'
            return (False, {'error': f'ArchitectAgent failed to get plan from client: {error_details}'})
        except Exception as e:
            return (False, {'error': f'An unexpected error occurred in ArchitectAgent: {e}'})
