"""
Database Agent

This module contains a specialized agent for interacting with a Supabase
database, handling tasks like table creation and data insertion.
"""

import os
from typing import Any, Dict, List

try:
    from supabase import Client, create_client
except ImportError:
    print(
        "WARNING: supabase library not found. DB Agent will be disabled. Run 'pip install supabase'"
    )
    create_client = None
    Client = None


class DatabaseAgent:
    """A sub-agent for interacting with a Supabase database."""

    def __init__(self):
        self.supabase: Client | None = None
        if create_client:
            url: str = os.environ.get("SUPABASE_URL")
            key: str = os.environ.get("SUPABASE_KEY")
            if url and key:
                self.supabase = create_client(url, key)
                print("INFO: DatabaseAgent connected to Supabase.")
            else:
                print(
                    "WARNING: SUPABASE_URL or SUPABASE_KEY not set. DatabaseAgent is disabled."
                )

    def is_available(self) -> bool:
        return self.supabase is not None

    def insert_products(self, products: List[Dict[str, Any]]) -> str:
        """
        Inserts a list of product dictionaries into the 'products' table.
        """
        if not self.is_available():
            return "Error: Database client is not available."
        try:
            data, count = self.supabase.table("products").insert(products).execute()
            return f"Successfully inserted {len(data[1])} products into the database."
        except Exception as e:
            return f"Error: Failed to insert data into Supabase. Details: {e}"
