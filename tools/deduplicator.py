"""
Safe Deduplicator Tool.

Identifies identical files and proposes deletions to clean up the project.
Safety Features:
- Dry Run by default
- Backups before deletion
- Prioritizes keeping files in 'src/'
"""

import hashlib
import logging
import os
import shutil
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)


class SafeDeduplicator:
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        self.backup_dir = self.project_root / "_backups" / "deduplication"

    def find_identical_files(self) -> Dict[str, List[Path]]:
        """Finds groups of identical files based on MD5 hash."""
        file_hashes = defaultdict(list)

        print("🔍 Scanning for identical files...")
        for filepath in self.project_root.rglob("*.py"):
            # Skip venv, git, and backups
            if any(
                skip in str(filepath)
                for skip in [".venv", ".git", "__pycache__", "_backups"]
            ):
                continue

            try:
                with open(filepath, "rb") as f:
                    file_hash = hashlib.md5(f.read()).hexdigest()
                    file_hashes[file_hash].append(filepath)
            except Exception as e:
                logger.warning(f"Could not read {filepath}: {e}")

        # Filter for groups with > 1 file
        return {k: v for k, v in file_hashes.items() if len(v) > 1}

    def determine_keeper(self, files: List[Path]) -> Path:
        """
        Decides which file to keep based on heuristics.
        Priority:
        1. Inside src/
        2. Inside src/ai/
        3. Shortest path depth (closer to root is usually better for config, deeper for code)
        4. Alphabetical (deterministic tie-breaker)
        """

        # Sort by preference
        def score(p: Path):
            s = 0
            path_str = str(p)
            if "src/ai" in path_str:
                s += 100
            elif "src/" in path_str:
                s += 50
            elif "tools/" in path_str:
                s += 10

            # Penalize root files if a src version exists
            if len(p.parts) == 1:
                s -= 10

            return s

        sorted_files = sorted(
            files, key=lambda p: (score(p), -len(p.parts), str(p)), reverse=True
        )
        return sorted_files[0]

    def execute(self, dry_run: bool = True):
        duplicates = self.find_identical_files()

        if not duplicates:
            print("✅ No identical files found.")
            return

        print(f"found {len(duplicates)} groups of identical files.")

        total_deleted = 0

        for file_hash, files in duplicates.items():
            keeper = self.determine_keeper(files)
            to_delete = [f for f in files if f != keeper]

            print(f"\nGroup ({file_hash[:8]}...):")
            print(f"  ✅ KEEP: {keeper}")
            for f in to_delete:
                print(f"  ❌ DELETE: {f}")

            if not dry_run:
                self._delete_files(to_delete)
                total_deleted += len(to_delete)

        if dry_run:
            print("\n🚧 DRY RUN COMPLETE. No files were deleted.")
            print(
                "To execute deletion, set dry_run=False in the script or run with --execute"
            )
        else:
            print(
                f"\n🎉 Cleanup Complete. Moved {total_deleted} files to {self.backup_dir}"
            )

    def _delete_files(self, files: List[Path]):
        """Safely moves files to backup directory."""
        if not self.backup_dir.exists():
            self.backup_dir.mkdir(parents=True)

        for file_path in files:
            # Create backup path preserving structure
            rel_path = file_path.relative_to(self.project_root)
            backup_path = self.backup_dir / rel_path

            backup_path.parent.mkdir(parents=True, exist_ok=True)

            try:
                shutil.move(str(file_path), str(backup_path))
                logger.info(f"    Moved to backup: {file_path}")
            except Exception as e:
                logger.error(f"    Failed to move {file_path}: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true", help="Actually delete files")
    args = parser.parse_args()

    deduplicator = SafeDeduplicator()
    deduplicator.execute(dry_run=not args.execute)
