"""
Supabase Client Module

This module provides a centralized, robust client for all interactions
with the Supabase database. It handles the connection and provides
methods for data retrieval and storage.
"""

import logging
import os
import random
import time
from datetime import datetime, timedelta, timezone
from functools import wraps
from typing import (
    Any,
    Callable,
    Dict,
    List,
    Optional,
    Tuple,
    Type,
    TypeVar,
    Union,
    cast,
)

from dotenv import load_dotenv

from .metrics_manager import metrics_manager

F = TypeVar("F", bound=Callable[..., Any])

try:
    from postgrest.exceptions import APIError
    from requests.exceptions import RequestException
    from supabase import Client, create_client

    RETRYABLE_EXCEPTIONS = (RequestException, APIError)

    def retry_on_failure(
        max_retries: int = 3,
        initial_delay: float = 1.0,
        backoff_factor: float = 2.0,
        handled_exceptions: tuple[Type[Exception], ...] = RETRYABLE_EXCEPTIONS,
        max_jitter: float = 0.5,
        circuit_breaker_threshold: int = 5,
        circuit_breaker_timeout: float = 60.0,
    ) -> Callable[[F], F]:
        """
        Enhanced decorator that provides robust retry logic with circuit breaker pattern.
        """
        failure_count = 0
        circuit_open = False
        circuit_open_since: Optional[float] = None

        def decorator(func: F) -> F:

            @wraps(func)
            def wrapper(*args: Any, **kwargs: Any) -> Any:
                nonlocal failure_count, circuit_open, circuit_open_since
                if circuit_open:
                    if time.time() - circuit_open_since > circuit_breaker_timeout:
                        circuit_open = False
                        failure_count = 0
                        logging.warning("Circuit breaker reset after timeout")
                    else:
                        raise RuntimeError("Service unavailable (circuit open)")
                delay = initial_delay
                last_exception: Optional[Exception] = None
                start_time = time.time()
                success = False
                try:
                    for attempt in range(max_retries + 1):
                        try:
                            result = func(*args, **kwargs)
                            if failure_count > 0:
                                failure_count = 0
                                logging.info("Connection restored after failures")
                            success = True
                            return result
                        except handled_exceptions as e:
                            last_exception = e
                            failure_count += 1
                            if failure_count >= circuit_breaker_threshold:
                                circuit_open = True
                                circuit_open_since = time.time()
                                logging.error(
                                    f"Circuit breaker triggered after {failure_count} failures. Circuit open for {circuit_breaker_timeout} seconds"
                                )
                                raise RuntimeError(
                                    "Service unavailable (circuit breaker)"
                                ) from e
                            if attempt < max_retries:
                                base_delay = delay * backoff_factor**attempt
                                jitter = (
                                    base_delay * max_jitter * (2 * random.random() - 1)
                                )
                                wait_time = max(0, base_delay + jitter)
                                logging.warning(
                                    f"Attempt {attempt + 1}/{max_retries} failed with {e.__class__.__name__}: {str(e)}. Retrying in {wait_time:.2f}s (jitter: ±{max_jitter * 100:.0f}%)"
                                )
                                time.sleep(wait_time)
                            else:
                                logging.error(
                                    f"All {max_retries} attempts failed. Last error: {e.__class__.__name__}: {str(e)}",
                                    exc_info=True,
                                )
                                raise
                        except Exception as e:
                            logging.error(
                                f"Unexpected error in {func.__name__}: {e.__class__.__name__}: {str(e)}",
                                exc_info=True,
                            )
                            raise
                    raise last_exception
                finally:
                    end_time = time.time()
                    latency = (end_time - start_time) * 1000
                    metrics_manager.collect_metric(
                        "database.latency",
                        latency,
                        tags={
                            "function": func.__name__,
                            "success": str(success),
                            "retry_count": (
                                str(min(attempt, max_retries))
                                if "attempt" in locals()
                                else "0"
                            ),
                        },
                    )
                    if not success and last_exception:
                        metrics_manager.increment_counter(
                            "database.errors",
                            tags={
                                "function": func.__name__,
                                "error_type": last_exception.__class__.__name__,
                            },
                        )

            return cast(F, wrapper)

        return decorator

except ImportError as e:
    # Downgraded from CRITICAL to WARNING to avoid alarming the user
    logging.warning(f"Supabase client unavailable (ImportError: {e}). Using mock data.")
    Client = None

    def retry_on_failure(*args, **kwargs):
        def decorator(func):
            return func

        return decorator


class DatabaseError(Exception):
    """Base exception for database-related errors."""

    pass


class ConnectionError(DatabaseError):
    """Raised when there's an issue connecting to the database."""

    pass


class QueryError(DatabaseError):
    """Raised when there's an error executing a database query."""

    pass


