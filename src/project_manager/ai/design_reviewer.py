"""
Design Reviewer Module for Projektmanager Mastermind.

This module provides AI-powered code review functionality to ensure code quality
and adherence to architectural principles.
"""

from typing import Any, Dict

from pydantic import BaseModel, Field

from .base_client import BaseAPIClient


class ReviewResult(BaseModel):
    """Defines the structured response for a design review."""

    approved: bool = Field(..., description="Whether the change is approved or not.")
    score: int = Field(
        ..., ge=0, le=10, description="A score from 0 to 10 for the change."
    )
    reasoning: str = Field(..., description="A clear explanation for the decision.")


class DesignReviewer:
    """A sub-agent that performs automated code design reviews."""

    def __init__(self, client: BaseAPIClient):
        """
        Initialize the DesignReviewer with an AI client.

        Args:
            client: An instance of a class that implements BaseAPIClient.
        """
        self.client = client

    def review_code(
        self, file_path: str, original_code: str, proposed_change: str
    ) -> Dict[str, Any]:
        """
        Analyze a proposed code change for architectural and design consistency.

        Args:
            file_path: Path to the file being modified.
            original_code: The original code before changes.
            proposed_change: The proposed code changes.

        Returns:
            Dict[str, Any]: A dictionary containing the review results.
        """
        system_prompt = 'You are a "Principal Software Architect" and your only task is to review a proposed code change. You are extremely strict about code quality, consistency, and project structure.\n\n**Architectural Principles for this Project:**\n1.  **Single Responsibility:** Each module should have one clear purpose.\n2.  **Directory Structure:**\n    - `src/core`: Core business logic (e.g., `BankingSystem`).\n    - `src/accounts`: Account-related data structures (`BankAccount`).\n    - `src/ai`: All AI agent logic.\n    - `src/app_utils`: Reusable utilities, especially for i18n. There must be ONLY ONE `app_utils` directory inside `src`.\n    - `tools`: Standalone developer command-line scripts.\n3.  **Clarity & Readability:** Code must be well-documented with docstrings.\n4.  **No Redundancy:** Do not duplicate functionality that already exists elsewhere.\n\n**Your Task:**\nAnalyze the proposed change for the given file. Based on the principles above, decide if the change should be approved. Your response MUST be a single JSON object with three keys:\n- `approved`: A boolean (`true` or `false`).\n- `score`: An integer score from 0 (terrible) to 10 (perfect).\n- `reasoning`: A brief, clear explanation for your decision. If you reject the change, explain exactly which principle it violates.\n\nExample Rejection: `{"approved": false, "reasoning": "The proposed change adds currency conversion logic to `main.py`. This violates the Single Responsibility Principle, as this logic belongs in `src/features/currency_converter.py`."}`'
        user_prompt = f"Please review the following proposed change for the file `{file_path}`.\n\n**Original Code Snippet (first 1000 characters):**\n```python\n{original_code[:1000]}...\n```\n\n**Proposed New Code:**\n```python\n{proposed_change}\n```\n\nIs this change approved based on the architectural principles?\n"
        if not self.client or not self.client.is_available():
            return {
                "approved": False,
                "score": 0,
                "reasoning": "Review failed: The configured AI client is not available.",
            }
        try:
            response = self.client.get_json_response(system_prompt, user_prompt)
            if not response.get("success"):
                error_detail = response.get("error", "Unknown API error")
                return {
                    "approved": False,
                    "score": 0,
                    "reasoning": f"Review failed due to an API error: {error_detail}",
                }
            json_content = response.get("content", {})
            review = ReviewResult.model_validate(json_content)
            return review.model_dump()
        except Exception as e:
            return {
                "approved": False,
                "score": 0,
                "reasoning": f"Review failed due to a validation or unexpected error: {e}",
            }
