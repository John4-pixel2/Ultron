"""
AQUAL Core Utility: The Wisdom Database (Lab Notebook & Error Learning System)

This module provides the interface to the swarm's persistent memory. It uses
SQLite to create a structured, queryable log of all experiments, decisions,
outcomes, and crucially, ERROR PATTERNS. This is the foundation for long-term
learning and architectural self-reflection.
"""

import hashlib
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
DB_PATH = PROJECT_ROOT / "aqual_wisdom.sqlite"
SCHEMA = '\n-- Existing Tables\nCREATE TABLE IF NOT EXISTS experiments (\n    id INTEGER PRIMARY KEY AUTOINCREMENT,\n    timestamp DATETIME NOT NULL,\n    agent TEXT NOT NULL,\n    experiment_type TEXT NOT NULL,\n    hypothesis TEXT,\n    outcome_success BOOLEAN,\n    outcome_details TEXT,\n    duration_ms REAL\n);\n\nCREATE TABLE IF NOT EXISTS architectural_decisions (\n    id INTEGER PRIMARY KEY AUTOINCREMENT,\n    timestamp DATETIME NOT NULL,\n    agent TEXT NOT NULL,\n    decision_summary TEXT NOT NULL,\n    justification TEXT NOT NULL,\n    related_experiments TEXT\n);\n\nCREATE TABLE IF NOT EXISTS api_key_health (\n    provider TEXT NOT NULL,\n    key_hash TEXT NOT NULL,\n    last_checked DATETIME NOT NULL,\n    last_working DATETIME,\n    status TEXT NOT NULL,\n    error_message TEXT,\n    PRIMARY KEY (provider, key_hash)\n);\n\n-- AQUAL-Upgrade: Error Learning System Tables\n\nCREATE TABLE IF NOT EXISTS error_patterns (\n    id INTEGER PRIMARY KEY AUTOINCREMENT,\n    error_type TEXT NOT NULL,       -- e.g., "AuthenticationError", "DeprecationWarning"\n    signature TEXT UNIQUE NOT NULL, -- A hash or unique string identifying this pattern (e.g., "groq.AuthenticationError:401")\n    first_occurrence DATETIME NOT NULL,\n    last_occurrence DATETIME NOT NULL,\n    occurrence_count INTEGER DEFAULT 1,\n    root_cause TEXT,                -- AI-generated or human-provided analysis\n    solution TEXT,                  -- How to fix it\n    prevention TEXT,                -- How to prevent it\n    status TEXT DEFAULT \'OPEN\',     -- "OPEN", "RESOLVED", "MONITORING"\n    created_at DATETIME DEFAULT CURRENT_TIMESTAMP\n);\n\nCREATE TABLE IF NOT EXISTS error_logs (\n    id INTEGER PRIMARY KEY AUTOINCREMENT,\n    pattern_id INTEGER,             -- Link to the pattern\n    timestamp DATETIME NOT NULL,\n    agent TEXT,                     -- Who caused/found the error?\n    error_message TEXT NOT NULL,\n    context TEXT,                   -- JSON blob of context (variables, state)\n    stack_trace TEXT,\n    attempted_fix TEXT,\n    success BOOLEAN,\n    FOREIGN KEY(pattern_id) REFERENCES error_patterns(id)\n);\n'


