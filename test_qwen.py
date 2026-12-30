"""
Comprehensive test script for Qwen client.

This script tests various aspects of the Qwen client including:
- Client initialization
- Environment variable handling
- API response handling
- Error conditions
- Response formatting
"""
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.qwen_interface import QwenAPIClient


class QwenClientTester:
    """Test harness for Qwen client functionality."""

    def __init__(self):
        """Initialize the test harness."""
        self.client = None
        self.test_results = {'total': 0, 'passed': 0, 'failed': 0, 'tests': []}

    def run_test(self, test_func, test_name: str):
        """Run a test and record the result."""
        self.test_results['total'] += 1
        try:
            result = test_func()
            self.test_results['passed'] += 1
            self.test_results['tests'].append({'name': test_name, 'status': 'PASSED', 'details': result or 'Test passed'})
            print(f'✅ {test_name}: PASSED')
            return True
        except AssertionError as e:
            self.test_results['failed'] += 1
            self.test_results['tests'].append({'name': test_name, 'status': 'FAILED', 'details': str(e)})
            print(f'❌ {test_name}: FAILED - {str(e)}')
            return False
        except Exception as e:
            self.test_results['failed'] += 1
            self.test_results['tests'].append({'name': test_name, 'status': 'ERROR', 'details': f'Unexpected error: {str(e)}'})
            print(f'⚠️  {test_name}: ERROR - {str(e)}')
            return False

    def test_client_initialization(self):
        """Test client initialization with environment variables."""
        client = QwenAPIClient(env='development')
        assert client is not None, 'Client initialization failed'
        assert client.client_name == 'Qwen', 'Incorrect client name'
        assert client.model == 'qwen-max', 'Default model not set correctly'
        assert client.is_available(), 'Client should be available with API key'
        return 'Client initialized successfully'

    def test_text_response(self):
        """Test getting a text response from the client."""
        response = self.client.get_text_response(system_prompt='You are a helpful assistant. Reply concisely.', user_prompt='What is the capital of France?')
        assert isinstance(response, dict), 'Response should be a dictionary'
        assert 'success' in response, "Response missing 'success' field"
        if response['success']:
            assert 'response' in response, "Successful response missing 'response' field"
            assert isinstance(response['response'], str), 'Response should be a string'
        else:
            assert 'error' in response, "Error response missing 'error' field"
        return f'Got response: {response.get('response', response.get('error', 'No response'))}'

    def test_error_handling(self):
        """Test error handling with invalid input."""
        empty_response = self.client.get_text_response('', '')
        assert not empty_response['success'], 'Empty prompts should not be successful'
        long_prompt = 'A' * 10000
        long_response = self.client.get_text_response(long_prompt, long_prompt)
        assert 'success' in long_response, "Response missing 'success' field"
        return 'Error handling tests completed'

    def test_model_availability(self):
        """Test model availability check."""
        availability = self.client.check_model_availability()
        assert isinstance(availability, dict), 'Availability check should return a dictionary'
        assert 'status' in availability, "Availability check missing 'status' field"
        return f'Model availability: {availability['status']}'

    def run_all_tests(self):
        """Run all test cases."""
        print('🚀 Starting Qwen Client Tests')
        print('=' * 50)
        self.client = QwenAPIClient(env='development')
        self.run_test(self.test_client_initialization, 'Client Initialization')
        self.run_test(self.test_model_availability, 'Model Availability Check')
        self.run_test(self.test_text_response, 'Text Response')
        self.run_test(self.test_error_handling, 'Error Handling')
        print('\n' + '=' * 50)
        print(f'TEST SUMMARY:')
        print(f'Total: {self.test_results['total']}')
        print(f'✅ Passed: {self.test_results['passed']}')
        print(f'❌ Failed: {self.test_results['failed']}')
        with open('qwen_client_test_results.json', 'w') as f:
            json.dump(self.test_results, f, indent=2)
        print('\nDetailed results saved to: qwen_client_test_results.json')
        return self.test_results['failed'] == 0
if __name__ == '__main__':
    load_dotenv()
    tester = QwenClientTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)
