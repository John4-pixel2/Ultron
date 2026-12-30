#!/usr/bin/env python3
"""
System Health Check — Entwicklungsprozess-Metriken auf einen Blick.

Prüft:
  1. Syntax-Lint (alle .py parsen)
  2. Audit-Registry (Einträge, letzter Update)
  3. Inventuren (Frische vs. git)
  4. Supabase-Erreichbarkeit
  5. Git-Status (uncommitted changes)

Aufruf: .venv/bin/python scripts/system_health.py
"""
import json
import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
os.chdir(PROJECT_ROOT)

# .env laden (SUPABASE_URL etc.)
env_path = PROJECT_ROOT / ".env"
if env_path.exists():
    for line in env_path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def check_syntax() -> tuple[bool, str]:
    result = subprocess.run(
        [sys.executable, "scripts/syntax_lint.py"],
        capture_output=True, text=True, timeout=120,
    )
    ok = result.returncode == 0
    detail = result.stdout.strip().splitlines()[-1] if result.stdout.strip() else "?"
    return ok, detail


def check_audit() -> tuple[bool, str]:
    path = PROJECT_ROOT / ".system_audit_registry.json"
    if not path.exists():
        return False, "Registry fehlt"
    data = json.loads(path.read_text())
    entries = data.get("metadata", {}).get("total_entries", 0)
    mtime = datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
    return True, f"{entries} Einträge, zuletzt {mtime}"


def check_inventories() -> str:
    parts = []
    for name in ["project_inventory", "agent_inventory"]:
        path = PROJECT_ROOT / "data" / f"{name}.json"
        if path.exists():
            age_h = (time.time() - path.stat().st_mtime) / 3600
            parts.append(f"{name}: {age_h:.0f}h alt")
        else:
            parts.append(f"{name}: FEHLT")
    return ", ".join(parts)


def check_supabase() -> tuple[bool, str]:
    url = os.environ.get("SUPABASE_URL", "")
    if not url:
        return False, "SUPABASE_URL nicht gesetzt"
    try:
        req = urllib.request.Request(f"{url}/rest/v1/", method="GET")
        urllib.request.urlopen(req, timeout=8)
        return True, "erreichbar"
    except urllib.error.HTTPError as e:
        return True, f"erreichbar (HTTP {e.code} = Auth ok)"
    except Exception as e:
        return False, f"nicht erreichbar: {type(e).__name__}"


def check_git() -> str:
    result = subprocess.run(
        ["git", "status", "--porcelain"], capture_output=True, text=True, timeout=15
    )
    changed = len([l for l in result.stdout.splitlines() if l.strip()])
    return f"{changed} uncommitted changes"


def main():
    print("=" * 60)
    print("  SYSTEM HEALTH CHECK — Master Sommelier Projekt")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    checks = []

    ok, detail = check_syntax()
    checks.append(("Syntax-Lint", ok, detail))

    ok, detail = check_audit()
    checks.append(("Audit-Registry", ok, detail))

    inv = check_inventories()
    checks.append(("Inventuren", "FEHLT" not in inv, inv))

    ok, detail = check_supabase()
    checks.append(("Supabase", ok, detail))

    git_info = check_git()
    checks.append(("Git", True, git_info))

    for name, ok, detail in checks:
        icon = "✅" if ok else "❌"
        print(f"  {icon} {name:<16} {detail}")

    failed = [c for c in checks if not c[1]]
    print("=" * 60)
    if failed:
        print(f"  ⚠️  {len(failed)} Check(s) fehlgeschlagen: {', '.join(c[0] for c in failed)}")
        sys.exit(1)
    print("  ✅ Alle Checks bestanden")
    sys.exit(0)


if __name__ == "__main__":
    main()
