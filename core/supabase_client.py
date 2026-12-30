# Dummy SupabaseClient for local development when Supabase is not configured
import logging

logger = logging.getLogger(__name__)

class SupabaseClient:
    def __init__(self, url=None, key=None):
        logger.warning("Using Dummy SupabaseClient. Supabase is not configured.")
        self.url = url
        self.key = key
        self.from_ = self._DummyQueryBuilder()

    def from_(self, table_name: str):
        logger.warning(f"Dummy SupabaseClient: Attempted to access table '{table_name}'.")
        return self._DummyQueryBuilder()

    class _DummyQueryBuilder:
        def select(self, columns: str = "*"):
            logger.warning(f"Dummy SupabaseClient: select('{columns}') called.")
            return self

        def eq(self, column: str, value: Any):
            logger.warning(f"Dummy SupabaseClient: eq('{column}', '{value}') called.")
            return self

        def insert(self, data: list):
            logger.warning(f"Dummy SupabaseClient: insert({data}) called.")
            return self

        def update(self, data: dict):
            logger.warning(f"Dummy SupabaseClient: update({data}) called.")
            return self

        def execute(self):
            logger.warning("Dummy SupabaseClient: execute() called. Returning dummy data.")
            return self._DummyResponse()

    class _DummyResponse:
        def __init__(self):
            self.data = []
            self.count = 0
            self.error = None
        
        @property
        def data(self):
            return self._data

        @data.setter
        def data(self, value):
            self._data = value

        @property
        def count(self):
            return self._count

        @count.setter
        def count(self, value):
            self._count = value

        @property
        def error(self):
            return self._error

        @error.setter
        def error(self, value):
            self._error = value

        def __getitem__(self, key):
            if key == 'data':
                return self.data
            elif key == 'count':
                return self.count
            elif key == 'error':
                return self.error
            raise KeyError(f"Key '{key}' not found in DummyResponse")

        def __contains__(self, key):
            return key in ['data', 'count', 'error']

from typing import Any
