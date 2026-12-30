import os
from pathlib import Path
from typing import Any, Dict, Optional

import openai
from dotenv import load_dotenv


class AIDeveloper:
    """AI-powered developer assistant for code generation and testing."""

    def __init__(self, api_key: Optional[str] = None):
        """Initialize the AI developer with an optional API key."""
        load_dotenv()
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "OpenAI API key is required. Please set OPENAI_API_KEY in your environment variables or pass it directly."
            )
        openai.api_key = self.api_key

    def generate_code(
        self, task: str, context: str = "", language: str = "python"
    ) -> str:
        """Generate code based on the given task and context."""
        prompt = f"You are an expert {language} developer. Generate clean, efficient, and well-documented code.\n\nTask: {task}\n\nContext:\n{context}\n\nPlease provide only the code, without any explanations or markdown formatting. The code should be production-ready and follow best practices.\n"
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert Python developer.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
                max_tokens=2000,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error generating code: {e}")
            raise

    def write_tests(self, code: str, test_framework: str = "pytest") -> str:
        """Generate test cases for the given code."""
        prompt = f"You are a test automation expert. Write comprehensive tests using {test_framework}.\n\nCode to test:\n{code}\n\nPlease provide only the test code, without any explanations or markdown formatting. The tests should be thorough and follow best practices.\n"
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": f"You are a test automation expert. Write comprehensive tests using {test_framework}.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.5,
                max_tokens=2000,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error generating tests: {e}")
            raise

    def refactor_code(self, code: str, requirements: str = "") -> str:
        """Refactor the given code to meet the specified requirements."""
        prompt = f"Refactor the following code to meet these requirements: {requirements}\n\nCode to refactor:\n{code}\n\nPlease provide only the refactored code, without any explanations or markdown formatting.\n"
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a code refactoring expert."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=2000,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error refactoring code: {e}")
            raise

    def fix_test(self, test_code: str, error_message: str) -> str:
        """Fix a failing test based on the error message."""
        prompt = f"Fix the following failing test. The error message is: {error_message}\n\nTest code:\n{test_code}\n\nPlease provide only the fixed test code, without any explanations or markdown formatting.\n"
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a test fixing expert."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=2000,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error fixing test: {e}")
            raise
