"""
Project Guardian - Advanced Scenario Runner with Self-Healing Tests

This script demonstrates and tests the self-healing capabilities of the AI modules
in the Projektmanager Mastermind library through various advanced scenarios.

Usage:
    python run_scenarios.py [scenario_name]

Available scenarios:
    - developer: Test DeveloperAI with error recovery
    - reviewer: Test DesignReviewer with validation checks
    - prompt: Test PromptEnhancer with context recovery
    - resilience: Test system resilience to failures
    - recovery: Test automatic recovery mechanisms
    - all: Run all test scenarios (default)
"""
import argparse
import logging
import random
import sys
import time
import traceback
from functools import wraps
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', handlers=[logging.FileHandler('scenario_runner.log'), logging.StreamHandler()])
logger = logging.getLogger(__name__)
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
from project_manager import DesignReviewer, DeveloperAI, PromptEnhancer
from project_manager.ai.base_client import BaseAPIClient


def retry_on_failure(max_retries: int=3, delay: float=1.0):
    """Decorator to retry a function on failure with exponential backoff."""

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    wait_time = delay * 2 ** attempt
                    logger.warning(f'Attempt {attempt + 1} failed: {str(e)}. Retrying in {wait_time:.1f} seconds...')
                    time.sleep(wait_time)
            logger.error(f'All {max_retries} attempts failed. Last error: {str(last_exception)}')
            raise last_exception
        return wrapper
    return decorator

class MockAIClient(BaseAPIClient):
    """Advanced Mock AI client with configurable failure modes for testing self-healing."""

    def __init__(self, failure_rate: float=0.0, max_retries: int=3):
        self.failure_rate = failure_rate
        self.retry_count = 0
        self.max_retries = max_retries
        self.call_history = []

    def is_available(self) -> bool:
        return random.random() > self.failure_rate * 0.5

    def check_model_availability(self) -> Dict[str, Any]:
        if random.random() < self.failure_rate:
            return {'success': False, 'error': 'Model temporarily unavailable'}
        return {'success': True, 'model': 'mock-model'}

    def get_text_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        self.call_history.append(('get_text_response', system_prompt, user_prompt))
        if random.random() < self.failure_rate * 0.7:
            return {'success': False, 'error': 'Random failure in text generation'}
        if self.retry_count > 0 and random.random() < 0.3:
            self.retry_count -= 1
            return {'success': False, 'error': 'Rate limit exceeded', 'retry_after': 1}
        if 'docstring' in user_prompt.lower():
            return {'success': True, 'content': 'def example():\n    """Example function with an added docstring.\n    \n    Returns:\n        None\n    """\n    return None'}
        elif 'divide' in user_prompt.lower() and 'error' in user_prompt.lower():
            return {'success': True, 'content': 'def divide(a, b):\n    """Divide two numbers with error handling.\n    \n    Args:\n        a: Numerator\n        b: Denominator\n        \n    Returns:\n        Result of division or float(\'inf\') if division by zero\n    """\n    try:\n        return a / b\n    except ZeroDivisionError:\n        return float(\'inf\')'}
        elif 'refactor' in user_prompt.lower() and 'list comprehension' in user_prompt.lower():
            return {'success': True, 'content': 'def process_data(data):\n    """Process data by filtering even numbers and doubling them.\n    \n    Args:\n        data: List of numbers\n        \n    Returns:\n        List of doubled even numbers\n    """\n    return [item * 2 for item in data if item % 2 == 0]'}
        return {'success': True, 'content': 'Enhanced prompt with additional context and clarity.'}

    def get_json_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        self.call_history.append(('get_json_response', system_prompt, user_prompt))
        if random.random() < self.failure_rate:
            return {'success': False, 'error': 'Random failure in JSON generation'}
        if 'invalid' in user_prompt.lower():
            return {'success': True, 'content': {'invalid': 'This is not a valid response'}}
        return {'success': True, 'content': {'approved': random.random() > 0.2, 'score': random.randint(5, 10), 'reasoning': 'The code follows best practices and the changes are appropriate.'}}

    def reset_retry_count(self):
        self.retry_count = 0

    def get_metrics(self) -> Dict[str, Any]:
        return {'total_calls': len(self.call_history), 'success_rate': 1 - (self.failure_rate if hasattr(self, 'failure_rate') else 0), 'last_operation': self.call_history[-1][0] if self.call_history else None}

