"""
Script to set up the required database tables in Supabase.
"""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))
from src.core.supabase_client import get_db_client


def setup_tables():
    """Create the required tables in Supabase if they don't exist."""
    print('🔧 Setting up Supabase tables...')
    client = get_db_client()
    if not client or not client.is_available():
        print('❌ Supabase client is not available. Check your .env configuration.')
        return False
    sql_commands = '\n    -- Create feedback table if not exists\n    CREATE TABLE IF NOT EXISTS public.feedback (\n      id UUID DEFAULT gen_random_uuid() PRIMARY KEY,\n      rating INTEGER NOT NULL,\n      feedback TEXT,\n      page TEXT,\n      session_id TEXT,\n      user_agent TEXT,\n      screen_size TEXT,\n      created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()\n    );\n    \n    -- Create analytics_events table if not exists\n    CREATE TABLE IF NOT EXISTS public.analytics_events (\n      id UUID DEFAULT gen_random_uuid() PRIMARY KEY,\n      event_type TEXT NOT NULL,\n      metadata JSONB,\n      session_id TEXT,\n      created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()\n    );\n    \n    -- Create sessions table if not exists\n    CREATE TABLE IF NOT EXISTS public.sessions (\n      id UUID DEFAULT gen_random_uuid() PRIMARY KEY,\n      last_activity TIMESTAMP WITH TIME ZONE DEFAULT NOW(),\n      user_agent TEXT,\n      ip_address TEXT,\n      created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()\n    );\n    \n    -- Create or replace function to get average rating\n    CREATE OR REPLACE FUNCTION public.get_avg_rating()\n    RETURNS FLOAT AS $$\n      SELECT AVG(rating) FROM public.feedback;\n    $$ LANGUAGE SQL;\n    \n    -- Create agent_activities table for agent logging\n    CREATE TABLE IF NOT EXISTS public.agent_activities (\n      id UUID DEFAULT gen_random_uuid() PRIMARY KEY,\n      agent_type TEXT NOT NULL,\n      activity TEXT NOT NULL,\n      metadata JSONB,\n      session_id TEXT,\n      created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()\n    );\n    \n    -- Create indexes for better query performance\n    CREATE INDEX IF NOT EXISTS idx_feedback_created_at ON public.feedback(created_at);\n    CREATE INDEX IF NOT EXISTS idx_analytics_events_event_type ON public.analytics_events(event_type);\n    CREATE INDEX IF NOT EXISTS idx_analytics_events_created_at ON public.analytics_events(created_at);\n    CREATE INDEX IF NOT EXISTS idx_sessions_last_activity ON public.sessions(last_activity);\n    CREATE INDEX IF NOT EXISTS idx_agent_activities_agent_type ON public.agent_activities(agent_type);\n    CREATE INDEX IF NOT EXISTS idx_agent_activities_created_at ON public.agent_activities(created_at);\n    '
    try:
        for cmd in sql_commands.split(';'):
            cmd = cmd.strip()
            if cmd:
                client.rpc('execute_sql', {'query': cmd}).execute()
        print('✅ Successfully set up Supabase tables!')
        return True
    except Exception as e:
        print(f'❌ Error setting up tables: {str(e)}')
        return False
if __name__ == '__main__':
    env_path = project_root / '.sandbox' / '.env'
    if not env_path.exists():
        print(f'❌ Error: Could not find .env file at {env_path}')
        sys.exit(1)
    load_dotenv(env_path)
    print(f'🔗 Connecting to Supabase at: {os.getenv('SUPABASE_URL')}')
    if setup_tables():
        print('\n🎉 Database setup completed successfully!')
    else:
        print('\n❌ Database setup failed.')
        sys.exit(1)
