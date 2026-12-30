#!/usr/bin/env python3
"""
💡 Proposer Agent - Self-Improving Swarm
Generates concrete improvement proposals from analyzed opportunities
"""

import asyncio
import json
import re
import shlex
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

from swarm.types import (
    AnalysisResult, ImprovementProposal, CodeChange, 
    RecommendationAction, PatternType
)


class ProposerAgent:
    """
    💡 Proposer - Der Ideengeber
    
    Generates concrete improvement proposals:
    - Code changes (add/modify/delete)
    - Test scenarios
    - Rollback plans
    - Human approval requirements
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
    
    async def generate_proposal(self, analysis: AnalysisResult) -> Optional[ImprovementProposal]:
        """
        Turn analysis into actionable proposal
        
        Returns None if recommendation is to monitor or abandon
        """
        if analysis.recommendation.action == RecommendationAction.ABANDON:
            return None
        
        if analysis.recommendation.action == RecommendationAction.MONITOR:
            return self._generate_monitoring_proposal(analysis)
        
        if analysis.recommendation.action == RecommendationAction.PROTOTYPE:
            return await self._generate_prototype_proposal(analysis)
        
        if analysis.recommendation.action == RecommendationAction.IMPLEMENT:
            return await self._generate_implementation_proposal(analysis)
        
        return None
    
    async def generate_all(self, analyses: List[AnalysisResult]) -> List[ImprovementProposal]:
        """Generate proposals for all actionable analyses"""
        proposals = []
        for analysis in analyses:
            proposal = await self.generate_proposal(analysis)
            if proposal:
                proposals.append(proposal)
        return proposals
    
    async def _generate_implementation_proposal(self, analysis: AnalysisResult) -> ImprovementProposal:
        """Generate full implementation proposal for high-confidence opportunities"""
        pattern = analysis.pattern
        title = self._generate_title(pattern)
        changes = self._generate_changes_for_pattern(pattern, analysis)
        tests = self._generate_tests(pattern, changes)
        rollback = self._generate_rollback_plan(pattern, changes)
        needs_approval = self._needs_human_approval(analysis)
        
        return ImprovementProposal(
            title=title,
            description=self._generate_description(pattern, analysis),
            changes=changes,
            tests=tests,
            rollback_plan=rollback,
            human_approval_required=needs_approval,
            estimated_effort_hours=analysis.recommendation.effort_estimate_hours,
            expected_roi=analysis.recommendation.expected_roi,
            analysis_reference=analysis
        )
    
    async def _generate_prototype_proposal(self, analysis: AnalysisResult) -> ImprovementProposal:
        """Generate prototype/MVP proposal for medium-confidence opportunities"""
        pattern = analysis.pattern
        title = f"[PROTOTYPE] {self._generate_title(pattern)}"
        changes = self._generate_mvp_changes(pattern, analysis)
        tests = self._generate_tests(pattern, changes)
        rollback = self._generate_rollback_plan(pattern, changes)
        
        return ImprovementProposal(
            title=title,
            description=self._generate_description(pattern, analysis) + "\n\n🧪 This is a prototype/MVP implementation.",
            changes=changes,
            tests=tests,
            rollback_plan=rollback,
            human_approval_required=True,
            estimated_effort_hours=analysis.recommendation.effort_estimate_hours,
            expected_roi=analysis.recommendation.expected_roi * 0.5,
            analysis_reference=analysis
        )
    
    def _generate_monitoring_proposal(self, analysis: AnalysisResult) -> ImprovementProposal:
        """Generate monitoring proposal (observation without code changes)"""
        pattern = analysis.pattern
        return ImprovementProposal(
            title=f"[MONITOR] {self._generate_title(pattern)}",
            description=f"Monitor this pattern before implementing automation:\n\n{pattern.description}",
            changes=[],
            tests=[f"Monitor {pattern.pattern_type.value} for {7} days"],
            rollback_plan="N/A - No changes to roll back",
            human_approval_required=False,
            estimated_effort_hours=0.5,
            expected_roi=0,
            analysis_reference=analysis
        )
    
    def _get_rls_table(self, pattern) -> Optional[str]:
        """Return the table name when this pattern is an RLS audit finding."""
        metadata = getattr(pattern, "metadata", None) or {}
        if metadata.get("rls_table"):
            return str(metadata["rls_table"])
        description = getattr(pattern, "description", "") or ""
        if "rls" in description.lower() and "needs policy review" in description.lower():
            match = re.search(r"table\s+'([a-z_][a-z0-9_]*)'", description)
            if match:
                return match.group(1)
        return None

    def _generate_title(self, pattern: PatternType) -> str:
        """Generate a concise, descriptive title"""
        rls_table = self._get_rls_table(pattern)
        if rls_table:
            return f"Enable RLS for table '{rls_table}'"

        pattern_type_map = {
            PatternType.REPETITIVE_COMMAND: "Automate",
            PatternType.HIGH_LATENCY: "Optimize",
            PatternType.ERROR_PRONE: "Add Validation for",
            PatternType.RESOURCE_WASTE: "Add Resource Management for",
            PatternType.USER_FRICTION: "Improve UX for"
        }
        prefix = pattern_type_map.get(pattern.pattern_type, "Improve")
        description = pattern.description
        
        if pattern.pattern_type == PatternType.REPETITIVE_COMMAND:
            match = re.search(r"Command '([^']+)'", description)
            if match:
                cmd = match.group(1)[:30]
                return f"{prefix} Repetitive Command: {cmd}"
        elif pattern.pattern_type == PatternType.HIGH_LATENCY:
            match = re.search(r"Operation '([^']+)'", description)
            if match:
                return f"{prefix} Slow Operation: {match.group(1)[:30]}"
        elif pattern.pattern_type == PatternType.ERROR_PRONE:
            match = re.search(r"Step '([^']+)'", description)
            if match:
                return f"{prefix} Error-Prone Step: {match.group(1)[:30]}"
        
        return f"{prefix}: {description[:40].replace(chr(39), '')}"
    
    def _generate_rls_description(self, pattern, analysis, table: str) -> str:
        """Describe an RLS audit finding without generic validation boilerplate."""
        return f"""## Problem