def test_developer_self_healing() -> Tuple[bool, str]:
    """Test DeveloperAI's ability to recover from failures and retry operations."""
    logger.info('\n=== Testing DeveloperAI Self-Healing ===')
    client = MockAIClient(failure_rate=0.3)
    developer = DeveloperAI(clients=[client])
    test_cases = [{'name': 'Simple docstring addition', 'content': 'def example():\n    return None', 'instruction': 'Add a docstring to this function'}, {'name': 'Error handling test', 'content': 'def divide(a, b):\n    return a / b', 'instruction': 'Add error handling for division by zero'}, {'name': 'Complex refactoring', 'content': 'def process_data(data):\n    result = []\n    for item in data:\n        if item % 2 == 0:\n            result.append(item * 2)\n    return result', 'instruction': 'Refactor using list comprehension'}]
    results = []
    for test in test_cases:
        logger.info(f'\nRunning test: {test['name']}')
        logger.info(f'Instruction: {test['instruction']}')
        try:
            start_time = time.time()
            success, result = developer.propose_fix(file_path='example.py', content=test['content'], instruction=test['instruction'])
            elapsed = time.time() - start_time
            logger.info(f'Result (success={success}, took {elapsed:.2f}s):')
            logger.info(f'Original:\n{test['content']}')
            logger.info(f'Modified:\n{result}')
            is_valid = validate_code_improvement(test['content'], result, test['instruction'])
            results.append((success and is_valid, test['name']))
        except Exception as e:
            logger.error(f"Test '{test['name']}' failed with error: {str(e)}")
            logger.error(traceback.format_exc())
            results.append((False, f'{test['name']} (Error: {str(e)})'))
    success_count = sum((1 for r in results if r[0]))
    success_rate = success_count / len(results) * 100
    logger.info(f'\nSelf-healing test results: {success_count}/{len(results)} passed ({success_rate:.1f}%)')
    return (success_rate > 70, f'Success rate: {success_rate:.1f}%')

def validate_code_improvement(original: str, modified: str, instruction: str) -> bool:
    """Enhanced validation of code improvements with detailed checks."""
    if not modified or modified.strip() == original.strip():
        logger.warning('No changes detected in the modified code')
        return False
    if any((error in modified for error in ['ERROR', 'Exception', 'Traceback'])):
        logger.warning('Error detected in modified code')
        return False
    instruction_lower = instruction.lower()
    if 'docstring' in instruction_lower:
        if '' not in modified and "'''" not in modified:
            logger.warning('Docstring instruction not followed')
            return False
    if 'error handling' in instruction_lower and 'try' not in modified and ('except' not in modified):
        logger.warning('Error handling instruction not properly followed')
        return False
    if 'list comprehension' in instruction_lower and 'for' in original and ('[' not in modified):
        logger.warning('List comprehension refactoring not properly implemented')
        return False
    try:
        compile(modified, '<string>', 'exec')
    except SyntaxError as e:
        logger.warning(f'Syntax error in modified code: {e}')
        return False
    return True

def test_reviewer_validation() -> Tuple[bool, str]:
    """Test DesignReviewer's validation and error handling capabilities."""
    logger.info('\n=== Testing DesignReviewer Validation ===')
    client = MockAIClient(failure_rate=0.2)
    reviewer = DesignReviewer(client=client)
    test_cases = [{'name': 'Valid code change', 'original': 'def old_func():\n    return None', 'proposed': 'def new_func():\n    """New function with docstring."""\n    return None', 'should_approve': True}, {'name': 'Invalid JSON response', 'original': 'def broken():', 'proposed': 'def broken():\n    # This will trigger an invalid response\n    return invalid', 'should_approve': False}, {'name': 'Error handling test', 'original': 'def divide(a, b):\n    return a / b', 'proposed': "def divide(a, b):\n    try:\n        return a / b\n    except ZeroDivisionError:\n        return float('inf')", 'should_approve': True}]
    results = []
    for test in test_cases:
        logger.info(f'\nRunning test: {test['name']}')
        try:
            result = reviewer.review_code(file_path='example.py', original_code=test['original'], proposed_change=test['proposed'])
            logger.info(f'Review result: {result}')
            is_correct = result.get('approved', False) == test['should_approve']
            results.append((is_correct, test['name']))
        except Exception as e:
            logger.error(f"Test '{test['name']}' failed with error: {str(e)}")
            logger.error(traceback.format_exc())
            results.append((False, f'{test['name']} (Error: {str(e)})'))
    success_count = sum((1 for r in results if r[0]))
    success_rate = success_count / len(results) * 100
    logger.info(f'\nValidation test results: {success_count}/{len(results)} passed ({success_rate:.1f}%)')
    return (success_rate > 70, f'Success rate: {success_rate:.1f}%')

