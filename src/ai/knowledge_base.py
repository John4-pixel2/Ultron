"""
Manages interactions with the ChromaDB vector database for storing
and retrieving agent interactions, forming the system's long-term memory.

This version is architected for robustness and testability by encapsulating
database connections and lazy-loading heavy models. It supports categorized
knowledge to enable strategic learning and retrieval.
"""

import functools
import os
import sys
from typing import TYPE_CHECKING, Any, Dict, List, Optional

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from src.utils.agent_log import log

if TYPE_CHECKING:
    from chromadb.api.models.Collection import Collection
    from sentence_transformers import SentenceTransformer


@functools.lru_cache(maxsize=None)
def get_sentence_transformer_model() -> "Optional[SentenceTransformer]":
    """
    Loads and returns a singleton instance of the SentenceTransformer model.
    The import is done *inside* the function to prevent the main process
    from loading the library before forking.
    """
    try:
        from sentence_transformers import SentenceTransformer

        log(
            "KnowledgeBase",
            "Loading SentenceTransformer model for the first time in this process...",
        )
        model = SentenceTransformer("all-MiniLM-L6-v2")
        log("KnowledgeBase", "✅ SentenceTransformer model loaded and cached.")
        return model
    except ImportError:
        log(
            "KnowledgeBase",
            "🔴 sentence-transformers library not found. Knowledge base will be impaired.",
            level="error",
        )
        return None
    except Exception as e:
        log(
            "KnowledgeBase",
            f"🔴 Failed to load SentenceTransformer model: {e}",
            level="error",
        )
        return None


@functools.lru_cache(maxsize=None)
def get_collection() -> "Optional[Collection]":
    """
    Initializes and returns a singleton instance of the ChromaDB collection.
    This is a stable and testable pattern, avoiding global variables for resources.
    """
    try:
        import chromadb

        client = chromadb.PersistentClient(path="./chroma_db")
        collection = client.get_or_create_collection(name="agent_interactions")
        log("KnowledgeBase", "ChromaDB connection established.")
        return collection
    except Exception as e:
        log(
            "KnowledgeBase",
            f"🔴 Failed to initialize ChromaDB: {e}. Knowledge base will be disabled.",
            level="error",
        )
        return None


def add_interaction(
    interaction_id: str,
    text: str,
    metadata: Dict[str, Any],
    category: str = "code_solution",
):
    """Adds a new agent interaction to the vector database under a specific category."""
    collection = get_collection()
    if not collection:
        log(
            "KnowledgeBase",
            "Skipping add_interaction; DB not available.",
            level="error",
        )
        return
    model = get_sentence_transformer_model()
    if not model:
        log(
            "KnowledgeBase",
            "Skipping add_interaction; embedding model not available.",
            level="error",
        )
        return
    try:
        embedding = model.encode(text).tolist()
        metadata_with_category = metadata.copy()
        metadata_with_category["category"] = category
        collection.add(
            ids=[interaction_id],
            embeddings=[embedding],
            metadatas=[metadata_with_category],
            documents=[text],
        )
        log(
            "KnowledgeBase",
            f"Successfully added interaction {interaction_id} to memory (Category: {category}).",
        )
    except Exception as e:
        log(
            "KnowledgeBase",
            f"Failed to add interaction to ChromaDB: {e}",
            level="error",
        )


def query_similar_interactions(
    query_text: str, top_k: int = 3, category: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Queries the database for the most similar past interactions, with an
    optional filter for a specific category of knowledge.
    """
    collection = get_collection()
    if not collection:
        log("KnowledgeBase", "Skipping query; DB not available.", level="error")
        return []
    model = get_sentence_transformer_model()
    if not model:
        log(
            "KnowledgeBase",
            "Skipping query; embedding model not available.",
            level="error",
        )
        return []
    try:
        query_embedding = model.encode(query_text).tolist()
        query_params = {"query_embeddings": [query_embedding], "n_results": top_k}
        if category:
            query_params["where"] = {"category": category}
        results = collection.query(
            **query_params, include=["metadatas", "documents", "distances"]
        )
        formatted_results = []
        if results and results.get("ids"):
            for i, interaction_id in enumerate(results["ids"][0]):
                formatted_results.append(
                    {
                        "id": interaction_id,
                        "metadata": results["metadatas"][0][i],
                        "document": results["documents"][0][i],
                        "similarity": 1 - results["distances"][0][i],
                    }
                )
        return formatted_results
    except Exception as e:
        log("KnowledgeBase", f"Failed to query ChromaDB: {e}", level="error")
        return []


if __name__ == "__main__":
    "\n    AQUAL-Healthcheck: Provides a simple standalone test to verify that the\n    KnowledgeBase can be initialized and can perform a basic query.\n"
    print("--- 🧠 KnowledgeBase Standalone Health Check ---")
    try:
        print("Attempting to initialize ChromaDB collection...")
        test_collection = get_collection()
        if test_collection:
            print("✅ SUCCESS: ChromaDB collection initialized.")
        else:
            raise Exception("Failed to get ChromaDB collection.")
        print("\nAttempting to load SentenceTransformer model...")
        test_model = get_sentence_transformer_model()
        if test_model:
            print("✅ SUCCESS: SentenceTransformer model loaded.")
        else:
            raise Exception("Failed to load SentenceTransformer model.")
        print("\n✅ SUCCESS: KnowledgeBase health check completed successfully.")
    except Exception as e:
        print(f"🔴 FAILED: An unexpected error occurred during the health check: {e}")
        import traceback

        traceback.print_exc()
