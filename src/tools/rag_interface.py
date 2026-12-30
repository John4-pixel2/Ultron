import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class RetrievedKnowledgeItem:
    content: str
    source: str
    score: float

@dataclass
class RetrievalResult:
    query: str
    retrieved_knowledge: List[RetrievedKnowledgeItem]
    metadata: Dict[str, Any] = None

class SommelierRAGInterface:
    def __init__(self, model_type: str = "local"):
        self.model_type = model_type
        logger.warning(f"Using Dummy SommelierRAGInterface with model_type: {model_type}. RAG functionality is not active.")

    def retrieve_knowledge(
        self,
        query: str,
        sources: Optional[List[str]] = None,
        limit: int = 5,
        similarity_threshold: float = 0.7,
    ) -> RetrievalResult:
        """
        Dummy implementation for retrieving knowledge.
        """
        logger.warning(f"Dummy RAG: retrieve_knowledge called for query: '{query}'")
        # Return some dummy knowledge for demonstration
        dummy_items = [
            RetrievedKnowledgeItem(
                content="Dummy knowledge about banking regulations.",
                source="internal_docs",
                score=0.9
            ),
            RetrievedKnowledgeItem(
                content="Dummy knowledge about financial products.",
                source="product_catalog",
                score=0.85
            )
        ]
        return RetrievalResult(query=query, retrieved_knowledge=dummy_items[:limit])

    def query(self, query: str) -> str:
        """
        Dummy implementation for RAG query.
        """
        logger.warning(f"Dummy RAG: query called for: '{query}'")
        return f"Dummy RAG response for: '{query}'"
