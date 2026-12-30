"""
Simple script to test Supabase connection and basic operations.
"""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))
from src.core.supabase_client import SupabaseClient, get_db_client


def test_supabase_connection():
    """Test the Supabase connection and basic operations."""
    print('🔍 Testing Supabase connection...')
    client = get_db_client()
    if not client or not client.is_available():
        print('❌ Supabase client is not available. Check your .env configuration.')
        print(f'SUPABASE_URL: {('Set' if os.getenv('SUPABASE_URL') else 'Not set')}')
        print(f'SUPABASE_KEY: {('Set' if os.getenv('SUPABASE_KEY') else 'Not set')}')
        return False
    print('✅ Successfully connected to Supabase!')
    try:
        print('\n📡 Testing connection methods...')
        if hasattr(client, 'get_analytics_summary'):
            try:
                print('\n📊 Testing analytics summary...')
                summary = client.get_analytics_summary()
                print(f'✅ Analytics summary: {summary}')
            except Exception as e:
                print(f"ℹ️  Analytics summary check failed: {str(e)[:200]}... (this might be expected if tables don't exist)")
        if hasattr(client, 'submit_feedback'):
            try:
                print('\n📝 Testing feedback submission...')
                test_feedback = {'rating': 5, 'feedback': 'Test feedback from integration test', 'page': '/test', 'session_id': 'test_session_123', 'user_agent': 'test_script', 'screen_size': '1920x1080'}
                result = client.submit_feedback(test_feedback)
                print(f'✅ Feedback submission: {('Success' if result else 'Failed')}')
            except Exception as e:
                print(f'ℹ️  Feedback submission check failed: {str(e)[:200]}...')
        print('\n🔍 Available methods in client:')
        methods = [m for m in dir(client) if not m.startswith('_') and callable(getattr(client, m))]
        print(', '.join(methods))
        return True
    except Exception as e:
        print(f'❌ Connection test failed: {str(e)}')
        import traceback
        traceback.print_exc()
        return False
if __name__ == '__main__':
    env_path = project_root / '.sandbox' / '.env'
    if not env_path.exists():
        print(f'❌ Error: Could not find .env file at {env_path}')
        sys.exit(1)
    load_dotenv(env_path)
    print(f'Python version: {sys.version.split()[0]}')
    print(f'Environment: {os.getenv('ENV', 'development')}')
    if test_supabase_connection():
        print('\n🎉 Supabase connection test completed successfully!')
    else:
        print('\n❌ Supabase connection test failed.')
        sys.exit(1)
