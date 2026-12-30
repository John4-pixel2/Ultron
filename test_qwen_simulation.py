import os
import sys

from dotenv import load_dotenv

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
load_dotenv()
try:
    from src.ai.qwen_interface import QwenAPIClient
except ImportError as e:
    print(f'Error importing QwenAPIClient: {e}')
    sys.exit(1)

def test_qwen_client():
    print('\n=== Testing Qwen Client ===')
    client = QwenAPIClient(simulation_mode=True)
    print('\n=== Testing Simulation Mode ===')
    response = client.get_text_response(system_prompt='You are a helpful assistant.', user_prompt='Hello, can you hear me?')
    print('\n=== Response ===')
    print(f'Success: {response.get('success', False)}')
    print(f'Content: {response.get('content', 'No content')}')
    print(f'Simulated: {response.get('simulated', False)}')
    print('\n=== Client Status ===')
    print(f'Simulation Mode: {client.simulation_mode}')
    print(f'Is Available: {client.is_available()}')
    print('\n=== Model Availability ===')
    availability = client.check_model_availability()
    for key, value in availability.items():
        print(f'{key}: {value}')
if __name__ == '__main__':
    test_qwen_client()
