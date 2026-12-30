"""
Vector Database Module for Weaviate Integration

This module provides a high-level interface for interacting with Weaviate,
including schema management, batch operations, and error handling.
"""

import hashlib
import json
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import weaviate
from weaviate.classes.config import DataType, Property

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("vector_db.log")],
)
logger = logging.getLogger(__name__)
from weaviate.classes.config import Configure, DataType, Property

CODE_MAP_SCHEMA = {
    "class": "CodeMap",
    "description": "A mapping of code structure and relationships",
    "properties": [
        {
            "name": "file_path",
            "dataType": ["text"],
            "description": "Path to the source file",
        },
        {
            "name": "file_hash",
            "dataType": ["text"],
            "description": "Hash of the file content",
        },
        {
            "name": "imports",
            "dataType": ["text[]"],
            "description": "List of imported modules",
        },
        {
            "name": "classes",
            "dataType": ["text"],
            "description": "JSON string of classes in the file",
        },
        {
            "name": "functions",
            "dataType": ["text"],
            "description": "JSON string of functions in the file",
        },
        {
            "name": "last_updated",
            "dataType": ["date"],
            "description": "When this file was last processed",
        },
        {
            "name": "project_name",
            "dataType": ["text"],
            "description": "Name of the project",
        },
    ],
}


class VectorDBManager:
    """Manages Weaviate database connections and operations."""

    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, url: str = "http://localhost:8080", enable_logging: bool = True):
        """Initialize the VectorDBManager with Weaviate connection URL."""
        self.url = url
        self.client = None
        self.grpc_port = 50051
        self.enable_logging = enable_logging
        self._initialized = False
        self._initialize_client()
        self._initialized = True
        if enable_logging:
            logger.info(f"Initializing VectorDBManager with URL: {url}")

    def _initialize_client(self):
        """Initialize the Weaviate client with connection pooling and gRPC support."""
        try:
            self.client = weaviate.connect_to_local(
                host="localhost",
                port=8080,
                grpc_port=50051,
                additional_config=weaviate.classes.init.AdditionalConfig(
                    timeout=weaviate.classes.init.Timeout(init=10, query=60)
                ),
            )
            if not self.client.is_ready():
                raise ConnectionError("Failed to connect to Weaviate: Client not ready")
            logger.info(f"Successfully connected to Weaviate at {self.url}")
        except Exception as e:
            logger.error(f"Failed to connect to Weaviate at {self.url}: {str(e)}")
            raise RuntimeError(f"Failed to connect to Weaviate at {self.url}: {str(e)}")

    def connect(self) -> bool:
        """Establish connection to Weaviate instance."""
        try:
            if not self.client or not self.client.is_ready():
                self._initialize_client()
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Weaviate at {self.url}: {str(e)}")
            return False

    def ensure_schema(self, class_name: str = "CodeMap") -> bool:
        """Ensure the schema exists and is up-to-date."""
        if not self.client or not self.client.is_ready():
            if not self.connect():
                return False
        try:
            collections = self.client.collections.list_all()
            if class_name not in collections:
                properties = []
                type_mapping = {
                    "text": DataType.TEXT,
                    "text[]": DataType.TEXT_ARRAY,
                    "object": DataType.OBJECT,
                    "date": DataType.DATE,
                }
                for prop in CODE_MAP_SCHEMA["properties"]:
                    prop_type = prop["dataType"][0]
                    if prop_type not in type_mapping:
                        logger.warning(
                            f"Unsupported data type: {prop_type}. Defaulting to TEXT."
                        )
                        prop_type = "text"
                    properties.append(
                        Property(
                            name=prop["name"],
                            data_type=type_mapping[prop_type],
                            description=prop.get("description", ""),
                        )
                    )
                collection = self.client.collections.create(
                    name=CODE_MAP_SCHEMA["class"],
                    properties=properties,
                    description=CODE_MAP_SCHEMA["description"],
                    vectorizer_config=None,
                )
                logger.info(f"Created schema for class: {class_name}")
                collections = self.client.collections.list_all()
                if class_name not in collections:
                    raise RuntimeError(
                        f"Failed to verify schema creation for {class_name}"
                    )
                logger.info(f"Verified schema for {class_name} exists")
            return True
        except Exception as e:
            logger.error(f"Failed to ensure schema for {class_name}: {str(e)}")
            return False

    def store_code_map_batch(
        self,
        code_maps: List[Dict[str, Any]],
        batch_size: int = 50,
        class_name: str = "CodeMap",
    ) -> Dict[str, int]:
        """
        Store multiple code maps in batches.

        Args:
            code_maps: List of code map dictionaries
            batch_size: Number of items to process in each batch
            class_name: Target Weaviate class name

        Returns:
            Dictionary with counts of successful and failed operations
        """
        if not self.client or not self.client.is_connected():
            if not self.connect():
                return {
                    "success": 0,
                    "failed": len(code_maps),
                    "errors": ["Failed to connect to Weaviate"],
                }
        if not self.ensure_schema(class_name):
            return {
                "success": 0,
                "failed": len(code_maps),
                "errors": ["Schema validation failed"],
            }
        success = 0
        errors = []
        try:
            collection = self.client.collections.get(class_name)
            for i in range(0, len(code_maps), batch_size):
                batch = code_maps[i : i + batch_size]
                try:
                    with collection.batch.dynamic() as batch_processor:
                        for item in batch:
                            item.setdefault(
                                "last_updated", datetime.utcnow().isoformat()
                            )
                            if "file_hash" not in item and "file_path" in item:
                                item["file_hash"] = self._calculate_file_hash(
                                    item["file_path"]
                                )
                            batch_processor.add(properties=item)
                    success += len(batch)
                    logger.debug(
                        f"Processed batch {i // batch_size + 1}: {len(batch)} items"
                    )
                except Exception as e:
                    errors.append(str(e))
                    logger.error(
                        f"Error processing batch {i // batch_size + 1}: {str(e)}"
                    )
            return {
                "success": success,
                "failed": len(code_maps) - success,
                "errors": errors,
            }
        except Exception as e:
            logger.error(f"Fatal error in batch processing: {str(e)}")
            return {
                "success": success,
                "failed": len(code_maps) - success,
                "errors": [f"Fatal error: {str(e)}"] + errors,
            }

    def _calculate_file_hash(self, file_path: str) -> str:
        """Calculate SHA-256 hash of a file's content."""
        try:
            with open(file_path, "rb") as f:
                return hashlib.sha256(f.read()).hexdigest()
        except Exception as e:
            logger.warning(f"Could not calculate hash for {file_path}: {str(e)}")
            return ""

    def __del__(self):
        """Clean up resources."""
        self.close()

    def close(self):
        """Explicitly close the Weaviate client connection."""
        if hasattr(self, "client") and self.client:
            try:
                self.client.close()
                logger.info("Closed Weaviate connection")
            except Exception as e:
                logger.error(f"Error closing Weaviate connection: {str(e)}")
            logger.info("Closed Weaviate connection")

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


