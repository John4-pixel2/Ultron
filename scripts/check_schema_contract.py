#!/usr/bin/env python3
"""
Schema Contract Check — detects drift between schema_registry.yaml
and the live Supabase project (via PostgREST introspection).

Usage:
    python3 scripts/check_schema_contract.py          # human-readable report
    python3 scripts/check_schema_contract.py --ci     # exit 1 on drift (CI mode)
"""

import json
import os
import sys
import urllib.request
import urllib.error
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent.parent
REGISTRY_PATH = PROJECT_ROOT / "schema_registry.yaml"


def load_registry() -> dict:
    if yaml is None:
        # Minimal fallback: parse the yaml manually is fragile — require pyyaml
        print("❌ pyyaml not installed: pip install pyyaml")
        sys.exit(2)
    with open(REGISTRY_PATH) as f:
        return yaml.safe_load(f)


def fetch_live_tables(url: str, key: str) -> set:
    """Get exposed table names via PostgREST OpenAPI introspection."""
    req = urllib.request.Request(
        f"{url}/rest/v1/",
        headers={"apikey": key, "Authorization": f"Bearer {key}"},
    )
    spec = json.loads(urllib.request.urlopen(req, timeout=15).read())
    return {
        p.strip("/")
        for p in spec["paths"].keys()
        if p != "/" and not p.startswith("/rpc/")
    }


def main() -> int:
    ci_mode = "--ci" in sys.argv
    load_dotenv(PROJECT_ROOT / ".env")

    url = os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        print("❌ SUPABASE_URL / SUPABASE_KEY not set")
        return 2

    registry = load_registry()
    expected = {t["name"]: t for t in registry.get("tables", [])}

    print("🔍 Fetching live schema from PostgREST...")
    try:
        live = fetch_live_tables(url, key)
    except Exception as e:
        print(f"❌ Could not reach Supabase: {e}")
        return 2

    live_tables = {t for t in live if not t.startswith("rpc/")}
    live_rpcs = {t[5:] for t in live if t.startswith("rpc/")}

    missing_in_db = []   # expected but not live
    unexpected_in_db = []  # live but not in registry
    rls_gaps = []        # verified tables without repo policy

    for name, meta in expected.items():
        if name not in live_tables:
            missing_in_db.append((name, meta))
        elif meta.get("rls_policy_in_repo") is False:
            rls_gaps.append(name)

    for name in sorted(live_tables - set(expected.keys())):
        unexpected_in_db.append(name)

    # --- Report ---
    print(f"\n📊 Schema Contract Report")
    print(f"   Expected tables: {len(expected)}")
    print(f"   Live tables:     {len(live_tables)}")
    print()

    drift = False

    if missing_in_db:
        drift = True
        print(f"🔴 MISSING in live DB ({len(missing_in_db)}):")
        for name, meta in missing_in_db:
            used_by = meta.get("used_by", "?")
            print(f"   - {name:30} used_by: {used_by}")
        print()

    if unexpected_in_db:
        drift = True
        print(f"🟡 UNEXPECTED in live DB ({len(unexpected_in_db)}):")
        for name in unexpected_in_db:
            print(f"   - {name}")
        print()

    if rls_gaps:
        print(f"🟠 RLS POLICY GAP in repo ({len(rls_gaps)}):")
        for name in rls_gaps:
            print(f"   - {name}")
        print("   → Add policies or set rls_policy_in_repo: true in schema_registry.yaml")
        print()

    # RPC check
    expected_rpcs = {r["name"] for r in registry.get("rpcs", [])}
    missing_rpcs = expected_rpcs - live_rpcs
    if missing_rpcs:
        drift = True
        print(f"🔴 MISSING RPCs: {sorted(missing_rpcs)}\n")

    if not drift:
        print("✅ No schema drift detected — registry matches live DB")
        return 0

    if ci_mode:
        print("❌ CI mode: drift detected, failing")
        return 1

    print("⚠️  Drift detected — update schema_registry.yaml or fix the DB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
