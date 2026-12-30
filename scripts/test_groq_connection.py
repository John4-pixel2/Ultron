import os
import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))
load_dotenv()
from src.ai.grok_interface import GrokAPIClient


def test_groq():
    print('--- Testing Groq Connection ---')
    api_key = os.getenv('GROQ_API_KEY')
    print(f'API Key found: {('Yes' if api_key else 'No')}')
    if api_key:
        print(f'Key prefix: {api_key[:10]}...')
    client = GrokAPIClient()
    print(f'Client initialized. Model: {client.model}')
    print('Checking availability...')
    is_available = client.is_available()
    print(f'is_available(): {is_available}')
    if is_available:
        print('Checking model availability (Network Call)...')
        status = client.check_model_availability()
        print(f'Status: {status}')
        if status.get('success'):
            print('Attempting simple chat completion...')
            response = client.get_text_response('You are a test bot.', 'Hello, are you working?')
            print(f'Response: {response}')
        else:
            print('Model check failed.')
    else:
        print('Client reports unavailable.')
if __name__ == '__main__':
    test_groq()
