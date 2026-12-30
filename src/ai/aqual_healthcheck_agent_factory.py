"""
AQUAL-Healthcheck: Agent Factory

This script serves as a standalone health check for the AgentFactory.
It verifies that the factory can be initialized, discovers available AI clients,
and reports their status in a structured, machine-readable format (JSON).

This enables system-wide monitoring and forms the basis for more advanced
resource management agents (a "Knowledge Crew").
"""
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

def print_human_readable_summary(report: dict):
    """Prints a user-friendly summary of the health check report."""
    print('\n--- 🩺 Health Summary ---')
    if report['status'] == '✅ PASSED':
        print('✅ System is online. At least one real AI client is available.')
        for client in report.get('available_clients', []):
            if client.get('is_available'):
                print(f'  - Provider: {client.get('provider', 'N/A')}, Model: {client.get('model', 'N/A')}')
    elif any((c.get('provider') == 'FallbackClient' for c in report.get('available_clients', []))):
        print('🔴 System is offline or degraded. No real AI clients are available.')
        print('   Reason: The AgentFactory could only find a FallbackClient, indicating a configuration issue.')
        print('   Hint: Check if your API keys (e.g., GROQ_API_KEY) are set correctly in the .env file.')
    else:
        print('🟡 System is partially offline. Clients were found but are not available.')
        print('   Reason: API keys might be invalid or the service might be down.')
        for client in report.get('available_clients', []):
            print(f'  - Provider: {client.get('provider', 'N/A')} (Status: {('Available' if client.get('is_available') else 'Unavailable')})')
    print('------------------------')

def run_factory_health_check():
    """Initializes the AgentFactory, generates a health report, and returns it."""
    print('--- 🩺 AgentFactory Health Check ---')
    report = {'status': '🔴 FAILED', 'available_clients': []}
    try:
        load_dotenv(PROJECT_ROOT / '.env')
        from src.ai.agent_factory import AgentFactory
        factory = AgentFactory()
        report = factory.get_health_summary()
        print('✅ SUCCESS: Health check completed.')
        print('\n--- Health Report ---')
        print(report)
        return report
    except Exception as e:
        print(f'🔴 FAILED: An unexpected error occurred during health check: {e}')
        print(json.dumps(report, indent=2))
        return report
if __name__ == '__main__':
    final_report = run_factory_health_check()
    if final_report:
        print_human_readable_summary(final_report)
        if final_report.get('status') != '✅ PASSED':
            sys.exit(1)
    print('\nHealth check process finished.')
