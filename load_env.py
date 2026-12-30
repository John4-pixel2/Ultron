#!/usr/bin/env python3
"""
Environment Loader Script

Lädt die .env Datei korrekt und zeigt die gefundenen Credentials.
"""

import os
from pathlib import Path

def load_env_file(env_path: str = ".env"):
    """Lädt die .env Datei und setzt die Umgebungsvariablen"""
    env_file = Path(env_path)
    
    if not env_file.exists():
        print(f"ERROR: {env_path} nicht gefunden!")
        return False
    
    print(f"Loading {env_path}...")
    
    with open(env_file, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip().strip('\'"')  # Quotes entfernen
                
                # Umgebungsvariable setzen
                os.environ[key] = value
                print(f"  {key}: {'***' if 'KEY' in key else value[:30]}...")
    
    return True

def check_credentials():
    """Prüft die wichtigen Credentials"""
    print("\n" + "="*50)
    print("CREDENTIALS STATUS:")
    print("="*50)
    
    # Supabase
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    supabase_service_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    
    print(f"SUPABASE_URL: {'SET' if supabase_url else 'NOT FOUND'}")
    if supabase_url:
        print(f"  URL: {supabase_url}")
    
    print(f"SUPABASE_KEY: {'SET' if supabase_key else 'NOT FOUND'}")
    if supabase_key:
        print(f"  Key: {supabase_key[:20]}...")
    
    print(f"SUPABASE_SERVICE_ROLE_KEY: {'SET' if supabase_service_key else 'NOT FOUND'}")
    if supabase_service_key:
        print(f"  Key: {supabase_service_key[:20]}...")
    
    # Groq
    groq_key = os.getenv("GROQ_API_KEY")
    print(f"GROQ_API_KEY: {'SET' if groq_key else 'NOT FOUND'}")
    if groq_key:
        print(f"  Key: {groq_key[:20]}...")
    
    # Status
    print("\n" + "="*50)
    print("CONNECTION STATUS:")
    print("="*50)
    
    if supabase_url and supabase_key:
        print("SUPABASE: READY")
    else:
        print("SUPABASE: NOT READY")
    
    if groq_key:
        print("GROQ: READY")
    else:
        print("GROQ: NOT READY")
    
    return supabase_url and supabase_key

def test_supabase_connection():
    """Testet die Supabase Verbindung"""
    try:
        from supabase import create_client
        
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_KEY")
        
        if not supabase_url or not supabase_key:
            print("Cannot test: Missing credentials")
            return False
        
        print(f"\nTesting connection to: {supabase_url}")
        client = create_client(supabase_url, supabase_key)
        
        # Test query
        response = client.from_('pg_catalog.pg_tables').select('tablename').limit(1).execute()
        print("CONNECTION: SUCCESS")
        return True
        
    except ImportError:
        print("Cannot test: supabase module not installed")
        return False
    except Exception as e:
        print(f"CONNECTION: FAILED - {e}")
        return False

if __name__ == "__main__":
    # Environment laden
    if load_env_file():
        # Credentials prüfen
        if check_credentials():
            # Verbindung testen
            test_supabase_connection()
        else:
            print("\nPlease check your .env file and add missing credentials!")
    else:
        print("Failed to load environment!")
