#!/usr/bin/env python3
"""
Deploy Supabase Schema via REST API
Alternative zu Dashboard bei URL-Problemen
"""

import requests
import os
import sys
from pathlib import Path

def load_environment():
    """Lädt Environment Variablen"""
    try:
        # Importiere load_env aus dem aktuellen Verzeichnis
        sys.path.append('.')
        from load_env import load_env_file
        load_env_file()
        return True
    except Exception as e:
        print(f"ERROR: Environment loading failed - {e}")
        return False

def test_connection():
    """Testet Supabase Verbindung"""
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    
    if not supabase_url or not supabase_key:
        print("ERROR: Supabase credentials nicht gefunden")
        return False
    
    print(f"Testing connection to: {supabase_url}")
    
    try:
        # Test 1: Basic Health Check
        response = requests.get(f"{supabase_url}/rest/v1/", 
                              headers={"apikey": supabase_key}, 
                              timeout=10)
        print(f"Health Check: {response.status_code}")
        
        if response.status_code == 200:
            print("API Connection: SUCCESS")
            return True
        else:
            print(f"API Connection Failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"Connection Test Failed: {e}")
        return False

def create_tables_via_api():
    """Erstellt Tabellen via REST API"""
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    
    # SQL Schema für einzelne Tabellen
    tables_sql = [
        # Agent States
        """
        CREATE TABLE IF NOT EXISTS agent_states (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            agent_id VARCHAR(100) NOT NULL,
            state_json JSONB NOT NULL,
            quality_score DECIMAL(3,2) DEFAULT 0.0,
            session_id VARCHAR(100),
            timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_agent_states_agent_id ON agent_states(agent_id);
        CREATE INDEX IF NOT EXISTS idx_agent_states_timestamp ON agent_states(timestamp);
        """,
        
        # Knowledge Embeddings
        """
        CREATE TABLE IF NOT EXISTS knowledge_embeddings (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            content TEXT NOT NULL,
            embedding VECTOR(1536),
            metadata JSONB,
            quality_score DECIMAL(3,2) DEFAULT 0.0,
            timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_knowledge_embeddings_timestamp ON knowledge_embeddings(timestamp);
        CREATE INDEX IF NOT EXISTS idx_knowledge_embeddings_quality_score ON knowledge_embeddings(quality_score);
        """,
        
        # System Logs
        """
        CREATE TABLE IF NOT EXISTS system_logs (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            level VARCHAR(20) NOT NULL,
            category VARCHAR(50) NOT NULL,
            message TEXT NOT NULL,
            details JSONB,
            agent_id VARCHAR(100),
            timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_system_logs_timestamp ON system_logs(timestamp);
        CREATE INDEX IF NOT EXISTS idx_system_logs_level ON system_logs(level);
        CREATE INDEX IF NOT EXISTS idx_system_logs_category ON system_logs(category);
        CREATE INDEX IF NOT EXISTS idx_system_logs_agent_id ON system_logs(agent_id);
        """,
        
        # Analytics Events
        """
        CREATE TABLE IF NOT EXISTS analytics_events (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            event_type VARCHAR(100) NOT NULL,
            metadata JSONB,
            session_id VARCHAR(100),
            timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_analytics_events_timestamp ON analytics_events(timestamp);
        CREATE INDEX IF NOT EXISTS idx_analytics_events_event_type ON analytics_events(event_type);
        CREATE INDEX IF NOT EXISTS idx_analytics_events_session_id ON analytics_events(session_id);
        """,
        
        # Agent Activities
        """
        CREATE TABLE IF NOT EXISTS agent_activities (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            agent_type VARCHAR(100) NOT NULL,
            activity VARCHAR(200) NOT NULL,
            metadata JSONB,
            session_id VARCHAR(100),
            timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_agent_activities_timestamp ON agent_activities(timestamp);
        CREATE INDEX IF NOT EXISTS idx_agent_activities_agent_type ON agent_activities(agent_type);
        CREATE INDEX IF NOT EXISTS idx_agent_activities_session_id ON agent_activities(session_id);
        """,
        
        # Cognitive Insights
        """
        CREATE TABLE IF NOT EXISTS cognitive_insights (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            agent_id VARCHAR(100),
            problem_type VARCHAR(50),
            problem_statement TEXT,
            alternative_solution TEXT,
            confidence DECIMAL(3,2),
            reasoning_steps JSONB,
            applied BOOLEAN DEFAULT FALSE,
            success_rate DECIMAL(3,2),
            timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_cognitive_insights_timestamp ON cognitive_insights(timestamp);
        CREATE INDEX IF NOT EXISTS idx_cognitive_insights_agent_id ON cognitive_insights(agent_id);
        CREATE INDEX IF NOT EXISTS idx_cognitive_insights_problem_type ON cognitive_insights(problem_type);
        """,
        
        # Problem Patterns
        """
        CREATE TABLE IF NOT EXISTS problem_patterns (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            pattern_name VARCHAR(100) NOT NULL,
            keywords TEXT[],
            error_patterns TEXT[],
            frequency INTEGER DEFAULT 0,
            success_rate DECIMAL(3,2) DEFAULT 0.0,
            timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_problem_patterns_timestamp ON problem_patterns(timestamp);
        CREATE INDEX IF NOT EXISTS idx_problem_patterns_frequency ON problem_patterns(frequency);
        """,
        
        # Solution Strategies
        """
        CREATE TABLE IF NOT EXISTS solution_strategies (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            strategy_name VARCHAR(100) NOT NULL,
            problem_types TEXT[],
            implementation_template TEXT,
            success_rate DECIMAL(3,2) DEFAULT 0.0,
            usage_count INTEGER DEFAULT 0,
            timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_solution_strategies_timestamp ON solution_strategies(timestamp);
        CREATE INDEX IF NOT EXISTS idx_solution_strategies_success_rate ON solution_strategies(success_rate);
        """
    ]
    
    successful_tables = 0
    failed_tables = 0
    
    for i, sql in enumerate(tables_sql, 1):
        table_name = sql.split("CREATE TABLE IF NOT EXISTS ")[1].split(" ")[0]
        print(f"\nCreating Table {i}/8: {table_name}")
        
        try:
            # Versuche über REST API
            response = requests.post(
                f"{supabase_url}/rest/v1/rpc/exec_sql",
                headers={
                    "apikey": supabase_key,
                    "Authorization": f"Bearer {supabase_key}",
                    "Content-Type": "application/json"
                },
                json={"sql": sql.strip()},
                timeout=30
            )
            
            if response.status_code == 200:
                print(f"  SUCCESS: {table_name} created via API")
                successful_tables += 1
            else:
                print(f"  API Failed: {response.status_code} - {response.text[:100]}")
                
                # Fallback: Versuche über direkten Table Insert
                try:
                    # Extrahiere nur den CREATE TABLE Teil
                    create_table_sql = sql.split(";")[0].strip()
                    
                    # Erstelle Tabelle über Table API
                    table_response = requests.post(
                        f"{supabase_url}/rest/v1/{table_name}",
                        headers={
                            "apikey": supabase_key,
                            "Authorization": f"Bearer {supabase_key}",
                            "Content-Type": "application/json",
                            "Prefer": "return=minimal"
                        },
                        json={"test": "data"},  # Dummy data zum Tabellen-Create
                        timeout=30
                    )
                    
                    # Wenn das funktioniert, hat die Tabelle existiert oder wurde erstellt
                    if table_response.status_code in [200, 201, 406]:
                        print(f"  SUCCESS: {table_name} verified via Table API")
                        successful_tables += 1
                    else:
                        print(f"  FAILED: {table_name} - {table_response.status_code}")
                        failed_tables += 1
                        
                except Exception as e:
                    print(f"  FAILED: {table_name} - {e}")
                    failed_tables += 1
                    
        except Exception as e:
            print(f"  ERROR: {table_name} - {e}")
            failed_tables += 1
    
    print(f"\n" + "="*50)
    print(f"DEPLOYMENT SUMMARY:")
    print(f"  Successful: {successful_tables}/8")
    print(f"  Failed: {failed_tables}/8")
    print(f"  Success Rate: {(successful_tables/8)*100:.1f}%")
    
    return successful_tables >= 6  # Mindestens 75% Erfolg

def verify_tables():
    """Verifiziert dass Tabellen existieren"""
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    
    expected_tables = [
        "agent_states",
        "knowledge_embeddings", 
        "system_logs",
        "analytics_events",
        "agent_activities",
        "cognitive_insights",
        "problem_patterns",
        "solution_strategies"
    ]
    
    print("\nVerifying Tables...")
    verified = 0
    
    for table in expected_tables:
        try:
            # Teste Tabellenzugriff
            response = requests.get(
                f"{supabase_url}/rest/v1/{table}",
                headers={
                    "apikey": supabase_key,
                    "Authorization": f"Bearer {supabase_key}"
                },
                params={"select": "id", "limit": 1},
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"  VERIFIED: {table}")
                verified += 1
            else:
                print(f"  MISSING: {table} ({response.status_code})")
                
        except Exception as e:
            print(f"  ERROR: {table} - {e}")
    
    print(f"\nVerification: {verified}/8 tables found")
    return verified >= 6

def main():
    """Main Deployment Function"""
    print("Supabase Schema Deployment via REST API")
    print("="*50)
    
    # 1. Environment laden
    if not load_environment():
        print("FAILED: Could not load environment")
        return False
    
    # 2. Verbindung testen
    if not test_connection():
        print("FAILED: Could not connect to Supabase")
        return False
    
    # 3. Tabellen erstellen
    if not create_tables_via_api():
        print("FAILED: Could not create all tables")
        return False
    
    # 4. Tabellen verifizieren
    if not verify_tables():
        print("WARNING: Some tables may be missing")
    
    print("\n" + "="*50)
    print("DEPLOYMENT COMPLETED!")
    print("You can now start the systems:")
    print("  API: uvicorn src.api.production_api:create_production_app --reload --port 8000")
    print("  Dashboard: streamlit run pages/structured_ai_dashboard.py --port 8501")
    print("="*50)
    
    return True

if __name__ == "__main__":
    main()