def get_db_connection() -> sqlite3.Connection:
    try:
        conn = sqlite3.connect(DB_PATH, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        print(f"FATAL: Could not connect to Wisdom database at {DB_PATH}: {e}")
        raise


def initialize_wisdom_db():
    try:
        with get_db_connection() as conn:
            conn.executescript(SCHEMA)
    except sqlite3.Error as e:
        print(f"Error initializing Wisdom database: {e}")


def log_experiment(
    agent: str,
    experiment_type: str,
    hypothesis: Optional[str] = None,
    outcome_success: Optional[bool] = None,
    outcome_details: Optional[Dict[str, Any]] = None,
    duration_ms: Optional[float] = None,
):
    try:
        with get_db_connection() as conn:
            conn.execute(
                "\n                INSERT INTO experiments (timestamp, agent, experiment_type, hypothesis, outcome_success, outcome_details, duration_ms)\n                VALUES (?, ?, ?, ?, ?, ?, ?)\n                ",
                (
                    datetime.now(),
                    agent,
                    experiment_type,
                    hypothesis,
                    outcome_success,
                    json.dumps(outcome_details) if outcome_details else None,
                    duration_ms,
                ),
            )
    except sqlite3.Error as e:
        print(f"Error logging experiment to Wisdom DB: {e}")


def log_api_key_status(
    provider: str, api_key: str, status: str, error_message: Optional[str] = None
):
    if not api_key or not isinstance(api_key, str):
        return
    key_hash = hashlib.sha256(api_key.encode()).hexdigest()
    now = datetime.now()
    try:
        with get_db_connection() as conn:
            cursor = conn.execute(
                "SELECT last_working FROM api_key_health WHERE provider = ? AND key_hash = ?",
                (provider, key_hash),
            )
            row = cursor.fetchone()
            last_working = row["last_working"] if row else None
            if status == "ACTIVE":
                last_working = now
            conn.execute(
                "\n                INSERT INTO api_key_health (provider, key_hash, last_checked, last_working, status, error_message)\n                VALUES (?, ?, ?, ?, ?, ?)\n                ON CONFLICT(provider, key_hash) DO UPDATE SET\n                    last_checked = excluded.last_checked,\n                    last_working = COALESCE(excluded.last_working, api_key_health.last_working),\n                    status = excluded.status,\n                    error_message = excluded.error_message\n                ",
                (provider, key_hash, now, last_working, status, error_message),
            )
    except sqlite3.Error as e:
        print(f"Error logging API key status: {e}")


def _generate_error_signature(error_type: str, error_message: str) -> str:
    """Generates a unique signature for an error to group similar ones."""
    clean_msg = error_message[:50]
    return hashlib.md5(f"{error_type}:{clean_msg}".encode()).hexdigest()


def log_error(
    error_type: str,
    error_message: str,
    agent: str = "System",
    context: Optional[Dict[str, Any]] = None,
    stack_trace: Optional[str] = None,
):
    """
    Logs an error, automatically creating or updating its ErrorPattern.
    This is the core of the learning loop.
    """
    now = datetime.now()
    signature = _generate_error_signature(error_type, error_message)
    try:
        with get_db_connection() as conn:
            cursor = conn.execute(
                "SELECT id, occurrence_count FROM error_patterns WHERE signature = ?",
                (signature,),
            )
            row = cursor.fetchone()
            if row:
                pattern_id = row["id"]
                new_count = row["occurrence_count"] + 1
                conn.execute(
                    "UPDATE error_patterns SET last_occurrence = ?, occurrence_count = ? WHERE id = ?",
                    (now, new_count, pattern_id),
                )
            else:
                cursor = conn.execute(
                    "\n                    INSERT INTO error_patterns (error_type, signature, first_occurrence, last_occurrence, occurrence_count, status)\n                    VALUES (?, ?, ?, ?, 1, 'OPEN')\n                    ",
                    (error_type, signature, now, now),
                )
                pattern_id = cursor.lastrowid
            conn.execute(
                "\n                INSERT INTO error_logs (pattern_id, timestamp, agent, error_message, context, stack_trace)\n                VALUES (?, ?, ?, ?, ?, ?)\n                ",
                (
                    pattern_id,
                    now,
                    agent,
                    error_message,
                    json.dumps(context) if context else None,
                    stack_trace,
                ),
            )
    except sqlite3.Error as e:
        print(f"FATAL: Failed to log error to Wisdom DB: {e}")


def get_known_error_patterns(status: str = "OPEN") -> List[Dict[str, Any]]:
    """Retrieves known error patterns, useful for the Prevention Agent."""
    try:
        with get_db_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM error_patterns WHERE status = ? ORDER BY occurrence_count DESC",
                (status,),
            )
            return [dict(row) for row in cursor.fetchall()]
    except sqlite3.Error:
        return []


if __name__ == "__main__":
    print("Initializing AQUAL Wisdom Database...")
    initialize_wisdom_db()
    print("✅ Schema updated with Error Learning System.")
