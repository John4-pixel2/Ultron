"""
Minimal test script for AgentFactory.
"""
import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.resolve()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))
os.environ['ENV'] = 'development'
print('=== Testing AgentFactory ===')
try:
    from src.ai.agent_factory import AgentFactory
    print('✓ Imported AgentFactory')
except ImportError as e:
    print(f'❌ Failed to import AgentFactory: {e}')
    print('\nDependencies that might be missing:')
    print('- python-dotenv')
    print('- backoff')
    print('- dashscope')
    print('\nInstall them with:')
    print('pip install python-dotenv backoff dashscope')
    sys.exit(1)
try:
    print('\nInitializing AgentFactory...')
    factory = AgentFactory()
    print('\nGetting health summary...')
    health = factory.get_health_summary()
    if health:
        print('\n✓ Health Summary:')
        for client, status in health.items():
            print(f'\n{client}:')
            for key, value in status.items():
                print(f'  {key}: {value}')
        print('\nGetting primary client...')
        client = factory.get_primary_client()
        if client:
            print(f'✓ Primary client: {getattr(client, 'client_name', 'Unknown')}')
            print(f'  Model: {getattr(client, 'model', 'Unknown')}')
        else:
            print('❌ No primary client available')
    else:
        print('❌ No health data available')
except Exception as e:
    print(f'\n❌ Error during test: {e}')
    import traceback
    traceback.print_exc()
print('\n=== Test Complete ===')
