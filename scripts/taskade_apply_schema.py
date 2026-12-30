#!/usr/bin/env python3
"""Taskade Schema-Anwendung: prueft Tabellen-Existenz in Supabase und leitet an."""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.resolve()))
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")
from supabase import create_client

TABLES = ["teams","team_members","projects","tasks","ai_interactions","performance_metrics"]
SQL_PATH = Path("taskade-clone/supabase_schema.sql").resolve()

client = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
missing = []
for t in TABLES:
    try:
        client.table(t).select("id").limit(1).execute()
        print(f"  ✅ {t:20s} LIVE")
    except Exception:
        missing.append(t)
        print(f"  ❌ {t:20s} FEHLT")
print()
if missing:
    print("Auszufuehren im Supabase SQL-Editor (Copy & Paste):")
    print(f"  {SQL_PATH}")
    print("Danach dieses Skript erneut starten.")
    sys.exit(1)
print("Alle Taskade-Tabellen vorhanden.")
