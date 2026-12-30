import os
import sys

from dotenv import load_dotenv

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)
import logging

logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
load_dotenv()

def test_agent_factory_with_qwen():
    """Test the AgentFactory with Qwen client in simulation mode."""
    print('\n=== Testing AgentFactory with Qwen Client ===')
    from src.ai.agent_factory import AgentFactory
    try:
        print('\nInitializing AgentFactory...')
        factory = AgentFactory()
        print('\n=== Client Information ===')
        print(f'Available clients: {[c['name'] for c in factory.available_clients]}')
        print(f'Primary client: {(factory.get_primary_client().__class__.__name__ if factory.get_primary_client() else 'None')}')
        print('\n=== Testing Text Response ===')
        primary_client = factory.get_primary_client()
        if primary_client:
            print(f'Using primary client: {primary_client.client_name} (Model: {primary_client.model})')
            response = primary_client.get_text_response(system_prompt='You are a helpful assistant.', user_prompt="What's the weather like today?")
            print(f'\nResponse received: {response.get('content', 'No content')}')
            print(f'Response successful: {response.get('success', False)}')
            print(f'Simulated: {response.get('simulated', False)}')
        else:
            print('No primary client available!')
        print('\n=== Client Status ===')
        health = factory.get_health_summary()
        for client_name, status in health.items():
            print(f'\n{client_name}:')
            for key, value in status.items():
                print(f'  {key}: {value}')
    except Exception as e:
        logger.error(f'Error during test: {str(e)}', exc_info=True)
        return False
    return True
if __name__ == '__main__':
    os.environ['ENV'] = 'development'
    success = test_agent_factory_with_qwen()
    print('\n=== Test Result ===')
    print('✅ Test passed!' if success else '❌ Test failed!')
