"""
Script to teach the AI system about Supabase Security (RLS) from a report.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    from dotenv import load_dotenv
    # Load environment variables
    load_dotenv(PROJECT_ROOT / ".env")
except ImportError:
    pass  # dotenv not installed, skip loading env vars

from src.ai.knowledge.harvester import HarvesterAgent
from src.ai.knowledge.knowledge_manager import KnowledgeManager

SECURITY_REPORT_CONTENT = """
Subject: These errors require your attention immediately

Hello John4-pixel2,

We detected security vulnerabilities in 1 of your projects that could expose your data to unauthorized access. This is your weekly reminder to review and fix these issues.

Without action, these vulnerabilities could allow unauthorized users to read or modify your data. We have a robust set of security checks which you can read about in our docs.

Report created [22 Feb 2026].
Project: John4-pixel2's Project
ID: ffzmgcajavqkmhizgqzq
3 error(s)

Issue: RLS Disabled: accounts
Table: public.accounts (schema: public)
Problem: Row Level Security (RLS) is not enabled on a table that is in a schema exposed to PostgREST/public API. Because PostgREST exposes DB tables directly over HTTP, an exposed table without RLS can allow unauthorized reads/updates/deletes by authenticated or anonymous clients.

Recommended fixes (ordered, minimal to complete):
1. Enable RLS on the table
Action: ALTER TABLE public.accounts ENABLE ROW LEVEL SECURITY;
Effect: Immediately switches the table to RLS mode (access denied until policies exist).

2. Add strong, operation-specific policies
For typical user-owned accounts, add policies referencing auth.uid() to restrict access to the owner:
SELECT policy (USING) so users only read their own row.
INSERT policy (WITH CHECK) to ensure inserted rows are attributed to the inserting user.
UPDATE policy (USING + WITH CHECK) so updates only affect the owner and cannot change ownership.

Example SQL:
-- 1) enable RLS
ALTER TABLE public.accounts ENABLE ROW LEVEL SECURITY;

-- 2) allow users to SELECT only their own account
CREATE POLICY "accounts_select_by_owner"
  ON public.accounts
  FOR SELECT
  TO authenticated
  USING ((SELECT auth.uid()) = owner_id);
"""


async def learn_security():
    print("🛡️ Learning from Security Report...")

    harvester = HarvesterAgent(PROJECT_ROOT)
    km = KnowledgeManager(PROJECT_ROOT)

    # We use distill_insight directly since we have the content string, not a URL
    print("⚗️  Distilling insights...")
    insight = await harvester.distill_insight(
        SECURITY_REPORT_CONTENT, "Supabase Security Email"
    )

    # Store as a specific "Security Skill"
    skill_entry = {
        "skill_name": "Fix Row Level Security (RLS) Disabled",
        "category": "security",
        "severity": "high",
        "source": "supabase_security_email",
        "insight": insight,
        "timestamp": "2026-02-22T00:00:00",  # From report
    }

    # Save to KB
    kb = km._load_kb()
    if "security_skills" not in kb:
        kb["security_skills"] = []
    kb["security_skills"].append(skill_entry)
    km._save_kb(kb)

    print("✅ Security Skill Learned: Fix RLS Disabled")
    print(json.dumps(insight, indent=2))


if __name__ == "__main__":
    import json

    asyncio.run(learn_security())