`RLS_AUDIT.md` lists `public.{table}` as an exposed table without a repo-defined RLS policy.

## Root Cause
{analysis.root_cause.primary_cause}

## Proposed Fix (SQL migration draft)
- Enables Row Level Security with `ALTER TABLE public.{table} ENABLE ROW LEVEL SECURITY;`.
- Detects an owner column (`user_id`, `owner_id`, `owner`, `created_by`, `account_id`) and creates a named owner-only policy (`{table}_owner_policy`) using `auth.uid()::text` comparison.
- If no owner column exists, RLS stays enabled with a deny-all default for `anon`/`authenticated`; backend `service_role` access continues to bypass RLS by design.

## Why not a Python validation module?
The audit finding is a missing database policy, not missing Python input validation.

## Before applying
1. Confirm `pg_class.relrowsecurity` and existing policies in `pg_policies` in staging.
2. Check whether clients access the table with the `anon`/`authenticated` key or only through the backend (`service_role`).
3. Run the migration in a staging Supabase project and verify with the anon key that unauthorized rows are not returned.

## Expected Impact
- Time saved: {analysis.impact.time_saved_minutes:.1f} minutes/month
- Quality improvement: {analysis.impact.quality_improvement_score:.0%}
- Users affected: {analysis.impact.affected_users}
- Frequency: {analysis.impact.frequency_per_day:.1f} times/day

## Risks
{chr(10).join(f"- {r.description} ({r.severity})" for r in analysis.risks)}

## Feasibility
- Score: {analysis.feasibility.score:.1%}
- Complexity: {analysis.feasibility.technical_complexity}
- Blockers: {', '.join(analysis.feasibility.blockers) if analysis.feasibility.blockers else 'None'}
"""

    def _generate_rls_migration(self, table: str) -> str:
        """Create a concrete, reviewable SQL migration enabling RLS for one table."""
        return f"""-- ============================================================
-- Enable Row Level Security for public.{table}
-- Source: RLS_AUDIT.md (exposed table without repo policy definition)
-- Draft generated by Self-Improving Swarm — requires human review.
-- ============================================================

ALTER TABLE public.{table} ENABLE ROW LEVEL SECURITY;

-- Look for a common owner column and create an owner-only policy.
-- If no owner column exists, RLS stays enabled with a deny-all default
-- for anon/authenticated (service_role bypasses RLS by design).
DO $$
DECLARE
    owner_col text;
