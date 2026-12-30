"""Test configuration for Supabase tests."""

import os
from pathlib import Path

TEST_DB_CONFIG = {
    "SUPABASE_URL": os.getenv("TEST_SUPABASE_URL", "https://test.supabase.co"),
    "SUPABASE_KEY": os.getenv("TEST_SUPABASE_KEY", "test-key"),
}


def apply_test_config():
    """Apply test configuration to environment variables."""
    for key, value in TEST_DB_CONFIG.items():
        os.environ[key] = value
