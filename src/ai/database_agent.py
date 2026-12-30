"""
Database Agent

This agent is responsible for all interactions with the external Supabase
PostgreSQL database. It handles connections, schema management, and provides
a clean interface for other agents to store and retrieve structured data,
including the AI Component Registry.
"""

import os
from typing import Any, Dict, List, Optional

from src.utils.agent_log import log

try:
    from supabase import Client, create_client
except ImportError:
    log(
        "DatabaseAgent",
        "Supabase library not found. Database features will be disabled.",
        level="warning",
    )
    create_client = None
    Client = None


class DatabaseAgent:
    """Handles all database interactions for the swarm."""

    def __init__(self):
        """Initializes the Supabase client and ensures the schema is ready."""
        self.client: Optional[Client] = None
        self.enabled = False
        if create_client:
            url = os.environ.get("SUPABASE_URL")
            key = os.environ.get("SUPABASE_KEY")
            if url and key:
                try:
                    self.client = create_client(url, key)
                    log("DatabaseAgent", "Connection to Supabase established.")
                    self.enabled = True
                    self._ensure_schema()
                except Exception as e:
                    log(
                        "DatabaseAgent",
                        f"Supabase connection failed: {e}",
                        level="error",
                    )
                    self.client = None
                    self.enabled = False

    def is_enabled(self) -> bool:
        """Returns True if the agent is connected to the database."""
        return self.enabled

    def _ensure_schema(self):
        """Creates the 'ai_components' table if it doesn't exist."""
        if not self.is_enabled():
            return
        try:
            self.client.table("ai_components").select("id").limit(1).execute()
        except Exception:
            log(
                "DatabaseAgent",
                "Table 'ai_components' not found. Please create it in your Supabase dashboard with the following SQL:",
                level="warning",
            )
            create_table_sql = "\n            CREATE TABLE public.ai_components (\n                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),\n                name TEXT NOT NULL UNIQUE,\n                component_type TEXT NOT NULL,\n                description TEXT,\n                file_path TEXT,\n                created_at TIMESTAMPTZ DEFAULT now()\n            );\n            "
            print(create_table_sql)

    def execute_query(self, query: str) -> Dict[str, Any]:
        """Executes a raw SELECT SQL query against the database."""
        if not self.is_enabled():
            return {"success": False, "error": "Database is not enabled."}
        try:
            raise NotImplementedError(
                "Raw SQL execution via rpc() is not fully implemented."
            )
        except Exception as e:
            log("DatabaseAgent", f"Failed to execute query: {e}", level="error")
            return {"success": False, "error": str(e)}

    def insert_data(
        self, table_name: str, data: List[Dict[str, Any]], upsert=False
    ) -> Dict[str, Any]:
        """Inserts a list of dictionaries into a specified table."""
        if not self.is_enabled():
            return {"success": False, "error": "Database is not enabled."}
        try:
            response = (
                self.client.table(table_name).upsert(data)
                if upsert
                else self.client.table(table_name).insert(data).execute()
            )
            return {"success": True, "data": response.data}
        except Exception as e:
            log("DatabaseAgent", f"Failed to insert data: {e}", level="error")
            return {"success": False, "error": str(e)}

    def register_component(
        self, name: str, component_type: str, description: str, file_path: str
    ) -> Dict[str, Any]:
        """Registers or updates an AI component in the registry."""
        data_to_insert = {
            "name": name,
            "component_type": component_type,
            "description": description,
            "file_path": file_path,
        }
        return self.insert_data("ai_components", [data_to_insert], upsert=True)

    def get_component_info(self, name: str) -> Dict[str, Any]:
        """Retrieves information about a specific component by its name."""
        if not self.is_enabled():
            return {"success": False, "error": "Database is not enabled."}
        try:
            response = (
                self.client.table("ai_components")
                .select("*")
                .eq("name", name)
                .limit(1)
                .execute()
            )
            if response.data:
                return {"success": True, "data": response.data[0]}
            else:
                return {"success": False, "error": f"Component '{name}' not found."}
        except Exception as e:
            log(
                "DatabaseAgent",
                f"Failed to get component info for '{name}': {e}",
                level="error",
            )
            return {"success": False, "error": str(e)}

    def list_components(self, component_type: Optional[str] = None) -> Dict[str, Any]:
        """Lists all components, optionally filtering by type."""
        if not self.is_enabled():
            return {"success": False, "error": "Database is not enabled."}
        try:
            query = self.client.table("ai_components").select(
                "name, component_type, description"
            )
            if component_type:
                query = query.eq("component_type", component_type)
            response = query.execute()
            return {"success": True, "data": response.data}
        except Exception as e:
            log("DatabaseAgent", f"Failed to list components: {e}", level="error")
            return {"success": False, "error": str(e)}