BEGIN
    SELECT column_name INTO owner_col
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = '{table}'
      AND column_name IN ('user_id', 'owner_id', 'owner', 'created_by', 'account_id')
    ORDER BY array_position(
        ARRAY['user_id', 'owner_id', 'owner', 'created_by', 'account_id'],
        column_name
    )
    LIMIT 1;

    IF owner_col IS NOT NULL THEN
        EXECUTE format(
            'DROP POLICY IF EXISTS %I ON public.%I',
            '{table}_owner_policy', '{table}'
        );
        EXECUTE format(
            'CREATE POLICY %I ON public.%I FOR ALL TO authenticated '
            'USING (auth.uid()::text = %I::text) '
            'WITH CHECK (auth.uid()::text = %I::text)',
            '{table}_owner_policy', '{table}', owner_col, owner_col
        );
        RAISE NOTICE 'Owner policy % created using column %', '{table}_owner_policy', owner_col;
    ELSE
        RAISE NOTICE 'No owner column found for public.{table}; RLS enabled with deny-all default';
    END IF;
END $$;

-- Verification (run after migration):
SELECT c.relname AS table_name,
       c.relrowsecurity AS rls_enabled,
       (SELECT COUNT(*) FROM pg_policies p WHERE p.tablename = c.relname) AS policy_count
FROM pg_class c
WHERE c.relname = '{table}';
"""

    def _generate_description(self, pattern, analysis) -> str:
        """Generate detailed description of the problem and solution"""
        rls_table = self._get_rls_table(pattern)
        if rls_table:
            return self._generate_rls_description(pattern, analysis, rls_table)
        return f"""## Problem
{pattern.description}

## Root Cause
{analysis.root_cause.primary_cause}

## Expected Impact
- Time saved: {analysis.impact.time_saved_minutes:.1f} minutes/month
- Quality improvement: {analysis.impact.quality_improvement_score:.0%}
- Users affected: {analysis.impact.affected_users}
- Frequency: {analysis.impact.frequency_per_day:.1f} times/day

## Risks
{chr(10).join(f"- {r.description} ({r.severity})" for r in analysis.risks)}

