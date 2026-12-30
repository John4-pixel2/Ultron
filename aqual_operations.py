"""
This module provides core operational functions for the AQUAL Swarm Framework,
including safety, backup, and health check mechanisms.
"""

import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.resolve()
SRC_DIR = PROJECT_ROOT / "src"
BACKUP_DIR = PROJECT_ROOT / "backups"
LOG_FILE = PROJECT_ROOT / "aqual_log.txt"


def log_operation(message: str, level: str = "INFO"):
    """Logs a message to the AQUAL log file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] [{level.upper()}] {message}\n"
    with open(LOG_FILE, "a") as f:
        f.write(log_entry)
    print(log_entry.strip())


def create_backup(description: str) -> Path:
    """
    Creates a timestamped backup of the entire 'src' directory.

    Args:
        description: A brief, machine-readable description of why the backup is being made
                     (e.g., "pre-refactor-unused-imports").

    Returns:
        The path to the created backup directory.
    """
    if not SRC_DIR.exists():
        log_operation(
            f"Source directory '{SRC_DIR}' not found. Cannot create backup.", "ERROR"
        )
        raise FileNotFoundError(f"Source directory '{SRC_DIR}' not found.")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"{timestamp}_{description}"
    backup_path = BACKUP_DIR / backup_name
    try:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        shutil.copytree(SRC_DIR, backup_path)
        log_operation(f"Successfully created backup at: {backup_path}", "SUCCESS")
        return backup_path
    except Exception as e:
        log_operation(f"Failed to create backup: {e}", "CRITICAL")
        raise


def restore_backup(backup_path: Path):
    """
    Restores the 'src' directory from a specified backup.
    This is a destructive operation.
    """
    if not backup_path.exists() or not backup_path.is_dir():
        log_operation(
            f"Backup path '{backup_path}' not found or is not a directory.", "ERROR"
        )
        raise FileNotFoundError(f"Backup path '{backup_path}' not found.")
    try:
        if SRC_DIR.exists():
            shutil.rmtree(SRC_DIR)
            log_operation(f"Removed existing '{SRC_DIR}' for restoration.", "INFO")
        shutil.copytree(backup_path, SRC_DIR)
        log_operation(
            f"Successfully restored '{SRC_DIR}' from backup: {backup_path}", "SUCCESS"
        )
    except Exception as e:
        log_operation(f"Failed to restore backup: {e}", "CRITICAL")
        raise


def run_health_checks() -> bool:
    """
    Runs a series of health checks to ensure the system is in a good state.
    """
    log_operation("--- 🩺 Starting System Health Check ---", "TASK")
    checks_passed = True
    log_operation("Health Check 1/2: Running test suite...", "INFO")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode == 0:
            log_operation("✅ Test suite passed.", "SUCCESS")
        else:
            log_operation(
                f"🔴 Test suite failed! Return code: {result.returncode}", "ERROR"
            )
            log_operation(f"STDOUT:\n{result.stdout}", "DEBUG")
            log_operation(f"STDERR:\n{result.stderr}", "DEBUG")
            checks_passed = False
    except Exception as e:
        log_operation(f"🔴 Failed to run pytest: {e}", "CRITICAL")
        checks_passed = False
    log_operation("Health Check 2/2: Checking Supervisor initialization...", "INFO")
    try:
        from src.ai_swarm_supervisor.supervisor import Supervisor

        _ = Supervisor(project_root=PROJECT_ROOT)
        log_operation("✅ Supervisor initialized successfully.", "SUCCESS")
    except Exception as e:
        log_operation(f"🔴 Failed to initialize Supervisor: {e}", "CRITICAL")
        checks_passed = False
    if checks_passed:
        log_operation("--- ✅ All Health Checks Passed ---", "SUCCESS")
    else:
        log_operation("--- 🔴 One or more Health Checks Failed ---", "ERROR")
    return checks_passed


if __name__ == "__main__":
    print("Running AQUAL Operations manual test...")
    if not run_health_checks():
        print("\nAborting operations due to failed health checks.")
        sys.exit(1)
    print("\nCreating a pre-operation backup...")
    try:
        backup_location = create_backup("manual_test_run")
        print(f"Backup created at: {backup_location}")
    except Exception as e:
        print(f"Failed to create backup: {e}")
        sys.exit(1)
    print("\nAQUAL Operations manual test finished.")
