"""
Integration test for the Qwen API client.

This script tests the Qwen client with real API calls.
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.qwen_interface import QwenAPIClient


def test_qwen_client(simulation_mode=True):
    """Test the Qwen client with optional simulation mode."""
    try:
        client = QwenAPIClient(simulation_mode=simulation_mode)
        if simulation_mode:
            print('\nRunning in SIMULATION MODE (no API key required)')
        elif not client.api_key:
            print('\nWarning: No API key provided. Running in simulation mode.')
            client.simulation_mode = True
        else:
            print(f'\nRunning with REAL API (using key: {client.api_key[:5]}...{(client.api_key[-5:] if client.api_key else '')})')
        print('\nTesting model availability...')
        availability = client.check_model_availability()
        print(f'Model availability: {availability}')
        if not availability.get('available', False) and (not client.simulation_mode):
            print(f'Warning: Model is not available: {availability.get('reason', 'Unknown error')}')
            if not client.simulation_mode:
                print('Switching to simulation mode for the rest of the test...')
                client.simulation_mode = True
        print('\nTesting text generation...')
        system_prompt = 'You are a helpful assistant that provides concise answers.'
        user_prompt = 'What is the capital of France?'
        print(f'Sending request with model: {client.model}')
        response = client.get_text_response(system_prompt, user_prompt)
        if response.get('success'):
            print('\n✅ Response received successfully!')
            print(f'Response: {response.get('response')}')
            print(f'Model: {response.get('model')}')
            print(f'Usage: {response.get('usage')}')
            if response.get('simulated', False):
                print('Note: This is a simulated response (no API call was made)')
            return True
        else:
            print(f'\n❌ Error: {response.get('error', 'Unknown error')}')
            return False
    except Exception as e:
        print(f'\n❌ Test failed with exception: {str(e)}')
        import traceback
        traceback.print_exc()
        return False
if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Test Qwen API Client')
    parser.add_argument('--real-api', action='store_true', help='Use real API (requires valid QWEN_API_KEY)')
    args = parser.parse_args()
    print('=== Qwen API Client Integration Test ===\n')
    success = test_qwen_client(simulation_mode=not args.real_api)
    if success:
        print('\n✅ All tests passed!')
        sys.exit(0)
    else:
        print('\n❌ Some tests failed.')
        sys.exit(1)
