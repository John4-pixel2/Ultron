#!/usr/bin/env python3
"""
Dead Files Cleanup Script
Removes backup files and __pycache__ directories to reduce entropy.
"""

import os
import shutil
from pathlib import Path

PROJECT_ROOT = Path("/Users/johannesschreiber/PycharmProjects/PythonProject10")

# Patterns to exclude
EXCLUDE_PATTERNS = [
    ".venv",
    "node_modules",
    ".sandbox",
    ".git",
    "freellmapi/node_modules",
    "paperclip/node_modules",
    "ai-dashboard/node_modules",
]

def should_exclude(path: Path) -> bool:
    """Check if path should be excluded from cleanup."""
    for pattern in EXCLUDE_PATTERNS:
        if pattern in str(path):
            return True
    return False

def find_backup_files():
    """Find all backup files (.backup, .bak, ~)."""
    backup_files = []
    for pattern in ["*.backup", "*.bak", "*~"]:
        for path in PROJECT_ROOT.rglob(pattern):
            if not should_exclude(path):
                backup_files.append(path)
    return backup_files

def find_pycache_dirs():
    """Find all __pycache__ directories."""
    pycache_dirs = []
    for path in PROJECT_ROOT.rglob("__pycache__"):
        if path.is_dir() and not should_exclude(path):
            pycache_dirs.append(path)
    return pycache_dirs

def cleanup():
    """Perform cleanup of dead files."""
    print("🧹 Starting Dead Files Cleanup...\n")
    
    # Find backup files
    backup_files = find_backup_files()
    print(f"📦 Found {len(backup_files)} backup files:")
    for f in backup_files:
        print(f"  - {f.relative_to(PROJECT_ROOT)}")
    
    # Find pycache directories
    pycache_dirs = find_pycache_dirs()
    print(f"\n📁 Found {len(pycache_dirs)} __pycache__ directories:")
    for d in pycache_dirs:
        print(f"  - {d.relative_to(PROJECT_ROOT)}")
    
    # Calculate total size
    total_size = 0
    for f in backup_files:
        total_size += f.stat().st_size
    for d in pycache_dirs:
        for item in d.rglob("*"):
            total_size += item.stat().st_size
    
    print(f"\n💾 Total size to free: {total_size / (1024*1024):.2f} MB")
    
    # Ask for confirmation
    response = input("\n❓ Delete these files? (y/N): ").strip().lower()
    if response != 'y':
        print("❌ Cleanup cancelled.")
        return
    
    # Delete backup files
    deleted_files = 0
    for f in backup_files:
        try:
            f.unlink()
            deleted_files += 1
            print(f"✓ Deleted: {f.relative_to(PROJECT_ROOT)}")
        except Exception as e:
            print(f"✗ Error deleting {f}: {e}")
    
    # Delete pycache directories
    deleted_dirs = 0
    for d in pycache_dirs:
        try:
            shutil.rmtree(d)
            deleted_dirs += 1
            print(f"✓ Deleted: {d.relative_to(PROJECT_ROOT)}")
        except Exception as e:
            print(f"✗ Error deleting {d}: {e}")
    
    print(f"\n✨ Cleanup complete!")
    print(f"   Deleted {deleted_files} backup files")
    print(f"   Deleted {deleted_dirs} __pycache__ directories")
    print(f"   Freed {total_size / (1024*1024):.2f} MB")

if __name__ == "__main__":
    cleanup()
