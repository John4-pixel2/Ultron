"""
Simple test script for AgentFactory.
"""
import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.resolve()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))
os.environ['ENV'] = 'development'
try:
    from dotenv import load_dotenv
    load_dotenv()
    print('✓ Loaded environment variables')
except ImportError:
    print('ℹ️ python-dotenv not installed, using system environment variables')
try:
    from src.ai.agent_factory import AgentFactory
    print('✓ Imported AgentFactory')
except ImportError as e:
    print(f'❌ Failed to import AgentFactory: {e}')
    sys.exit(1)
print('\n=== Testing AgentFactory ===')
try:
    print('Initializing AgentFactory...')
    factory = AgentFactory()
    print('\nHealth Summary:')
    health = factory.get_health_summary()
    for client, status in health.items():
        print(f'\n{client}:')
        for key, value in status.items():
            print(f'  {key}: {value}')
    print('\nGetting primary client...')
    client = factory.get_primary_client()
    if client:
        print(f'✓ Primary client: {getattr(client, 'client_name', 'Unknown')}')
        print(f'  Model: {getattr(client, 'model', 'Unknown')}')
        print('\nTesting simple response...')
        try:
            response = client.get_text_response(system_prompt='You are a helpful assistant.', user_prompt='Say hello in German.')
            if response and 'content' in response:
                print(f'\nResponse: {response['content']}')
            else:
                print(f'❌ Error: {response.get('error', 'Unknown error')}')
        except Exception as e:
            print(f'❌ Error during API call: {e}')
    else:
        print('❌ No primary client available')
except Exception as e:
    print(f'❌ Error: {e}')
    import traceback
    traceback.print_exc()
print('\n=== Test Complete ===')
