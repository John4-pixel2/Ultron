"""
Test script for the AgentFactory and GrokAPIClient integration.
"""
import logging

from src.ai.agent_factory import AgentFactory
from src.ai.agent_types import AgentType

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_agent_factory(env='development'):
    """Test the AgentFactory with the specified environment."""
    print(f'\n{'=' * 50}')
    print(f'Testing AgentFactory in {env.upper()} environment')
    print(f'{'=' * 50}')
    try:
        factory = AgentFactory(env=env)
        print('✅ AgentFactory initialized successfully')
    except Exception as e:
        logger.error(f'❌ Failed to initialize AgentFactory: {e}')
        return
    print('\n🔍 Testing client discovery:')
    print(f'Available clients: {[c.client_name for c in factory.clients]}')
    primary_client = factory.get_primary_client()
    print(f'Primary client: {(primary_client.client_name if primary_client else 'None')}')
    print('\n🏥 Client health status:')
    health = factory.get_health_summary()
    for client_name, status in health.items():
        print(f'- {client_name}: {('✅' if status.get('success') else '❌')} {status}')
    print('\n🤖 Testing agent creation:')
    try:
        agents = factory.create_agents()
        print(f'✅ Created {len(agents)} agents')
        print('\nAvailable agents:')
        for agent_type, agent in agents.items():
            print(f'- {agent_type.name}: {agent.__class__.__name__}')
        if AgentType.DEVELOPER in agents:
            print('\n🧪 Testing Developer agent:')
            developer = agents[AgentType.DEVELOPER]
            print(f'Developer agent ready: {developer is not None}')
        return True
    except Exception as e:
        logger.error(f'❌ Failed to create agents: {e}')
        import traceback
        traceback.print_exc()
        return False
if __name__ == '__main__':
    test_agent_factory(env='development')
