"""
A clean implementation of the Grok API client with simulation mode support.
"""
import json
import logging
import os
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

class GrokAPIClient:
    """A client for interacting with the Groq API with simulation mode support."""
    SUPPORTS_SIMULATION = True

    def __init__(self, model: str=None, api_key: Optional[str]=None, env: str=None, simulation_mode: bool=False):
        """Initialize the Grok API client.

        Args:
            model: The model to use for API calls.
            api_key: Optional API key. If not provided, will try to get from environment.
            env: Environment (e.g., 'development', 'production').
            simulation_mode: If True, runs in simulation mode without making real API calls.
        """
        self.model = model or 'openai/gpt-oss-120b'
        self.client_name = 'Groq'
        if simulation_mode:
            self._enable_simulation('Explicitly requested')
            return
        try:
            from groq import Groq
            self.api_key = api_key or os.getenv('GROQ_API_KEY')

            if not self.api_key:
                self._enable_simulation('No API key provided')
                return

            # Clean the key
            self.api_key = self.api_key.strip()
            # Remove trailing dot if present (common copy-paste error from logs)
            if self.api_key.endswith('.'):
                 # Only remove if it looks like a sentence end, but be careful.
                 # Actually, let's just strip whitespace for now.
                 # If the user pasted "gsk_... ." from a log, that's a user error we can't easily guess.
                 pass

            if not self.api_key.startswith('gsk_'):
                self._enable_simulation(f"Invalid key format. Expected 'gsk_', got '{self.api_key[:4]}...'")
                return
            self.client = Groq(api_key=self.api_key)
            try:
                self.client.models.list()
                self.simulation_mode = False
                logger.info(f'✅ Groq client initialized in REAL mode (model: {self.model})')
            except Exception as e:
                self._enable_simulation(f'API Validation failed: {str(e)}')
        except ImportError:
            self._enable_simulation('Groq package not found')
        except Exception as e:
            self._enable_simulation(f'Unexpected initialization error: {str(e)}')

    def _enable_simulation(self, reason: str):
        """Helper to safely enable simulation mode and log the reason."""
        self.simulation_mode = True
        self.client = None
        logger.warning(f'⚠️ Groq client falling back to SIMULATION mode. Reason: {reason}')

    def is_available(self) -> bool:
        """Check if the client is available for use."""
        if self.simulation_mode:
            return True
        return hasattr(self, 'client') and self.client is not None

    def get_text_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """Get a text response from the API."""
        if self.simulation_mode:
            print(f"🎭 [SIMULATION] Generating response for: {user_prompt[:50]}...")
            return {'success': True, 'content': f'[SIMULATION] Response to: {user_prompt}', 'model': self.model, 'simulated': True}

        if not hasattr(self, 'client') or not self.client:
            return {'success': False, 'error': 'Client not initialized', 'content': None}

        try:
            print(f"⏳ Sending request to Groq ({self.model})...")
            response = self.client.chat.completions.create(model=self.model, messages=[{'role': 'system', 'content': system_prompt}, {'role': 'user', 'content': user_prompt}])
            print("✅ Received response from Groq.")
            return {'success': True, 'content': response.choices[0].message.content, 'model': self.model, 'usage': getattr(response, 'usage', {})}
        except Exception as e:
            print(f"❌ Groq API Error: {e}")
            return {'success': False, 'error': str(e), 'content': None}

    def get_json_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """Get a JSON response from the API."""
        if self.simulation_mode:
            print(f"🎭 [SIMULATION] Generating JSON response for: {user_prompt[:50]}...")
            # Return a valid dummy JSON for simulation
            mock_json = {
                "architecture_decisions": ["Simulated Decision 1", "Simulated Decision 2"],
                "technical_specifications": {"simulated_key": "simulated_value"},
                "plan": [{"file_path": "simulated.py", "instruction": "Simulated instruction"}],
                "Key Concepts": ["Simulated Concept"],
                "skills": ["Simulated Skill"],
                "tools": ["Simulated Tool"]
            }
            return {'success': True, 'content': mock_json, 'model': self.model, 'simulated': True}

        # Append instruction to force JSON
        user_prompt += "\n\nIMPORTANT: Return ONLY valid JSON."

        # Use get_text_response to handle the API call and logging
        response = self.get_text_response(system_prompt, user_prompt)

        if not response['success']:
            return response

        content = response['content']
        try:
            # Try to parse JSON
            # Handle markdown code blocks if present
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()

            json_content = json.loads(content)
            return {'success': True, 'content': json_content, 'model': self.model}
        except json.JSONDecodeError as e:
            print(f"❌ Failed to parse JSON from Groq response: {e}")
            return {'success': False, 'error': f"JSON Parse Error: {e}", 'raw_content': content}

    def _execute_chat_completion(self, api_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Internal method to execute a chat completion request.
        This is used by the share_with_ai.py tool.
        """
        if self.simulation_mode:
            last_msg = api_params.get("messages", [{}])[-1].get("content", "")[:20]
            return {'success': True, 'content': {'content': f'[SIMULATION] Response to: {last_msg}...', 'role': 'assistant'}, 'simulated': True}
        if not hasattr(self, 'client') or not self.client:
            return {'success': False, 'error': 'Client not initialized'}
        try:
            print(f"⏳ Sending chat completion request to Groq ({self.model})...")
            messages = api_params.get('messages', [])
            tools = api_params.get('tools')
            tool_choice = api_params.get('tool_choice')
            kwargs = {'model': self.model, 'messages': messages, 'max_tokens': 1024, 'temperature': 0.7}
            if tools:
                kwargs['tools'] = tools
                kwargs['tool_choice'] = tool_choice
            response = self.client.chat.completions.create(**kwargs)
            print("✅ Received chat completion response from Groq.")
            message = response.choices[0].message
            content_obj = {'content': message.content, 'role': message.role, 'tool_calls': message.tool_calls if hasattr(message, 'tool_calls') else None}
            return {'success': True, 'content': content_obj}
        except Exception as e:
            print(f"❌ Groq API Error in chat completion: {e}")
            logger.error(f'Error in _execute_chat_completion: {e}', exc_info=True)
            return {'success': False, 'error': str(e)}
