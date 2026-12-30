import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv
from supabase import Client, create_client

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))
load_dotenv(PROJECT_ROOT / '.env.local', override=True)

def test_supabase():
    print('--- Testing Supabase Connection ---')
    url = os.getenv('SUPABASE_URL')
    key = os.getenv('SUPABASE_KEY')
    if not url or not key:
        print('❌ Missing SUPABASE_URL or SUPABASE_KEY in .env.local')
        return
    print(f'URL: {url}')
    print(f'Key: {key[:10]}...')
    print('\n--- Raw HTTP Test (PostgREST) ---')
    rest_url = f'{url}/rest/v1/'
    headers = {'apikey': key, 'Authorization': f'Bearer {key}'}
    try:
        response = requests.get(rest_url, headers=headers, timeout=10)
        print(f'Status Code: {response.status_code}')
        print(f'Response: {response.text[:200]}...')
        if response.status_code == 200:
            print('✅ REST API is alive!')
        elif response.status_code == 503:
            print('⚠️ Service Unavailable. Project might be PAUSED.')
        else:
            print(f'⚠️ Unexpected status: {response.status_code}')
    except Exception as e:
        print(f'❌ Raw HTTP Request failed: {e}')
    print('\n--- Client Library Test ---')
    try:
        supabase: Client = create_client(url, key)
        print('✅ Client initialized.')
        print('Testing Auth service...')
        user = supabase.auth.get_user()
        print(f'Auth check: {('User logged in' if user else 'Anonymous/Service Role')}')
        print('Testing Database connection...')
        try:
            response = supabase.table('project_resources').select('*').limit(1).execute()
            print("✅ Table 'project_resources' exists!")
        except Exception as e:
            print(f'⚠️ Database query result: {e}')
    except Exception as e:
        print(f'\n❌ Failed to initialize client: {e}')
if __name__ == '__main__':
    test_supabase()
