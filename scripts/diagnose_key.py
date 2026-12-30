import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))

def test_groq_api(api_key):
    print(f'\n--- Testing as Groq Key (gsk_...) ---')
    if not api_key.startswith('gsk_'):
        print("⚠️  Warning: Key does not start with 'gsk_'. Likely not a Groq key.")
    url = 'https://api.groq.com/openai/v1/models'
    headers = {'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            print('✅ SUCCESS! This is a valid Groq API Key.')
            print(f'Available models: {len(response.json()['data'])}')
            return True
        else:
            print(f'❌ Failed. Status: {response.status_code}')
            print(f'Response: {response.text}')
            return False
    except Exception as e:
        print(f'❌ Error: {e}')
        return False

def test_xai_api(api_key):
    print(f'\n--- Testing as xAI Key (xai-...) ---')
    if not api_key.startswith('xai-'):
        print("⚠️  Warning: Key does not start with 'xai-'. Likely not an xAI key.")
    url = 'https://api.x.ai/v1/models'
    headers = {'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            print('✅ SUCCESS! This is a valid xAI (Grok) API Key.')
            return True
        else:
            print(f'❌ Failed. Status: {response.status_code}')
            print(f'Response: {response.text}')
            return False
    except Exception as e:
        print(f'❌ Error: {e}')
        return False

def main():
    print('--- AQUAL Key Diagnostic Tool ---')
    env_path = PROJECT_ROOT / '.env.local'
    load_dotenv(env_path)
    current_key = os.getenv('GROQ_API_KEY')
    print(f'Current GROQ_API_KEY in .env.local: {current_key[:10]}... if set')
    if current_key:
        print('\nTesting configured key...')
        is_groq = test_groq_api(current_key)
        is_xai = test_xai_api(current_key)
        if not is_groq and (not is_xai):
            print('\n🔴 CONCLUSION: The configured key is invalid for both Groq and xAI.')
        elif is_xai and (not is_groq):
            print('\n🟡 CONCLUSION: You have configured an xAI key, but the system expects a Groq key.')
            print('Action: We need to switch the client implementation to XAIClient.')
    print('\n' + '=' * 30)
    print('Test a new key manually:')
    new_key = input('Enter key to test (or Enter to exit): ').strip()
    if new_key:
        test_groq_api(new_key)
        test_xai_api(new_key)
if __name__ == '__main__':
    main()