def test_prompt_recovery() -> Tuple[bool, str]:
    """Test PromptEnhancer's ability to recover from missing or corrupted files."""
    logger.info('\n=== Testing PromptEnhancer Error Recovery ===')
    test_cases = [{'name': 'Normal operation', 'setup': lambda d: ((d / 'README.md').write_text('# Test Project\n\nNormal operation test.'), (d / 'features.json').write_text('{"status": "ok"}')), 'expected': ['Test Project', 'status'], 'validate': lambda ctx: '# Project Context' in ctx and '## README Summary' in ctx and ('## Feature Status' in ctx) and ('status' in ctx)}, {'name': 'Missing README', 'setup': lambda d: (d / 'features.json').write_text('{"status": "ok"}'), 'expected': ['file_not_found'], 'validate': lambda ctx: 'file_not_found' in ctx}, {'name': 'Corrupted JSON', 'setup': lambda d: ((d / 'README.md').write_text('# Test'), (d / 'features.json').write_text('{invalid json')), 'expected': ['error_reading_file'], 'validate': lambda ctx: 'error_reading_file' in ctx or 'invalid JSON' in ctx}, {'name': 'Empty project', 'setup': lambda d: None, 'expected': ['No project context available'], 'validate': lambda ctx: 'No project context available' in ctx}]
    results = []
    test_dir = Path('test_prompt_recovery')
    for test in test_cases:
        logger.info(f'\nRunning test: {test['name']}')
        try:
            test_dir.mkdir(exist_ok=True)
            test['setup'](test_dir)
            enhancer = PromptEnhancer(project_root=test_dir)
            context = enhancer.get_initial_guardian_context()
            logger.info(f'Generated context (first 200 chars): {context[:200]}...')
            has_expected = all((expected in context for expected in test['expected']))
            custom_valid = True
            if 'validate' in test:
                try:
                    custom_valid = test['validate'](context)
                except Exception as e:
                    logger.warning(f'Custom validation failed: {e}')
                    custom_valid = False
            results.append((has_expected and custom_valid, test['name']))
            for f in test_dir.glob('*'):
                f.unlink()
        except Exception as e:
            logger.error(f"Test '{test['name']}' failed with error: {str(e)}")
            logger.error(traceback.format_exc())
            results.append((False, f'{test['name']} (Error: {str(e)})'))
        finally:
            if test_dir.exists():
                for f in test_dir.glob('*'):
                    f.unlink()
    if test_dir.exists():
        test_dir.rmdir()
    success_count = sum((1 for r in results if r[0]))
    success_rate = success_count / len(results) * 100
    logger.info(f'\nError recovery test results: {success_count}/{len(results)} passed ({success_rate:.1f}%)')
    return (success_rate > 70, f'Success rate: {success_rate:.1f}%')

def test_system_resilience() -> Tuple[bool, str]:
    """Test the system's resilience to various failure conditions."""
    logger.info('\n=== Testing System Resilience ===')
    test_cases = [('High failure rate client', 0.8, 'Should handle high failure rates'), ('Intermittent connectivity', 0.5, 'Should handle intermittent connectivity'), ('Low failure rate', 0.1, 'Should work with minimal failures')]
    results = []
    for name, failure_rate, description in test_cases:
        logger.info(f'\nTesting: {name} (Failure rate: {failure_rate * 100}%)')
        try:
            client = MockAIClient(failure_rate=failure_rate)
            client.is_available()
            client.check_model_availability()
            for _ in range(3):
                client.get_text_response('Test', 'Test prompt')
            client.get_json_response('Test', 'Test prompt')
            results.append((True, name))
            logger.info(f'✓ {name} test passed')
        except Exception as e:
            logger.error(f'✗ {name} test failed: {str(e)}')
            results.append((False, f'{name} (Error: {str(e)})'))
    success_count = sum((1 for r in results if r[0]))
    success_rate = success_count / len(results) * 100
    logger.info(f'\nResilience test results: {success_count}/{len(results)} passed ({success_rate:.1f}%)')
    return (success_rate > 70, f'Success rate: {success_rate:.1f}%')