db_manager = VectorDBManager()


def get_weaviate_client():
    """
    Get a Weaviate client instance (legacy compatibility).

    Returns:
        weaviate.WeaviateClient: Configured Weaviate client instance
    """
    try:
        db_manager.connect()
        return db_manager.client
    except Exception as e:
        logger.error(f"Failed to get Weaviate client: {str(e)}")
        raise


def store_in_weaviate(
    client: weaviate.WeaviateClient, data: Dict[str, Any], class_name: str = "CodeMap"
) -> Dict[str, Any]:
    """
    Store a single object in Weaviate (legacy compatibility).

    Args:
        client: Weaviate client instance
        data: Data to store
        class_name: Target class name

    Returns:
        Dictionary with operation status
    """
    if not db_manager.client or not db_manager.client.is_connected():
        if not db_manager.connect():
            return {"status": "error", "message": "Failed to connect to Weaviate"}
    result = db_manager.store_code_map_batch([data], class_name=class_name)
    if result["success"] > 0:
        return {"status": "success", "uuid": ""}
    else:
        return {
            "status": "error",
            "message": "; ".join(result.get("errors", ["Unknown error"])),
        }


def ensure_code_map_schema() -> bool:
    """Ensure the CodeMap schema exists in the database."""
    try:
        if not db_manager:
            logger.error("Database manager is not initialized")
            return False
        return db_manager.ensure_schema("CodeMap")
    except Exception as e:
        logger.error(f"Failed to ensure CodeMap schema: {str(e)}")
        return False
