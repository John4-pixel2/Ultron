#!/usr/bin/env python3
"""
Startup Health Check - verify environment before launching agents.

Run:  python scripts/health_check.py

Checks:
  1. Python version and venv
  2. GROQ_API_KEY present
  3. Groq models available
  4. Default model in available list
  5. Critical imports
  6. Project root marker

Exit code 0 = all checks passed, 1 = warnings, 2 = critical failures.
"""
import os
import sys
from pathlib import Path

# Ensure project root is in path
sys.path.insert(0, str(Path(__file__).parent.parent.resolve()))
from dotenv import load_dotenv

load_dotenv(Path(".env"))

FAIL = 0
WARN = 0

def ok(msg):
    print(f"  ✅ {msg}")

def warn(msg):
    global WARN
    WARN += 1
    print(f"  ⚠️  {msg}")

def fail(msg):
    global FAIL
    FAIL += 1
    print(f"  ❌ {msg}")

print("=" * 60)
print("  STARTUP HEALTH CHECK")
print("=" * 60)
print()

# 1. Python and venv
print("1. Python Environment")
print(f"  Python: {sys.version.split()[0]}")
print(f"  Executable: {sys.executable}")
if "venv" in sys.executable or ".venv" in sys.executable:
    ok("Virtual environment active")
else:
    warn("Not running in a venv — activate with: source venv/bin/activate")
print()

# 2. GROQ_API_KEY
print("2. API Keys")
groq_key = os.getenv("GROQ_API_KEY")
if groq_key:
    ok(f"GROQ_API_KEY set (prefix: {groq_key[:8]}...)")
else:
    fail("GROQ_API_KEY not set — Groq provider will not work")
print()

# 3. Groq models
print("3. Groq Model Availability")
available_models = []
if groq_key:
    try:
        import httpx
        resp = httpx.get(
            "https://api.groq.com/openai/v1/models",
            headers={"Authorization": f"Bearer {groq_key}"},
            timeout=10,
        )
        resp.raise_for_status()
        available_models = [m["id"] for m in resp.json().get("data", [])]
        ok(f"{len(available_models)} models available")
    except Exception as e:
        fail(f"Cannot list Groq models: {e}")
else:
    warn("Skipped (no API key)")
print()

# 4. Default model check
print("4. Default Model Check")
if available_models:
    chain = ["qwen/qwen3.8-27b", "openai/gpt-oss-120b", "openai/gpt-oss-20b"]
    found = None
    for m in chain:
        if m in available_models:
            found = m
            break
    if found:
        ok(f"Chain model available: {found}")
    else:
        warn(f"No chain model available. Available: {available_models[:3]}")
print()

# 5. Critical imports
print("5. Critical Imports")
imports_to_check = [
    ("src.ai.unified_llm_client", "UnifiedLLMClient"),
    ("src.core.agents.master_sommelier_agent", "MasterSommelierAgent"),
    ("src.core.agents.miss_lou_agent", "MissLouAgent"),
    ("src.tools.validation_request_system", "ValidationRequestSystem"),
]
for mod_name, cls_name in imports_to_check:
    try:
        mod = __import__(mod_name, fromlist=[cls_name])
        getattr(mod, cls_name)
        ok(f"{mod_name}.{cls_name}")
    except Exception as e:
        warn(f"{mod_name}.{cls_name}: {e}")
print()

# 6. Project structure
print("6. Project Structure")
root = Path(".")
checks = [
    ("src/ai/agent_factory.py", "AgentFactory"),
    ("src/ai/unified_llm_client.py", "UnifiedLLMClient"),
    ("src/core/agents/master_sommelier_agent.py", "MasterSommelierAgent"),
    ("ask_cli.py", "CLI entry point"),
]
for filepath, desc in checks:
    if (root / filepath).exists():
        ok(f"{filepath} ({desc})")
    else:
        fail(f"{filepath} missing ({desc})")
print()


# 7. Supabase Connection
print("7. Supabase Connection")
supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_KEY")
if supabase_url and supabase_key:
    try:
        from supabase import create_client
        client = create_client(supabase_url, supabase_key)
        result = client.table("agent_activities").select("*").limit(1).execute()
        ok(f"Supabase connected, agent_activities: {len(result.data)} sample returned")
        # Check if websockets.asyncio is available (needed for realtime)
        try:
            import websockets.asyncio
            ok("websockets.asyncio available (realtime enabled)")
        except ImportError:
            warn("websockets.asyncio missing — upgrade: pip install websockets==13.1")
    except Exception as e:
        fail(f"Supabase connection failed: {e}")
else:
    warn("SUPABASE_URL/SUPABASE_KEY not set — learning disabled")
print()


# 8. Reflective Analyzer (Learning from past activities)
print("8. Reflective Analyzer")
try:
    from src.ai.reflective_analyzer_agent import ReflectiveAnalyzerAgent
    analyzer = ReflectiveAnalyzerAgent()
    if analyzer.is_available():
        health = analyzer.get_system_health()
        ok(f"Analyzer connected — {health['total_activities']} activities, "
           f"{health['successes']} successes, {health['failures']} failures")
        if health.get('simulation_mode_count', 0) > 5:
            warn(f"{health['simulation_mode_count']} activities in simulation mode")
        recs = analyzer.get_recommendations()
        for r in recs[:3]:
            print(f"     {r}")
    else:
        warn("Analyzer not connected — learning disabled")
except Exception as e:
    warn(f"Analyzer check failed: {e}")
print()

# Summary
print("=" * 60)
if FAIL > 0:
    print(f"  ❌ {FAIL} critical failure(s), {WARN} warning(s)")
    print("  FIX critical failures before launching agents.")
    sys.exit(2)
elif WARN > 0:
    print(f"  ⚠️  {WARN} warning(s) — agents may run in limited mode")
    sys.exit(1)
else:
    print("  ✅ All checks passed — ready to launch")
    sys.exit(0)
print("=" * 60)
