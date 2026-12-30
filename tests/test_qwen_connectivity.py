import json
import os
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.config.config_loader import load_secrets_into_environment

load_secrets_into_environment()
from src.ai.qwen_interface import QwenAPIClient


@pytest.mark.skip(reason="Live API test — requires valid QWEN_API_KEY; run manually, not in CI")
def test_qwen_api():
    """
    A simple test to check connectivity and authentication with the Qwen API.
    """
    print('\n--- Running Qwen API Connectivity Test ---')
    if not os.getenv('QWEN_API_KEY') or os.getenv('QWEN_API_KEY') == 'your-qwen-api-key-here':
        print('🔴 ERROR: QWEN_API_KEY not found or using placeholder value.')
        print('   Please set a real QWEN_API_KEY environment variable.')
        pytest.skip('QWEN_API_KEY not configured - skipping test')
    try:
        api_key = os.getenv('QWEN_API_KEY')
        qwen_client = QwenAPIClient(api_key=api_key, model='qwen-turbo')
        print(f'✅ Qwen client initialized for model: {qwen_client.model}')
        test_system_prompt = 'You are a helpful assistant. Respond with a simple JSON object.'
        test_user_prompt = "What is the capital of France? Respond with a JSON object like {'capital': '...'}"
        print('\nQuerying the Qwen (Dashscope) API...')
        response = qwen_client.get_json_response(test_system_prompt, test_user_prompt)
        print('\n--- API Response ---')
        print(json.dumps(response, indent=2))
        if 'error' in response:
            print('\n🔴 Test FAILED. An error occurred.')
            assert 'error' not in response, f'API returned an error: {response['error']}'
        else:
            print('\n✅ Test PASSED. Received a valid response.')
            assert 'capital' in response, "The key 'capital' was not in the response."
    except (ImportError, ValueError) as e:
        print(f'\n🔴 Test FAILED during setup: {e}')
        assert False, f'Test setup failed: {e}'
    except Exception as e:
        print(f'\n🔴 An unexpected error occurred during the test: {e}')
        assert False, f'An unexpected error occurred: {e}'
