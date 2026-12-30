"""Integration tests for the AI system components."""
import logging
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', handlers=[logging.StreamHandler(), logging.FileHandler('integration_test.log')])
logger = logging.getLogger(__name__)

def test_agent_factory():
    """Test the AgentFactory initialization and client discovery."""
    from src.ai.agent_factory import AgentFactory
    logger.info('--- Testing AgentFactory ---')
    try:
        factory = AgentFactory(env=os.getenv('ENV', 'development'))
        logger.info('✅ AgentFactory initialized successfully')
        primary_client = factory.get_primary_client()
        if not primary_client:
            logger.warning('⚠️  No primary client available')
        else:
            logger.info(f'✅ Primary client: {primary_client.client_name}')
        agents = factory.create_agents()
        if not agents:
            raise ValueError('No agents were created')
        logger.info(f'✅ Created {len(agents)} agents')
        for agent_type, agent in agents.items():
            logger.info(f'  - {agent_type}: {agent.__class__.__name__}')
        return True
    except Exception as e:
        logger.error(f'❌ AgentFactory test failed: {str(e)}', exc_info=True)
        return False

def test_supervisor():
    """Test the Supervisor initialization and basic functionality."""
    from src.ai_swarm_supervisor.supervisor import Supervisor
    logger.info('\n--- Testing Supervisor ---')
    try:
        supervisor = Supervisor(PROJECT_ROOT)
        logger.info('✅ Supervisor initialized successfully')
        health_ok = supervisor.pre_run_health_check()
        if not health_ok:
            logger.warning('⚠️  Health check failed')
        else:
            logger.info('✅ Health check passed')
        return health_ok
    except Exception as e:
        logger.error(f'❌ Supervisor test failed: {str(e)}', exc_info=True)
        return False

def main():
    """Run all integration tests."""
    logger.info('🚀 Starting integration tests...')
    agent_factory_ok = test_agent_factory()
    supervisor_ok = test_supervisor()
    logger.info('\n--- Test Summary ---')
    logger.info(f'Agent Factory: {('✅ PASSED' if agent_factory_ok else '❌ FAILED')}')
    logger.info(f'Supervisor: {('✅ PASSED' if supervisor_ok else '❌ FAILED')}')
    if agent_factory_ok and supervisor_ok:
        logger.info('\n🎉 All tests passed successfully!')
        sys.exit(0)
    else:
        logger.error('\n❌ Some tests failed. Check the logs for details.')
        sys.exit(1)
if __name__ == '__main__':
    main()
