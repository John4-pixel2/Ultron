"""
Qwen API Client

This module provides a standardized interface for interacting with the Qwen
large language models. It conforms to the BaseLLMClient interface.
"""
import json
import os
import random
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import backoff
import dashscope
from dashscope import Generation
from dashscope.api_entities.dashscope_response import GenerationResponse

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.base_llm_client import BaseLLMClient
from src.utils.agent_log import log

DEFAULT_MODEL = 'qwen-max'
DEFAULT_TEMPERATURE = 0.7
DEFAULT_MAX_TOKENS = 2000
DEFAULT_TOP_P = 0.8
DEFAULT_TIMEOUT = 30
MAX_RETRIES = 3
RETRY_DELAY = 1

class QwenAPIClient(BaseLLMClient):
    """A client for interacting with the Qwen API."""
    SUPPORTS_SIMULATION = True

    def __init__(self, model: str=DEFAULT_MODEL, env: str=None, **kwargs):
        """
        Initializes the QwenAPIClient with the specified model and environment.

        Args:
            model: The model to use for API calls. Defaults to 'qwen-max'.
            env: The environment to use (e.g., 'development', 'production').
                 If None, uses ENV environment variable or defaults to 'development'.
            **kwargs: Additional configuration parameters:
                - api_key: Optional API key (defaults to QWEN_API_KEY env var)
                - timeout: Request timeout in seconds (default: 30)
                - max_retries: Maximum number of retry attempts (default: 3)
                - temperature: Sampling temperature (default: 0.7)
                - max_tokens: Maximum number of tokens to generate (default: 2000)
        """
        super().__init__(client_name='Qwen', model=model)
        self.env = env or os.getenv('ENV', 'development')
        env_file = f'.env.{self.env}'
        if os.path.exists(env_file):
            from dotenv import load_dotenv
            load_dotenv(env_file)
        self.api_key = kwargs.get('api_key') or os.environ.get('QWEN_API_KEY') or os.environ.get('OLD_QWEN_API') or ''
        self.timeout = float(kwargs.get('timeout', DEFAULT_TIMEOUT))
        self.max_retries = int(kwargs.get('max_retries', MAX_RETRIES))
        self.temperature = float(kwargs.get('temperature', DEFAULT_TEMPERATURE))
        self.max_tokens = int(kwargs.get('max_tokens', DEFAULT_MAX_TOKENS))
        self.top_p = float(kwargs.get('top_p', DEFAULT_TOP_P))
        self.simulation_mode = kwargs.get('simulation_mode', not bool(self.api_key))
        mode = 'simulation' if self.simulation_mode else 'production'
        log(self.client_name, f"Initializing Qwen client in {mode} mode with model '{self.model}'", level='info')
        if self.api_key and (not self.simulation_mode):
            try:
                dashscope.api_key = self.api_key
                self.client = Generation()
                try:
                    test_response = dashscope.Generation.call(model=self.model, messages=[{'role': 'user', 'content': 'Hello'}], max_tokens=5, timeout=self.timeout)
                    if test_response.status_code != 200:
                        error_msg = f'API test failed with status {test_response.status_code}'
                        if hasattr(test_response, 'message'):
                            error_msg += f': {test_response.message}'
                        if test_response.status_code == 401:
                            error_msg += '\nPlease check if your Qwen API key is valid and has the correct permissions.'
                        raise Exception(error_msg)
                    log(self.client_name, f"✅ Successfully connected to Qwen API with model '{self.model}'", level='success')
                    self.simulation_mode = False
                except Exception as e:
                    log(self.client_name, f'⚠️  Failed to connect to Qwen API: {str(e)}', level='warning')
                    log(self.client_name, 'Falling back to simulation mode. Some features may be limited.', level='warning')
                    self.simulation_mode = True
            except Exception as e:
                self.client = None
                log(self.client_name, f'Failed to initialize Qwen client: {str(e)}. Falling back to simulation mode.', level='warning')
                self.simulation_mode = True
        else:
            self.client = None
            if not self.simulation_mode:
                log(self.client_name, 'No valid API key provided. Running in simulation mode.', level='warning')
                self.simulation_mode = True
        if self.simulation_mode:
            log(self.client_name, f"Running in simulation mode with model '{self.model}' in '{self.env}' environment")

    def is_available(self) -> bool:
        """
        Checks if the Qwen client is available.
        In simulation mode, it's always available.
        """
        if self.simulation_mode:
            return True
        if not self.api_key:
            log(self.client_name, 'API key is not set. Please set the QWEN_API_KEY environment variable.', level='warning')
            return False
        if not hasattr(self, 'client') or self.client is None:
            log(self.client_name, 'Client is not properly initialized.', level='warning')
            return False
        try:
            response = self.check_model_availability()
            return response.get('available', False)
        except Exception as e:
            log(self.client_name, f'Error checking model availability: {str(e)}', level='error')
            return False

    def check_model_availability(self) -> Dict[str, Any]:
        """
        Checks if the model is available and the client can make API calls.

        Returns:
            Dict containing availability status and additional information
        """
        if getattr(self, 'simulation_mode', False):
            return {'status': 'simulation', 'model': self.model, 'available': True, 'reason': 'Running in simulation mode', 'simulated': True}
        if not self.api_key:
            return {'status': 'error', 'model': self.model, 'available': False, 'reason': 'No API key provided. Please set the QWEN_API_KEY environment variable.', 'error': 'missing_api_key'}
        if not self.is_available():
            return {'status': 'error', 'model': self.model, 'available': False, 'reason': 'Client not properly initialized. Please check your API key and internet connection.'}
        try:
            response = self._call_api('You are a helpful assistant.', 'Hello, are you available?')
            if response.get('success', False):
                return {'status': 'success', 'model': self.model, 'available': True, 'reason': 'API is responsive and model is available.'}
            else:
                return {'status': 'error', 'model': self.model, 'available': False, 'reason': response.get('error', 'Unknown error')}
        except Exception as e:
            error_msg = str(e)
            if '401' in error_msg or 'Unauthorized' in error_msg:
                reason = 'Invalid API key. Please check your Qwen API key.'
            else:
                reason = f'Connection error: {error_msg}'
            return {'status': 'error', 'model': self.model, 'available': False, 'reason': reason}

    def _format_messages(self, system_prompt: str, user_prompt: str) -> List[Dict[str, str]]:
        """Format messages for the Qwen API."""
        return [{'role': 'system', 'content': system_prompt}, {'role': 'user', 'content': user_prompt}]

    def _execute_chat_completion(self, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        """
        Execute a chat completion request to the Qwen API.

        Args:
            messages: List of message dictionaries with 'role' and 'content' keys
            **kwargs: Additional parameters for the API call

        Returns:
            Dictionary containing the API response
        """
        if self.simulation_mode:
            return {'success': True, 'response': {'choices': [{'message': {'content': 'This is a simulated response from Qwen in simulation mode.', 'role': 'assistant'}}]}, 'simulated': True}
        try:
            response = dashscope.Generation.call(model=self.model, messages=messages, temperature=kwargs.get('temperature', self.temperature), max_tokens=kwargs.get('max_tokens', self.max_tokens), top_p=kwargs.get('top_p', self.top_p), timeout=self.timeout)
            if response.status_code == 200:
                return {'success': True, 'response': response}
            else:
                return {'success': False, 'error': f'API request failed with status {response.status_code}: {response.message}'}
        except Exception as e:
            return {'success': False, 'error': f'API request failed: {str(e)}'}

    @backoff.on_exception(backoff.expo, (Exception,), max_tries=MAX_RETRIES, jitter=backoff.full_jitter, max_time=60)
    def _simulate_api_call(self, system_prompt: str, user_prompt: str, **kwargs) -> Dict[str, Any]:
        """Simulate an API call for testing purposes."""
        import random
        response_text = f'This is a simulated response from {self.model}. You are in simulation mode.'
        simulated_response = {'success': True, 'content': f'This is a simulated response from Qwen. You asked: {user_prompt}', 'model': self.model, 'usage': {'prompt_tokens': len(system_prompt + user_prompt) // 4, 'completion_tokens': 50, 'total_tokens': len(system_prompt + user_prompt) // 4 + 50}, 'simulated': True}
        log(self.client_name, f'Simulated response generated for prompt: {user_prompt[:50]}...', level='debug')
        return simulated_response

    def _call_api(self, system_prompt: str, user_prompt: str, **kwargs) -> Dict[str, Any]:
        """
        Makes an API call to the Qwen model with retry logic.

        Args:
            system_prompt: The system prompt
            user_prompt: The user's input prompt
            **kwargs: Additional parameters for the API call

        Returns:
            Dict containing the API response or error information
        """
        if self.simulation_mode:
            log(self.client_name, 'Using simulation mode for API call', level='debug')
            return self._simulate_api_call(system_prompt, user_prompt, **kwargs)
        try:
            messages = self._format_messages(system_prompt, user_prompt)
            params = {'model': self.model, 'messages': messages, 'temperature': min(max(float(kwargs.get('temperature', self.temperature)), 0.1), 1.0), 'max_tokens': min(int(kwargs.get('max_tokens', self.max_tokens)), 4000), 'top_p': min(max(float(kwargs.get('top_p', self.top_p)), 0.1), 1.0), 'timeout': int(kwargs.get('timeout', self.timeout))}
            response = Generation.call(**params)
            if response.status_code == 200:
                if hasattr(response, 'output') and hasattr(response.output, 'text'):
                    response_text = response.output.text
                elif isinstance(response, dict) and 'response' in response:
                    response_text = response['response']
                else:
                    response_text = str(response)
                result = {'success': True, 'content': response_text, 'model': self.model, 'simulated': self.simulation_mode}
                if hasattr(response, 'usage'):
                    result['usage'] = {'prompt_tokens': getattr(response.usage, 'input_tokens', 0), 'completion_tokens': getattr(response.usage, 'output_tokens', 0), 'total_tokens': getattr(response.usage, 'total_tokens', 0)}
                return result
            else:
                error_msg = getattr(response, 'message', 'Unknown error')
                log(self.client_name, f'API error: {error_msg}', level='error')
                return {'success': False, 'error': f'API error: {error_msg}', 'status_code': getattr(response, 'status_code', 500), 'simulated': self.simulation_mode}
        except Exception as e:
            log(self.client_name, f'API call failed: {str(e)}. Falling back to simulation mode.', level='error')
            self.simulation_mode = True
            return self._simulate_api_call(system_prompt, user_prompt, **kwargs)

    def get_text_response(self, system_prompt: str, user_prompt: str, **kwargs) -> Dict[str, Any]:
        """
        Gets a text response from the Qwen model with proper error handling.

        Args:
            system_prompt: The system prompt that sets the behavior of the assistant.
            user_prompt: The user's input prompt.
            **kwargs: Additional parameters for the API call.

        Returns:
            A dictionary containing the response or error information.
        """
        if not system_prompt or not isinstance(system_prompt, str) or (not system_prompt.strip()):
            return {'success': False, 'error': 'System prompt cannot be empty'}
        if not user_prompt or not isinstance(user_prompt, str) or (not user_prompt.strip()):
            return {'success': False, 'error': 'User prompt cannot be empty'}
        if not self.is_available():
            return {'success': False, 'error': 'Client not available. Check your API key.'}
        try:
            response = self._call_api(system_prompt, user_prompt, **kwargs)
            if response.get('success'):
                log(self.client_name, f'Successfully got response from {self.model} (tokens: {response.get('usage', {}).get('total_tokens', 'N/A')})')
            else:
                log(self.client_name, f'API error: {response.get('error', 'Unknown error')}', level='error')
            return response
        except Exception as e:
            error_msg = f'Unexpected error: {str(e)}'
            log(self.client_name, error_msg, level='error')
            return {'success': False, 'error': error_msg}
        except Exception as e:
            error_msg = f'Error in get_text_response: {str(e)}'
            log(self.client_name, error_msg, level='error')
            return {'success': False, 'error': error_msg}

    def get_json_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """Gets a JSON response from the AI model. Placeholder."""
        log(self.client_name, 'get_json_response is not implemented for this client.')
        return {'success': False, 'error': 'Not Implemented'}

    def get_code_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """Gets a code generation response from the AI model. Placeholder."""
        log(self.client_name, 'get_code_response is not implemented for this client.')
        return {'success': False, 'error': 'Not Implemented'}
