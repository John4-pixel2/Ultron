"""Transactional safe repair loop for autonomous code improvements."""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional


@dataclass
class RepairOutcome:
    """Result of a safe repair attempt."""

    success: bool
    phase: str
    message: str
    changed_files: List[str]
    rollback_performed: bool = False


class SafeRepairLoop:
    """Run a repair in a sandbox, validate it, then promote or roll back."""

    def __init__(
        self,
        project_root: Path,
        sandbox_root: Optional[Path] = None,
        backup_root: Optional[Path] = None,
        staging_root: Optional[Path] = None,
    ):
        self.project_root = Path(project_root).resolve()
        self.sandbox_root = Path(
            sandbox_root or self.project_root / ".safe_repair_sandbox"
        ).resolve()
        self.backup_root = Path(
            backup_root or self.project_root / ".safe_repair_backups"
        ).resolve()
        self.staging_root = Path(
            staging_root or self.project_root / ".safe_repair_staging"
        ).resolve()

    def run(
        self,
        target_files: List[str],
        repair: Callable[[Path], bool],
        validate: Callable[[Path], bool],
        on_outcome: Optional[Callable[[RepairOutcome], None]] = None,
    ) -> RepairOutcome:
        """Execute one transactional repair attempt."""
        changed_files = [str(Path(path)) for path in target_files]
        outcome = self._run_attempt(changed_files, repair, validate)
        if on_outcome:
            try:
                on_outcome(outcome)
            except Exception:
                pass
        return outcome

    def _run_attempt(
        self,
        changed_files: List[str],
        repair: Callable[[Path], bool],
        validate: Callable[[Path], bool],
    ) -> RepairOutcome:
        self._clean_work_dirs()
        self._current_backups = None
        preserve_backups = False
        try:
            self._copy_targets_to_sandbox(changed_files)
            if not repair(self.sandbox_root):
                return RepairOutcome(
                    False, "repair", "Repair function reported failure", changed_files
                )
            if not validate(self.sandbox_root):
                return RepairOutcome(
                    False,
                    "sandbox_validation",
                    "Sandbox validation failed",
                    changed_files,
                )

            backups = self._backup_targets(changed_files)
            self._stage_targets(changed_files)
            promoted = self._promote_targets(changed_files)
            if not promoted:
                rollback_performed = self._rollback_targets(changed_files, backups)
                preserve_backups = not rollback_performed
                return RepairOutcome(
                    False,
                    "promotion",
                    "Promotion failed",
                    changed_files,
                    rollback_performed,
                )

            if not validate(self.project_root):
                rollback_performed = self._rollback_targets(changed_files, backups)
                preserve_backups = not rollback_performed
                return RepairOutcome(
                    False,
                    "project_validation",
                    "Project validation failed after promotion",
                    changed_files,
                    rollback_performed,
                )

            return RepairOutcome(
                True,
                "completed",
                "Repair promoted and validated",
                changed_files,
            )
        except Exception as error:
            backups = getattr(self, "_current_backups", None)
            rollback_performed = (
                self._rollback_targets(changed_files, backups)
                if backups is not None
                else False
            )
            preserve_backups = backups is not None and not rollback_performed
            return RepairOutcome(
                False,
                "exception",
                str(error),
                changed_files,
                rollback_performed,
            )
        finally:
            self._clean_work_dirs(remove_backups=not preserve_backups)

    def _clean_work_dirs(self, remove_backups: bool = True) -> None:
        paths = (self.sandbox_root, self.staging_root)
        if remove_backups:
            paths += (self.backup_root,)
        for path in paths:
            if path.exists():
                shutil.rmtree(path)

    def _copy_targets_to_sandbox(self, changed_files: List[str]) -> None:
        self.sandbox_root.mkdir(parents=True, exist_ok=True)
        for relative_path in changed_files:
            source = self.project_root / relative_path
            destination = self.sandbox_root / relative_path
            destination.parent.mkdir(parents=True, exist_ok=True)
            if source.exists() and source.is_file():
                shutil.copy2(source, destination)

    def _backup_targets(self, changed_files: List[str]) -> dict[str, Optional[Path]]:
        backups: dict[str, Optional[Path]] = {}
        self.backup_root.mkdir(parents=True, exist_ok=True)
        for relative_path in changed_files:
            source = self.project_root / relative_path
            backup = self.backup_root / relative_path
            if source.exists() and source.is_file():
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, backup)
                backups[relative_path] = backup
            else:
                backups[relative_path] = None
        self._current_backups = backups
        return backups

    def _stage_targets(self, changed_files: List[str]) -> None:
        self.staging_root.mkdir(parents=True, exist_ok=True)
        for relative_path in changed_files:
            source = self.sandbox_root / relative_path
            destination = self.staging_root / relative_path
            destination.parent.mkdir(parents=True, exist_ok=True)
            if source.exists() and source.is_file():
                shutil.copy2(source, destination)

    def _promote_targets(self, changed_files: List[str]) -> bool:
        for relative_path in changed_files:
            staged = self.staging_root / relative_path
            target = self.project_root / relative_path
            if not staged.exists():
                return False
            target.parent.mkdir(parents=True, exist_ok=True)
            os.replace(staged, target)
        return True

    def _rollback_targets(
        self,
        changed_files: List[str],
        backups: dict[str, Optional[Path]],
    ) -> bool:
        try:
            for relative_path in changed_files:
                target = self.project_root / relative_path
                backup = backups.get(relative_path)
                if backup and backup.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    os.replace(backup, target)
                elif target.exists():
                    target.unlink()
            return True
        except Exception:
            return False
