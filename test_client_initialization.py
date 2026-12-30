"""
Test script to verify client initialization and fallback behavior.
"""
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.agent_factory import AgentFactory


def test_client_initialization():
    """Test client initialization with different configurations."""
    print('\n=== Testing Client Initialization ===')
    print('\nTest 1: No API keys')
    os.environ.pop('QWEN_API_KEY', None)
    os.environ.pop('GROQ_API_KEY', None)
    factory = AgentFactory(env='test')
    primary_client = factory.get_primary_client()
    print(f'Primary client: {(primary_client.client_name if hasattr(primary_client, 'client_name') else 'None')}')
    print(f'Simulation mode: {getattr(primary_client, 'simulation_mode', 'N/A')}')
    print('\nTest 2: With Qwen API key')
    os.environ['QWEN_API_KEY'] = 'test_key'
    factory = AgentFactory(env='test')
    primary_client = factory.get_primary_client()
    print(f'Primary client: {(primary_client.client_name if hasattr(primary_client, 'client_name') else 'None')}')
    print(f'Simulation mode: {getattr(primary_client, 'simulation_mode', 'N/A')}')
    print('\nTest 3: Health Reports')
    health_summary = factory.get_health_summary()
    for client_name, status in health_summary.items():
        print(f'{client_name}: {status}')
if __name__ == '__main__':
    test_client_initialization()
