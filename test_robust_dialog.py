"""
Robust Dialog System Test

This script tests the robust dialog system with various inputs and scenarios.
"""
import asyncio
import logging
import sys
from pathlib import Path

project_root = str(Path(__file__).parent.absolute())
sys.path.append(project_root)
from ai.dialog.experts.code_analysis_expert import CodeAnalysisExpert
from ai.dialog.experts.greeting_expert import GreetingExpert
from ai.dialog.experts.knowledge_expert import KnowledgeExpert
from ai.dialog.robust_orchestrator import RetryPolicy, RobustMoeOrchestrator

logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', handlers=[logging.StreamHandler(), logging.FileHandler('dialog_system.log')])
logger = logging.getLogger(__name__)

class RobustDialogTester:
    """Test harness for the robust dialog system."""

    def __init__(self):
        """Initialize the test harness with a configured orchestrator."""
        self.retry_policy = RetryPolicy(max_retries=3, initial_delay=0.1, max_delay=1.0, backoff_factor=2.0)
        self.orchestrator = RobustMoeOrchestrator(min_confidence=0.3, retry_policy=self.retry_policy, fallback_response="I'm not sure how to help with that. Could you try rephrasing?")
        self._register_experts()

    def _register_experts(self):
        """Register all available experts with the orchestrator."""
        self.orchestrator.register_expert(GreetingExpert())
        self.orchestrator.register_expert(KnowledgeExpert())
        self.orchestrator.register_expert(CodeAnalysisExpert())
        logger.info(f'Registered {len(self.orchestrator.experts)} experts')

    async def run_test_conversation(self):
        """Run a test conversation through the dialog system."""
        test_cases = ['Hello!', 'Hi there, how are you?', 'Good morning!', 'What do you know about Python?', 'Tell me about machine learning', 'Search for information about artificial intelligence', "Can you analyze this code? def hello(): return 'world'", 'What does this code do? for i in range(10): print(i)', 'Explain: import os; print(os.listdir())', '', 123, {'text': 'This is a test'}, None, 'a' * 1000, 'Hello! Can you analyze this code? def test(): pass']
        context = {}
        for i, test_input in enumerate(test_cases, 1):
            print(f'\n{'=' * 50}')
            print(f'TEST CASE {i}: {test_input!r}')
            print(f'{'=' * 50}')
            try:
                response = await self.orchestrator.process_input(test_input, context)
                print(f'\n{response.expert_name} (confidence: {response.confidence:.2f}):')
                print(f'{response.content}')
                if response.metadata:
                    print('\nMetadata:')
                    for key, value in response.metadata.items():
                        print(f'- {key}: {value}')
                context['last_response'] = response.content
                context['last_expert'] = response.expert_id
            except Exception as e:
                print(f'\nERROR: {e}')
                import traceback
                traceback.print_exc()

    async def run_load_test(self, num_requests: int=100):
        """Run a load test with concurrent requests.

        Args:
            num_requests: Number of concurrent requests to simulate
        """
        print(f'\n{'=' * 50}')
        print(f'RUNNING LOAD TEST WITH {num_requests} REQUESTS')
        print(f'{'=' * 50}')
        test_inputs = ['Hello!', 'Tell me about Python', 'Analyze: def test(): return 42', 'What is machine learning?', 'Explain: import numpy as np']

        async def make_request(i: int):
            input_text = test_inputs[i % len(test_inputs)]
            try:
                response = await self.orchestrator.process_input(input_text, {})
                return {'success': True, 'expert': response.expert_id, 'confidence': response.confidence}
            except Exception as e:
                return {'success': False, 'error': str(e)}
        tasks = [make_request(i) for i in range(num_requests)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        success_count = sum((1 for r in results if isinstance(r, dict) and r.get('success')))
        error_count = num_requests - success_count
        print(f'\nLOAD TEST COMPLETE')
        print(f'- Total requests: {num_requests}')
        print(f'- Successful: {success_count} ({success_count / num_requests:.1%})')
        print(f'- Errors: {error_count} ({error_count / num_requests:.1%})')
        metrics = self.orchestrator.get_metrics()
        print('\nMETRICS:')
        print(f'- Total requests: {metrics['total_requests']}')
        print(f'- Success rate: {metrics['success_rate']:.1f}%')
        print(f'- Fallback responses: {metrics['fallback_responses']}')
        print('\nEXPERT METRICS:')
        for expert_id, expert_metrics in metrics['expert_metrics'].items():
            print(f'\n{expert_id}:')
            print(f'- Status: {expert_metrics.get('status', 'unknown')}')
            if 'metrics' in expert_metrics:
                m = expert_metrics['metrics']
                print(f'  - Requests: {m.get('total_requests', 0)}')
                print(f'  - Success rate: {m.get('success_rate', 0):.1f}%')
                if 'circuit_state' in m:
                    print(f'  - Circuit: {m['circuit_state']}')

async def main():
    """Main test function.

    This function runs the test conversation and load test.
    """
    tester = RobustDialogTester()
    print('\n' + '=' * 50)
    print('RUNNING TEST CONVERSATION')
    print('=' * 50)
    await tester.run_test_conversation()
    print('\n' + '=' * 50)
    print('RUNNING LOAD TEST')
    print('=' * 50)
    await tester.run_load_test(num_requests=50)
    print('\n' + '=' * 50)
    print('FINAL METRICS')
    print('=' * 50)
    import json
    print(json.dumps(tester.orchestrator.get_metrics(), indent=2))
if __name__ == '__main__':
    asyncio.run(main())
