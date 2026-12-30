#!/usr/bin/env python3
"""
🔧 Executor Agent - Self-Improving Swarm
Safely deploys validated improvements with rollback capability
"""

import asyncio
import json
import shutil
import subprocess
import sys
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

from swarm.types import (
    ImprovementProposal, ValidationResult, ExecutionResult,
    FrameworkDecisionOutcome
)
from src.core.decision_framework import get_decision_framework, DecisionRecord


class ExecutorAgent:
    """
    🔧 Executor - Der sichere Umsetzer
    """
    
    def __init__(self, workspace_path: Optional[Path] = None, backup_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.backup_path = backup_path or (self.workspace_path / ".ai_backups" / "swarm")
        self.backup_path.mkdir(parents=True, exist_ok=True)
    
    async def execute_proposal(self, proposal: ImprovementProposal, validation: ValidationResult) -> ExecutionResult:
        """Deploy validated proposal with safety guards"""
        start_time = datetime.now()
        
        if not validation.passed:
            return ExecutionResult(
                success=False,
                error="Proposal failed validation",
                rollback_performed=False
            )
        
        # 1. Create backup
        backup_id = await self._create_backup(proposal.changes)
        
        try:
            # 2. Apply changes
            for change in proposal.changes:
                await self._apply_change(change)
            
            # 3. Run smoke tests
            smoke_ok = await self._run_smoke_tests(proposal)
            
            if not smoke_ok:
                raise Exception("Smoke tests failed")
            
            # 4. Log success
            framework = get_decision_framework(self.workspace_path)
            framework.record_decision(DecisionRecord(
                question=f"Deploy: {proposal.title}",
                criteria_weights={"success": 0.5, "safety": 0.3, "learning": 0.2},
                options=["deploy", "rollback"],
                chosen_option="deploy",
                test_plan="Smoke tests",
                success_metric="System stable",
                outcome=FrameworkDecisionOutcome.ADOPT,
                lessons=[f"Deployed '{proposal.title}' successfully"]
            ))
            
            duration = (datetime.now() - start_time).total_seconds()
            
            return ExecutionResult(
                success=True,
                changes_applied=len(proposal.changes),
                backup_id=backup_id,
                rollback_performed=False,
                execution_time_seconds=duration
            )
            
        except Exception as e:
            # Rollback on failure
            await self._rollback(backup_id)
            
            framework = get_decision_framework(self.workspace_path)
            framework.record_decision(DecisionRecord(
                question=f"Deploy: {proposal.title}",
                criteria_weights={"success": 0.5, "safety": 0.3, "learning": 0.2},
                options=["deploy", "rollback"],
                chosen_option="rollback",
                test_plan="Smoke tests",
                success_metric="System stable",
                outcome=FrameworkDecisionOutcome.ADAPT,
                lessons=[f"Failed '{proposal.title}': {str(e)}"]
            ))
            
            return ExecutionResult(
                success=False,
                error=str(e),
                backup_id=backup_id,
                rollback_performed=True
            )
    
    async def _create_backup(self, changes) -> str:
        """Create backup before changes"""
        backup_id = f"swarm_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        backup_dir = self.backup_path / backup_id
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Backup existing files
        for change in changes:
            target = self.workspace_path / change.file_path
            if target.exists():
                backup_target = backup_dir / change.file_path
                backup_target.parent.mkdir(parents=True, exist_ok=True)
                if target.is_file():
                    shutil.copy2(target, backup_target)
        
        return backup_id
    
    @staticmethod
    def _safe_target(workspace: Path, file_path: str):
        """Return an in-workspace target path or None for unsafe paths."""
        raw = str(file_path or "").strip()
        if not raw or raw.startswith("/") or ".." in Path(raw).parts:
            return None
        rel = Path(raw)
        lowered = [part.lower() for part in rel.parts]
        if any(part in {".git", ".venv", "venv", "node_modules", "logs", "data"} for part in lowered):
            return None
        if lowered and lowered[0] == "operator_ultron" and "config" in lowered:
            return None
        if rel.name.lower().startswith(".env") or rel.name.lower() in {
            "api_keys.json", "gateway_token", "mentors.json", "mentor_invite.txt",
            "freeapi.db", "credentials.json",
        }:
            return None
        if rel.suffix.lower() in {".pem", ".key", ".p12", ".pfx", ".bak", ".db", ".sqlite", ".sqlite3"}:
            return None
        try:
            target = (workspace / rel).resolve()
            target.relative_to(workspace.resolve())
        except Exception:
            return None
        return target

    async def _apply_change(self, change):
        """Apply a single code change"""
        target = self._safe_target(self.workspace_path, change.file_path)
        if target is None:
            raise ValueError(f"Unsafe or blocked change path: {change.file_path}")
        target.parent.mkdir(parents=True, exist_ok=True)
        
        if change.action == "add":
            if target.exists():
                return
            with open(target, 'w') as f:
                f.write(change.code_snippet)
        elif change.action == "modify":
            # Avoid duplicating the same generated snippet on repeated cycles
            if target.exists():
                existing = target.read_text(encoding="utf-8", errors="replace")
                snippet = change.code_snippet.strip()
                if snippet and snippet in existing:
                    return
                with open(target, 'a') as f:
                    f.write('\n' + change.code_snippet)
            else:
                with open(target, 'w') as f:
                    f.write(change.code_snippet)
        elif change.action == "delete":
            if target.exists():
                if target.is_file():
                    target.unlink()
                else:
                    shutil.rmtree(target)
    
    async def _run_smoke_tests(self, proposal) -> bool:
        """Run real smoke checks on applied files (compile/parse/exists)."""
        if not proposal.changes:
            return True
        for change in proposal.changes:
            target = self._safe_target(self.workspace_path, change.file_path)
            if target is None:
                return False
            if change.action == "delete":
                if target.exists():
                    return False
                continue
            if change.action not in ("add", "modify"):
                return False
            if not target.exists():
                return False
            suffix = target.suffix.lower()
            if suffix == ".py":
                try:
                    proc = subprocess.run(
                        [sys.executable, "-m", "py_compile", str(target)],
                        capture_output=True, text=True, timeout=30,
                    )
                    if proc.returncode != 0:
                        return False
                except Exception:
                    return False
            elif suffix == ".json":
                try:
                    json.loads(target.read_text(encoding="utf-8"))
                except Exception:
                    return False
            elif suffix in (".sh", ".bash"):
                if not target.read_text(encoding="utf-8", errors="replace").strip():
                    return False
        return True
    
    async def _rollback(self, backup_id: str):
        """Rollback to backup"""
        backup_dir = self.backup_path / backup_id
        if not backup_dir.exists():
            return
        
        # Restore backed up files
        for backup_file in backup_dir.rglob("*"):
            if backup_file.is_file():
                rel_path = backup_file.relative_to(backup_dir)
                target = self.workspace_path / rel_path
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(backup_file, target)
