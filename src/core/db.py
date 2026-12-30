import logging
import os
from typing import Any, Dict, List, Optional, Union

import aiosqlite

logger = logging.getLogger(__name__)


class Database:
    _instance = None
    _test_mode = False
    _db_path = "data/app.db"

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    async def connect(self):
        """Initialize the database connection asynchronously."""
        if self._test_mode:
            self.conn = await aiosqlite.connect(":memory:")
            logger.info("Initialized in-memory SQLite database for testing")
        else:
            os.makedirs("data", exist_ok=True)
            self.conn = await aiosqlite.connect(self._db_path)
            logger.info(f"Initialized SQLite database at {self._db_path}")
        await self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.row_factory = aiosqlite.Row

    @classmethod
    def set_test_mode(cls, test_mode: bool = True):
        """Set test mode for the database.

        Args:
            test_mode: If True, use in-memory SQLite for testing.
        """
        cls._test_mode = test_mode
        if cls._instance is not None and hasattr(cls._instance, "conn"):
            import asyncio

            asyncio.create_task(cls._instance.close())
            cls._instance = None

    async def execute(self, query: str, params: tuple = ()) -> int:
        """Execute a query and return the last row ID.

        Args:
            query: SQL query to execute
            params: Query parameters

        Returns:
            int: Last inserted row ID
        """
        try:
            cursor = await self.conn.execute(query, params)
            await self.conn.commit()
            return cursor.lastrowid
        except Exception as e:
            await self.conn.rollback()
            logger.error(
                f"Error executing query: {e}\nQuery: {query}\nParams: {params}"
            )
            raise

    async def fetch_one(
        self, query: str, params: tuple = ()
    ) -> Optional[Dict[str, Any]]:
        """Fetch a single row from the database.

        Args:
            query: SQL query to execute
            params: Query parameters

        Returns:
            Optional[Dict[str, Any]]: Row as a dictionary, or None if no results
        """
        try:
            cursor = await self.conn.execute(query, params)
            row = await cursor.fetchone()
            return dict(row) if row else None
        except Exception as e:
            logger.error(f"Error fetching one: {e}\nQuery: {query}\nParams: {params}")
            raise

    async def fetch_all(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """Fetch all rows from a query.

        Args:
            query: SQL query to execute
            params: Query parameters

        Returns:
            List[Dict[str, Any]]: List of rows as dictionaries
        """
        try:
            cursor = await self.conn.execute(query, params)
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Error fetching all: {e}\nQuery: {query}\nParams: {params}")
            raise

    async def close(self):
        """Close the database connection."""
        if hasattr(self, "conn"):
            await self.conn.close()
            logger.info("Database connection closed")

    async def __aenter__(self):
        """Async context manager entry."""
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()


db = Database()