## Feasibility
- Score: {analysis.feasibility.score:.1%}
- Complexity: {analysis.feasibility.technical_complexity}
- Blockers: {', '.join(analysis.feasibility.blockers) if analysis.feasibility.blockers else 'None'}
"""
    
    def _sanitize_for_docstring(self, text: str) -> str:
        """Sanitize text for safe use in docstring"""
        # Remove or escape problematic characters for docstrings
        text = text.replace('"""', '"""')  # Triple quotes
        text = text.replace('"', "'")  # Replace double quotes with single
        text = text.replace('\\', '/')  # Replace backslashes with forward slashes
        return text[:50]
    
    def _convert_shell_to_python(self, cmd: str) -> tuple:
        """
        Convert shell command to safe Python code
        Returns: (cmd_expr, needs_os_import, docstring)
        """
        # Step 1: Strip trailing backslash (shell line continuation)
        cmd = cmd.rstrip()
        if cmd.endswith('\\'):
            cmd = cmd[:-1].strip()
        
        # Step 2: Find shell variables $VAR
        shell_var_pattern = re.compile(r'\$(\w+)')
        variables = shell_var_pattern.findall(cmd)
        
        # Step 3: Build Python expression
        if variables:
            parts = []
            last_end = 0
            
            for match in shell_var_pattern.finditer(cmd):
                if match.start() > last_end:
                    literal = cmd[last_end:match.start()]
                    literal = literal.replace('\\', '\\\\').replace('"', '\\"')
                    parts.append(f'"{literal}"')
                
                var_name = match.group(1)
                parts.append(f'os.environ.get("{var_name}", "")')
                last_end = match.end()
            
            if last_end < len(cmd):
                literal = cmd[last_end:].replace('\\', '\\\\').replace('"', '\\"')
                parts.append(f'"{literal}"')
            
            cmd_expr = ' + '.join(parts)
            needs_os = True
        else:
            cmd_expr = repr(cmd)
            needs_os = False
        
        return cmd_expr, needs_os, self._sanitize_for_docstring(cmd)
    
    def _generate_changes_for_pattern(self, pattern, analysis) -> List[CodeChange]:
        """Generate code changes based on pattern type"""
        changes = []

        rls_table = self._get_rls_table(pattern)
        if rls_table:
            changes.append(CodeChange(
                file_path=f"supabase/migrations/enable_rls_{rls_table}.sql",
                action="add",
                code_snippet=self._generate_rls_migration(rls_table),
                description=f"Enable RLS on public.{rls_table} (draft migration from RLS_AUDIT.md)"
            ))
            return changes

        if pattern.pattern_type == PatternType.REPETITIVE_COMMAND:
            cmd = pattern.metadata.get('command', 'unknown')
            safe_name = re.sub(r'[^a-zA-Z0-9_]', '_', cmd[:20]).lower()
            cmd_expr, needs_os, doc_cmd = self._convert_shell_to_python(cmd)
            
            code_lines = [
                '#!/usr/bin/env python3',
                f'"""Auto-generated script for: {doc_cmd}"""',
                f'# Generated by Self-Improving Swarm on {datetime.now().strftime("%Y-%m-%d")}',
                '',
                'import subprocess',
                'import sys',
            ]
            
            if needs_os:
                code_lines.append('import os')
            
            code_lines.extend([
                '',
                'def main():',
                '    """Execute the automated command sequence"""',
                f'    cmd = {cmd_expr}',
                '',
                '    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)',
                '',
                '    if result.returncode != 0:',
                '        print(f"Error: {result.stderr}", file=sys.stderr)',
                '        sys.exit(1)',
                '',
                '    print(result.stdout)',
                '',
                'if __name__ == "__main__":',
                '    main()',
                ''
            ])
            
            changes.append(CodeChange(
                file_path=f"scripts/auto_{safe_name}.py",
                action="add",
                code_snippet='\n'.join(code_lines),
                description=f"Automated script for repetitive command: {cmd[:50]}"
            ))
            
            if (self.workspace_path / "Makefile").exists():
                changes.append(CodeChange(
                    file_path="Makefile",
                    action="modify",
                    code_snippet=f"\n# Auto-added by Self-Improving Swarm\nauto-{safe_name}:\n\tpython3 scripts/auto_{safe_name}.py",
                    description=f"Add make target for {safe_name}"
                ))
        
        elif pattern.pattern_type == PatternType.HIGH_LATENCY:
            changes.append(CodeChange(
                file_path="src/core/cache_manager.py",
                action="add",
                code_snippet='''#!/usr/bin/env python3
"""Cache manager - Auto-generated by Self-Improving Swarm"""
import functools
import time
from typing import Any, Dict, Optional

class CacheManager:
    """Simple in-memory cache with TTL"""
    def __init__(self):
        self._cache: Dict[str, Dict] = {}
    
    def get(self, key: str) -> Optional[Any]:
        if key in self._cache:
            entry = self._cache[key]
            if time.time() < entry['expires']:
                return entry['value']
            del self._cache[key]
        return None
    
    def set(self, key: str, value: Any, ttl_seconds: int = 300):
        self._cache[key] = {'value': value, 'expires': time.time() + ttl_seconds}
    
    def clear(self):
        self._cache.clear()

def cached(ttl_seconds: int = 300):
    cache = CacheManager()
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            key = f"{func.__name__}:{str(args)}:{str(kwargs)}"
            cached_value = cache.get(key)
            if cached_value is not None:
                return cached_value
            result = func(*args, **kwargs)
            cache.set(key, result, ttl_seconds)
            return result
        return wrapper
    return decorator
''',
                description="Add caching infrastructure for high-latency operations"
            ))
        
        elif pattern.pattern_type == PatternType.ERROR_PRONE:
            changes.append(CodeChange(
                file_path="src/core/validation.py",
                action="add",
                code_snippet='''#!/usr/bin/env python3
"""Validation utilities - Auto-generated by Self-Improving Swarm"""
from functools import wraps
from typing import Callable, Any
import logging

logger = logging.getLogger(__name__)

def validate_input(validator: Callable[[Any], bool], error_msg: str = "Validation failed"):
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            for arg in args:
                if not validator(arg):
                    logger.error(f"{error_msg}: {arg}")
                    raise ValueError(f"{error_msg}: {arg}")
            for key, value in kwargs.items():
                if not validator(value):
                    logger.error(f"{error_msg} for {key}: {value}")
                    raise ValueError(f"{error_msg} for {key}: {value}")
            return func(*args, **kwargs)
        return wrapper
    return decorator

def safe_execute(func: Callable, default: Any = None, log_errors: bool = True):
    try:
        return func()
    except Exception as e:
        if log_errors:
            logger.error(f"Error executing {func.__name__}: {e}")
        return default
''',
                description="Add validation utilities for error-prone operations"
            ))
        
        elif pattern.pattern_type == PatternType.RESOURCE_WASTE:
            changes.append(CodeChange(
                file_path="scripts/cleanup_resources.py",
                action="add",
                code_snippet='''#!/usr/bin/env python3
"""Resource cleanup script - Auto-generated by Self-Improving Swarm"""
import shutil
from datetime import datetime, timedelta
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def cleanup_old_logs(log_dir: Path = Path("logs"), days: int = 30):
    cutoff = datetime.now() - timedelta(days=days)
    for log_file in log_dir.glob("*.log"):
        if log_file.stat().st_mtime < cutoff.timestamp():
            logger.info(f"Removing old log: {log_file}")
            log_file.unlink()

def cleanup_old_backups(backup_dir: Path = Path(".ai_backups"), keep: int = 10):
    if not backup_dir.exists():
        return
    backups = sorted([d for d in backup_dir.iterdir() if d.is_dir()], key=lambda d: d.stat().st_mtime, reverse=True)
    for old_backup in backups[keep:]:
        logger.info(f"Removing old backup: {old_backup}")
        shutil.rmtree(old_backup)

def main():
    logger.info("Starting resource cleanup...")
    cleanup_old_logs()
    cleanup_old_backups()
    logger.info("Cleanup complete!")

if __name__ == "__main__":
    main()
''',
                description="Automated resource cleanup script"
            ))
        
        elif pattern.pattern_type == PatternType.USER_FRICTION:
            changes.append(CodeChange(
                file_path="config/smart_defaults.json",
                action="add",
                code_snippet=json.dumps({
                    "auto_save": True, "default_timeout_seconds": 30, "retry_attempts": 3,
                    "batch_size": 100, "cache_enabled": True,
                    "notifications": {"enabled": True, "quiet_hours": ["22:00", "08:00"]}
                }, indent=2),
                description="Smart defaults to reduce user friction"
            ))
        
        return changes
    
    def _generate_mvp_changes(self, pattern, analysis) -> List[CodeChange]:
        """Generate MVP/simpler changes for prototype proposals"""
        changes = []
        
        if pattern.pattern_type == PatternType.REPETITIVE_COMMAND:
            cmd = pattern.metadata.get('command', 'unknown')
            safe_name = re.sub(r'[^a-zA-Z0-9_]', '_', cmd[:15]).lower()
            changes.append(CodeChange(
                file_path="scripts/aliases.sh",
                action="add",
                code_snippet=f'# Auto-generated aliases by Self-Improving Swarm\nalias auto_{safe_name}="{cmd}"\n',
                description=f"Simple alias for repetitive command (MVP)"
            ))
        elif pattern.pattern_type == PatternType.HIGH_LATENCY:
            changes.append(CodeChange(
                file_path="src/utils/simple_memoize.py",
                action="add",
                code_snippet='''#!/usr/bin/env python3
"""Simple memoization for MVP - Auto-generated by Self-Improving Swarm"""
_memo_cache = {}
def memoize(func):
    def wrapper(*args):
        key = str(args)
        if key not in _memo_cache:
            _memo_cache[key] = func(*args)
        return _memo_cache[key]
    return wrapper
''',
                description="Simple memoization for MVP (lighter than full cache)"
            ))
        else:
            return self._generate_changes_for_pattern(pattern, analysis)
        
        return changes
    
    def _generate_tests(self, pattern, changes) -> List[str]:
        """Generate test scenarios for the proposal"""
        rls_table = self._get_rls_table(pattern)
        if rls_table:
            return [
                f"Verify RLS is enabled on public.{rls_table} (pg_class.relrowsecurity = true)",
                f"Verify owner-only policy {rls_table}_owner_policy behaves correctly for own vs. foreign rows",
                f"Verify anon/authenticated requests cannot read or write foreign rows in {rls_table}",
                "Run the migration in a staging Supabase project first",
                "Verify backend service_role access still works after migration",
                "Verify rollback (DISABLE RLS / drop policy) restores the previous state",
            ]

        tests = [
            f"Verify {pattern.pattern_type.value.replace('_', ' ')} is addressed",
            "Ensure existing functionality still works"
        ]
        
        if pattern.pattern_type == PatternType.ERROR_PRONE:
            tests.append("Test with invalid inputs - should fail gracefully")
        elif pattern.pattern_type == PatternType.HIGH_LATENCY:
            tests.append("Verify performance improvement is measurable")
        elif pattern.pattern_type == PatternType.REPETITIVE_COMMAND:
            tests.append("Test automation script produces same results as manual execution")
        
        tests.append("Verify rollback procedure works correctly")
        return tests
    
    def _generate_rollback_plan(self, pattern, changes) -> str:
        """Generate rollback plan"""
        if not changes:
            return "No changes to roll back (monitoring mode)"

        rls_table = self._get_rls_table(pattern)
        if rls_table:
            return (
                "## Rollback Steps\n\n"
                f"1. `ALTER TABLE public.{rls_table} DISABLE ROW LEVEL SECURITY;` "
                "(only if explicitly required)\n"
                f"2. Drop any policies added later: `DROP POLICY IF EXISTS ... ON public.{rls_table};`\n"
                f"3. Delete `supabase/migrations/enable_rls_{rls_table}.sql` if not applied\n\n"
                "## Verification\n"
                "- Confirm `pg_class.relrowsecurity` matches the pre-change value\n"
                "- Verify backend service_role access still works\n"
                "- Confirm no anon/authenticated access is unintentionally restored"
            )

        rollback_steps = []
        for change in changes:
            if change.action == "add":
                rollback_steps.append(f"Delete {change.file_path}")
            else:
                rollback_steps.append(f"Restore {change.file_path} from backup")
        
        return f"## Rollback Steps\n\n1. {chr(10).join(rollback_steps)}\n\n## Verification\n- Check system is in pre-change state\n- Verify no errors in logs\n- Confirm manual processes work as before"
    
    def _needs_human_approval(self, analysis) -> bool:
        """Determine if human approval is required"""
        if self._get_rls_table(analysis.pattern):
            return True
        if any(r.severity in ["critical", "high"] for r in analysis.risks):
            return True
        if analysis.root_cause.system_boundary == "core":
            return True
        if analysis.feasibility.technical_complexity == "high":
            return True
        if "database" in analysis.pattern.description.lower():
            return True
        if analysis.pattern.confidence < 0.7:
            return True
        if analysis.recommendation.action == RecommendationAction.PROTOTYPE:
            return True
        return False


async def test_proposer():
    """Test the ProposerAgent"""
    from swarm.agents.observer import ObserverAgent
    from swarm.agents.analyst import AnalystAgent
    
    observer = ObserverAgent(
        metrics_endpoint="http://localhost:8000/metrics",
        log_path=Path("logs"),
        workspace_path=Path.cwd()
    )
    
    print("👁️ Scanning...")
    opportunities = await observer.scan_for_opportunities(time_window_hours=24)
    
    if not opportunities:
        print("No opportunities found")
        return
    
    analyst = AnalystAgent(workspace_path=Path.cwd())
    proposer = ProposerAgent(workspace_path=Path.cwd())
    
    print(f"\n🧠 Analyzing and generating proposals...")
    for opp in opportunities[:3]:
        analysis = await analyst.analyze_opportunity(opp)
        
        if analysis.recommendation.action in [RecommendationAction.IMPLEMENT, RecommendationAction.PROTOTYPE]:
            print(f"\n💡 Generating proposal for: {opp.description[:50]}...")
            proposal = await proposer.generate_proposal(analysis)
            
            print(f"  Title: {proposal.title}")
            print(f"  Changes: {len(proposal.changes)} files")
            print(f"  Tests: {len(proposal.tests)} scenarios")
            print(f"  Human approval: {'Required' if proposal.human_approval_required else 'Auto-deploy'}")
            print(f"  Estimated effort: {proposal.estimated_effort_hours}h")
            print(f"  Expected ROI: {proposal.expected_roi:.1f} min/month")
            
            for change in proposal.changes:
                print(f"    - {change.action}: {change.file_path}")


if __name__ == "__main__":
    asyncio.run(test_proposer())