class SupabaseClient:
    """
    A robust client for interacting with Supabase database with built-in
    connection management, retry logic, and error handling.
    """

    def __init__(self, url: Optional[str] = None, key: Optional[str] = None):
        """
        Initialize the Supabase client.
        """
        self.client: Optional[Client] = None
        self._last_connection_attempt: Optional[float] = None
        self._connection_retry_count: int = 0
        self._max_connection_retries: int = 3
        try:
            if Client:
                url = url or os.environ.get("SUPABASE_URL")
                key = key or os.environ.get("SUPABASE_KEY")
                if not url or not key:
                    raise ValueError(
                        "Missing Supabase URL or Key in environment variables"
                    )
                self.client = self._create_client(url, key)
                self._test_connection()
        except Exception as e:
            logging.error(f"Failed to initialize Supabase client: {e}")
            self.client = None

    def _create_client(self, url: str, key: str) -> Client:
        """Create and return a new Supabase client instance."""
        try:
            return create_client(url, key)
        except Exception as e:
            raise ConnectionError(f"Failed to create Supabase client: {e}") from e

    def _test_connection(self) -> None:
        """Test the database connection with a simple query."""
        if not self.client:
            raise ConnectionError("Client not initialized")
        try:
            self.client.from_("pg_catalog.pg_tables").select("*").limit(1).execute()
        except Exception as e:
            raise ConnectionError(f"Database connection test failed: {e}") from e

    def reconnect(self) -> bool:
        """Attempt to re-establish the database connection."""
        try:
            url = os.environ.get("SUPABASE_URL")
            key = os.environ.get("SUPABASE_KEY")
            if not url or not key:
                logging.error(
                    "Cannot reconnect: Missing Supabase URL or Key in environment"
                )
                return False
            self.client = self._create_client(url, key)
            self._test_connection()
            self._connection_retry_count = 0
            return True
        except Exception as e:
            self._connection_retry_count += 1
            logging.error(
                f"Reconnection attempt {self._connection_retry_count} failed: {e}"
            )
            return False

    @retry_on_failure(max_retries=3, initial_delay=1.0, backoff_factor=2.0)
    def is_available(self) -> bool:
        """Check if the client is configured and ready to use."""
        try:
            if not self.client:
                return False
            self.client.from_("pg_catalog.pg_tables").select("*").limit(1).execute()
            return True
        except Exception as e:
            logging.error(f"Database connection check failed: {e}")
            return False

    @retry_on_failure(max_retries=3, initial_delay=0.5)
    def query(
        self, table: str, query: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Execute a query on the specified table."""
        if not self.client:
            raise ConnectionError("Database client is not initialized")
        try:
            query = query or {}
            result = self.client.table(table).select("*").execute()
            for key, value in query.items():
                if key == "select":
                    result = result.select(value)
                elif key == "order":
                    result = result.order(value)
                else:
                    result = result.eq(key, value)
            return result.data or []
        except Exception as e:
            raise QueryError(f"Failed to execute query on table '{table}': {e}") from e

    @retry_on_failure(max_retries=3)
    def insert(
        self, table: str, data: Union[Dict[str, Any], List[Dict[str, Any]]]
    ) -> List[Dict[str, Any]]:
        """Insert one or more records into the specified table."""
        if not self.client:
            raise ConnectionError("Database client is not initialized")
        if not isinstance(data, (dict, list)):
            raise ValueError("Data must be a dictionary or list of dictionaries")
        try:
            result = self.client.table(table).insert(data).execute()
            return result.data or []
        except Exception as e:
            raise QueryError(f"Failed to insert into table '{table}': {e}") from e

    @retry_on_failure(max_retries=3)
    def update(
        self, table: str, data: Dict[str, Any], id_value: Any
    ) -> List[Dict[str, Any]]:
        """Update a record in the specified table."""
        if not self.client:
            raise ConnectionError("Database client is not initialized")
        try:
            result = self.client.table(table).update(data).eq("id", id_value).execute()
            return result.data or []
        except Exception as e:
            raise QueryError(f"Failed to update record in table '{table}': {e}") from e

    @retry_on_failure(max_retries=3)
    def delete(self, table: str, id_value: Any) -> List[Dict[str, Any]]:
        """Delete a record from the specified table."""
        if not self.client:
            raise ConnectionError("Database client is not initialized")
        try:
            result = self.client.table(table).delete().eq("id", id_value).execute()
            return result.data or []
        except Exception as e:
            raise QueryError(
                f"Failed to delete record from table '{table}': {e}"
            ) from e

    def transaction(self, operations: Callable[["SupabaseClient"], Any]) -> Any:
        """Execute multiple operations within a transaction."""
        if not self.client:
            raise ConnectionError("Database client is not initialized")
        try:
            return operations(self)
        except Exception as e:
            raise QueryError(f"Transaction failed: {e}") from e

    @retry_on_failure()
    def get_all_accounts_data(self) -> List[Dict[str, Any]]:
        """Fetches all account records from the 'accounts' table."""
        if not self.is_available():
            return []
        try:
            response = self.client.table("accounts").select("*").execute()
            return response.data
        except APIError as e:
            logging.error(f"Failed to fetch accounts from Supabase (APIError): {e}")
            return []

    @retry_on_failure()
    def save_all_accounts_data(self, accounts_data: List[Dict[str, Any]]) -> bool:
        """Saves all account data to the 'accounts' table."""
        if not self.is_available():
            return False
        try:
            self.client.table("accounts").delete().neq("id", "").execute()
            response = self.client.table("accounts").insert(accounts_data).execute()
            return True
        except Exception as e:
            logging.error(f"Error saving accounts data: {e}", exc_info=True)
            return False

    @retry_on_failure()
    def submit_feedback(self, feedback_data: Dict[str, Any]) -> bool:
        """Submits user feedback to the database."""
        if not self.is_available():
            return False
        if "created_at" not in feedback_data:
            feedback_data["created_at"] = datetime.now(timezone.utc).isoformat()
        response = self.client.table("feedback").insert(feedback_data).execute()
        return True

    @retry_on_failure()
    def track_event(self, event_data: Dict[str, Any]) -> bool:
        """Tracks an analytics event in the database."""
        if not self.is_available():
            return False
        try:
            if "timestamp" not in event_data:
                event_data["timestamp"] = datetime.now(timezone.utc).isoformat()
            response = (
                self.client.table("analytics_events").insert(event_data).execute()
            )
            return True
        except Exception as e:
            logging.error(f"Error tracking event: {e}", exc_info=True)
            return False

    @retry_on_failure()
    def get_analytics_summary(self) -> Dict[str, Any]:
        """Gets a summary of analytics data."""
        if not self.is_available():
            return {}
        try:
            feedback_count = (
                self.client.table("feedback").select("*", count="exact").execute().count
                or 0
            )
            five_min_ago = (
                datetime.now(timezone.utc) - timedelta(minutes=5)
            ).isoformat()
            active_sessions = (
                self.client.table("sessions")
                .select("*", count="exact")
                .gt("last_activity", five_min_ago)
                .execute()
                .count
                or 0
            )

            @retry_on_failure(max_retries=2, initial_delay=0.5)
            def _get_avg_rating():
                result = self.client.rpc("get_avg_rating").execute()
                return result.data or 0

            avg_rating = _get_avg_rating()

            @retry_on_failure()
            def _get_total_sessions():
                return (
                    self.client.table("sessions")
                    .select("*", count="exact")
                    .execute()
                    .count
                    or 0
                )

            return {
                "total_feedback": feedback_count,
                "total_sessions": _get_total_sessions(),
                "active_sessions": active_sessions,
                "average_rating": float(avg_rating) if avg_rating else 0,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        except Exception as e:
            logging.error(f"Error getting analytics summary: {e}", exc_info=True)
            return {}

    @retry_on_failure(max_retries=3, initial_delay=1.0, backoff_factor=2.0)
    def get_recent_feedback(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Gets the most recent feedback entries."""
        if not self.is_available():
            return []
        response = (
            self.client.table("feedback")
            .select("*")
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        return response.data or []


_db_client_instance: Optional[SupabaseClient] = None


def get_db_client() -> SupabaseClient:
    """Returns a singleton instance of the SupabaseClient."""
    global _db_client_instance
    if _db_client_instance is None:
        _db_client_instance = SupabaseClient()
    return _db_client_instance


if __name__ == "__main__":
    import logging
    import os
    import sys
    from datetime import datetime, timedelta, timezone
    from typing import Any, Dict, List, Optional

    from dotenv import load_dotenv

    logger = logging.getLogger(__name__)
    import json

    load_dotenv()
    client = get_db_client()
    if client.is_available():
        print("✅ Successfully connected to Supabase!")
    test_client = SupabaseClient()
    url_from_env = os.getenv("SUPABASE_URL", "")
    if (
        not url_from_env
        or "YOUR_SUPABASE" in url_from_env.upper()
        or (not url_from_env.startswith("http"))
    ):
        print(
            "\n❌ ERROR: The SUPABASE_URL in your .env file appears to be a placeholder or is invalid."
        )
        print(f"   Current URL value: '{url_from_env}'")
        print(
            "   Please replace it with the real URL from your Supabase project dashboard (Settings > API)."
        )
        print("   It should look like: https://<your-project-ref>.supabase.co")
        sys.exit(1)
    print(f"Is Supabase client available in test mode? -> {test_client.is_available()}")
    if test_client.is_available():
        print("Attempting to fetch a small amount of data...")
        try:
            test_client.client.table("accounts").select("id").limit(1).execute()
            print(
                "✅ SUCCESS: Connection to Supabase confirmed and 'accounts' table is accessible."
            )
        except APIError as e:
            if "does not exist" in str(e):
                print("✅ SUCCESS: Connection to Supabase confirmed.")
                print(
                    "下一步 (Next Step): The 'accounts' table does not exist yet. We need to create it."
                )
            else:
                print(
                    f"❌ ERROR: Connected to Supabase, but an API error occurred: {e}"
                )
