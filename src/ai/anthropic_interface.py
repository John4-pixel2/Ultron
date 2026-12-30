"""
Module for Anthropic Interface

This module provides a client to interact with the Anthropic (Claude) API.
It mirrors the structure of the Grok interface for easy swapping.
"""

import json
import os
import re
from pathlib import Path
from typing import Any, Dict, Optional

try:
    from anthropic import Anthropic, APIStatusError, RateLimitError
except ImportError:
    Anthropic = None
    RateLimitError = None
    APIStatusError = None


class AnthropicAPIClient:
    """A client to interact with the Anthropic API."""

    def __init__(self, model: str = "claude-3-haiku-20240307"):
        if not Anthropic:
            raise ImportError(
                "Anthropic SDK not installed. Please run 'pip install anthropic'."
            )
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set.")
        self.client = Anthropic(api_key=api_key)
        self.model = model

    def query(
        self, system_prompt: str, user_prompt: str, temperature: float = 0.1
    ) -> Dict[str, Any]:
        """Sends a prompt to Anthropic and returns the parsed JSON response."""
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                temperature=temperature,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            response_content = message.content[0].text
            json_match = re.search("\\{.*\\}", response_content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))
            raise json.JSONDecodeError(
                "No valid JSON object found in the Anthropic response.",
                response_content,
                0,
            )
        except APIStatusError as e:
            try:
                error_details = e.response.json().get("error", {})
                message = error_details.get(
                    "message", "An unknown API status error occurred."
                )
            except:
                message = str(e.message)
            return {
                "error": f"Anthropic API Error: {message}",
                "status_code": e.status_code,
            }
        except Exception as e:
            return {
                "error": f"An unexpected error occurred: {e}",
                "raw_response": str(e),
            }


if __name__ == "__main__":
    print("--- Running AnthropicAPIClient Test ---")
    from dotenv import load_dotenv

    project_root = Path(__file__).parent.parent.parent
    dotenv_path = project_root / ".env"
    if dotenv_path.exists():
        load_dotenv(dotenv_path=dotenv_path)
        print(f"Loaded .env file from: {dotenv_path}")
    else:
        print(
            "Warning: .env file not found. ANTHROPIC_API_KEY must be set in the environment."
        )
    try:
        anthropic_client = AnthropicAPIClient(model="claude-3-haiku-20240307")
        print(f"✅ Anthropic client initialized for model: {anthropic_client.model}")
        TEST_SYSTEM_PROMPT = (
            "You are a helpful assistant. Respond with a simple JSON object."
        )
        TEST_USER_PROMPT = "What is the capital of Germany? Respond with a JSON object like {'capital': '...'}"
        print("\nQuerying the Anthropic API...")
        response = anthropic_client.query(test_system_prompt, test_user_prompt)
        print("\n--- API Response ---")
        print(json.dumps(response, indent=2))
        if "error" in response:
            print("\n🔴 Test FAILED. An error occurred.")
        else:
            print("\n✅ Test PASSED. Received a valid response.")
    except (ImportError, ValueError) as e:
        print(f"\n🔴 Test FAILED during setup: {e}")
    except Exception as e:
        print(f"\n🔴 An unexpected error occurred during the test: {e}")
