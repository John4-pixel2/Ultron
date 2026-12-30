"""
Design Reviewer Agent

This agent is responsible for reviewing implementation plans created by the
Architect to ensure they adhere to the AQUAL methodology before they are
sent to the Developer for implementation.
"""
from typing import Any, Dict, List

from src.ai.base_llm_client import BaseLLMClient
from src.ai.task import Task
from src.utils.agent_log import log


class DesignReviewerAgent:
    """An agent that reviews architectural plans for quality and adherence to standards."""

    def __init__(self, client: BaseLLMClient):
        self.client = client
        self.system_prompt = "You are a world-class principal software architect and a strict proponent of the AQUAL methodology. Your task is to review a proposed implementation plan. The plan is a list of tasks. Critically evaluate if the plan is logical, efficient, and adheres to AQUAL principles. Respond in JSON format with a single key 'approved' (boolean) and an optional 'feedback' (string) key if not approved."

    def review_plan(self, plan: List[Task]) -> Dict[str, Any]:
        """
        Reviews a plan and returns a dictionary with approval status and feedback.
        """
        plan_description = '\n'.join([f'- {task.description}' for task in plan])
        user_prompt = f'Please review the following implementation plan:\n\n{plan_description}'
        log('DesignReviewer', f'Reviewing plan with {len(plan)} tasks...')
        response = self.client.get_json_response(self.system_prompt, user_prompt)
        if response.get('success'):
            review_result = response.get('content', {})
            log('DesignReviewer', f'Review complete. Approval status: {review_result.get('approved')}')
            return review_result
        else:
            log('DesignReviewer', f'Failed to get a valid review from the LLM: {response.get('error')}', level='error')
            return {'approved': False, 'feedback': 'Failed to get a valid review from the LLM.'}
