#!/usr/bin/env python3
"""
Standalone Security Skill Creator - Fixes RLS issues without complex dependencies.
"""

import json
import sys
from pathlib import Path
from datetime import datetime

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


def create_rls_security_skill():
    """Create a security skill for fixing RLS disabled issues."""

    skill = {
        "skill_name": "Fix Row Level Security (RLS) Disabled",
        "category": "security",
        "severity": "critical",
        "source": "supabase_security_email",
        "tags": ["rls", "row_level_security", "supabase", "postgresql", "access_control"],
        "problem_description": {
            "issue_type": "rls_disabled_in_public",
            "title": "Table publicly accessible - RLS not enabled",
            "description": "Row Level Security (RLS) is not enabled on a table that is in a schema exposed to PostgREST/public API. Because PostgREST exposes DB tables directly over HTTP, an exposed table without RLS can allow unauthorized reads/updates/deletes by authenticated or anonymous clients.",
            "risk_level": "CRITICAL",
            "affected_components": ["database", "supabase", "postgrest", "api"],
            "cvss_score": 7.5,
        },
        "solution": {
            "title": "Enable RLS and create policies",
            "description": "Enable Row Level Security on affected tables and create appropriate access policies",
            "sql_commands": [
                "-- 1) Enable RLS on the affected table",
                "ALTER TABLE {table_name} ENABLE ROW LEVEL SECURITY;",
                "",
                "-- 2) Create policy to allow users to SELECT only their own data",
                "CREATE POLICY \"{table_name}_select_policy\" ON {table_name}",
                "  FOR SELECT TO authenticated",
                "  USING (auth.uid() = user_id);",
                "",
                "-- 3) Create policy for INSERT (users can only insert their own data)",
                "CREATE POLICY \"{table_name}_insert_policy\" ON {table_name}",
                "  FOR INSERT TO authenticated",
                "  WITH CHECK (auth.uid() = user_id);",
                "",
                "-- 4) Create policy for UPDATE (users can only update their own data)",
                "CREATE POLICY \"{table_name}_update_policy\" ON {table_name}",
                "  FOR UPDATE TO authenticated",
                "  USING (auth.uid() = user_id)",
                "  WITH CHECK (auth.uid() = user_id);",
                "",
                "-- 5) Create policy for DELETE (users can only delete their own data)",
                "CREATE POLICY \"{table_name}_delete_policy\" ON {table_name}",
                "  FOR DELETE TO authenticated",
                "  USING (auth.uid() = user_id);",
            ],
            "automation_possible": True,
            "estimated_fix_time": "15-30 minutes",
        },
        "verification": {
            "title": "Verify RLS is properly configured",
            "steps": [
                "Check RLS is enabled: SELECT relname, relrowsecurity FROM pg_class WHERE relname = '{table_name}';",
                "List all policies: SELECT * FROM pg_policies WHERE tablename = '{table_name}';",
                "Test with authenticated user (should see only own data)",
                "Test with anonymous user (should see no data)",
                "Verify API returns 401/403 for unauthorized access attempts",
            ],
            "automation_possible": True,
        },
        "prevention": {
            "title": "Prevent future RLS issues",
            "measures": [
                "Enable RLS by default on all new tables in public schema",
                "Add RLS checks to database migration scripts",
                "Implement pre-deployment security scan",
                "Set up automated security monitoring (Supabase Security Advisor)",
                "Document RLS requirements in developer guidelines",
                "Use database triggers to enforce RLS on table creation",
            ],
            "automation_possible": True,
        },
        "timestamp": datetime.now().isoformat(),
    }

    return skill


def save_security_skill(skill: dict):
    """Save the security skill to the knowledge base."""

    # Ensure knowledge base directory exists
    kb_dir = PROJECT_ROOT / ".mission_data"
    kb_dir.mkdir(exist_ok=True)

    kb_path = kb_dir / "knowledge_base.json"

    # Load existing knowledge base or create new
    if kb_path.exists():
        with open(kb_path, "r", encoding="utf-8") as f:
            kb = json.load(f)
    else:
        kb = {}

    # Ensure security_skills key exists
    if "security_skills" not in kb:
        kb["security_skills"] = []

    # Check if skill already exists
    existing = False
    for i, existing_skill in enumerate(kb["security_skills"]):
        if existing_skill.get("skill_name") == skill["skill_name"]:
            # Update existing skill
            kb["security_skills"][i] = skill
            existing = True
            break

    if not existing:
        kb["security_skills"].append(skill)

    # Save updated knowledge base
    with open(kb_path, "w", encoding="utf-8") as f:
        json.dump(kb, f, indent=2, ensure_ascii=False)

    return kb_path


def main():
    """Main entry point."""
    print("🛡️ Creating Security Skill for RLS Issues...")
    print("=" * 50)

    # Create the skill
    skill = create_rls_security_skill()

    # Save to knowledge base
    kb_path = save_security_skill(skill)

    print(f"✅ Security Skill Created: {skill['skill_name']}")
    print(f"   Severity: {skill['severity'].upper()}")
    print(f"   Category: {skill['category']}")
    print(f"   Tags: {', '.join(skill['tags'])}")
    print(f"\n📁 Saved to: {kb_path}")

    # Show solution summary
    print(f"\n🔧 Solution Summary:")
    print(f"   {skill['solution']['title']}")
    print(f"   Fix Time: {skill['solution']['estimated_fix_time']}")
    print(f"   Automation: {'Yes' if skill['solution']['automation_possible'] else 'No'}")

    # Show SQL commands count
    sql_count = len([cmd for cmd in skill['solution']['sql_commands'] if cmd.strip() and not cmd.strip().startswith('--')])
    print(f"   SQL Commands: {sql_count}")

    print("\n🎉 Security Skill successfully saved to knowledge base!")
    print("   The Security Agent can now autonomously fix RLS issues.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