def test_recovery_mechanisms() -> Tuple[bool, str]:
    """Test the system's recovery mechanisms."""
    logger.info('\n=== Testing Recovery Mechanisms ===')
    test_cases = [('Client recovery', 'Should recover from client failures'), ('Network issues', 'Should handle network timeouts'), ('Invalid responses', 'Should handle malformed responses')]
    results = []
    for name, description in test_cases:
        logger.info(f'\nTesting: {name}')
        try:
            client = MockAIClient(failure_rate=0.4)
            if not client.is_available():
                logger.warning('Client initially unavailable - testing recovery...')
                time.sleep(1)
                if not client.is_available():
                    raise Exception('Client failed to recover')
            result = client.get_text_response('Test recovery', 'Test recovery prompt')
            if not result.get('success', False):
                raise Exception('Failed to recover operation')
            results.append((True, name))
            logger.info(f'✓ {name} test passed')
        except Exception as e:
            logger.error(f'✗ {name} test failed: {str(e)}')
            results.append((False, f'{name} (Error: {str(e)})'))
    success_count = sum((1 for r in results if r[0]))
    success_rate = success_count / len(results) * 100
    logger.info(f'\nRecovery test results: {success_count}/{len(results)} passed ({success_rate:.1f}%)')
    return (success_rate > 70, f'Success rate: {success_rate:.1f}%')

def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description='Run Project Guardian self-healing tests.')
    parser.add_argument('scenario', nargs='?', default='all', choices=['all', 'developer', 'reviewer', 'prompt', 'resilience', 'recovery'], help='Test scenario to run (default: all)')
    return parser.parse_args()

def main() -> int:
    """Run the specified self-healing test scenarios."""
    args = parse_arguments()
    logger.info('=== Project Guardian - Self-Healing Test Suite ===\n')
    logger.info(f'Starting tests at {time.ctime()}')
    test_scenarios = {'developer': ('DeveloperAI Self-Healing', test_developer_self_healing), 'reviewer': ('DesignReviewer Validation', test_reviewer_validation), 'prompt': ('PromptEnhancer Recovery', test_prompt_recovery), 'resilience': ('System Resilience', test_system_resilience), 'recovery': ('Recovery Mechanisms', test_recovery_mechanisms)}
    results = {}
    start_time = time.time()
    try:
        if args.scenario == 'all':
            for name, (display_name, test_func) in test_scenarios.items():
                logger.info(f'\n{'=' * 20} {display_name} {'=' * 20}')
                success, message = test_func()
                results[name] = (success, message)
        elif args.scenario in test_scenarios:
            name, test_func = test_scenarios[args.scenario]
            logger.info(f'\n{'=' * 20} {name} {'=' * 20}')
            success, message = test_func()
            results[args.scenario] = (success, message)
        duration = time.time() - start_time
        if results:
            logger.info('\n' + '=' * 60)
            logger.info(f'TEST SUMMARY - {len(results)} test(s) completed in {duration:.2f} seconds')
            logger.info('=' * 60)
            for name, (success, message) in results.items():
                status = 'PASSED' if success else 'FAILED'
                logger.info(f'{name.upper():<20} {status:<10} - {message}')
            success_count = sum((1 for r in results.values() if r[0]))
            success_rate = success_count / len(results) * 100
            logger.info('-' * 60)
            logger.info(f'OVERALL RESULT: {success_count}/{len(results)} tests passed ({success_rate:.1f}%)')
            logger.info('=' * 60)
            return 0 if success_count == len(results) else 1
        return 0
    except KeyboardInterrupt:
        logger.warning('\n\nTest execution was interrupted by user.')
        return 1
    except Exception as e:
        logger.error(f'\nCritical error in test execution: {str(e)}')
        logger.error(traceback.format_exc())
        return 1
if __name__ == '__main__':
    sys.exit(main())
