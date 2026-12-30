import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class SearchResult:
    """Represents a search result with relevance score and metadata."""

    file_path: str
    score: float
    metadata: Dict[str, Any] = None
    context: str = ""
    search_type: str = "text"

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "file_path": self.file_path,
            "score": self.score,
            "metadata": self.metadata or {},
            "context": self.context,
            "search_type": self.search_type,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SearchResult":
        """Create from dictionary."""
        return cls(
            file_path=data["file_path"],
            score=data["score"],
            metadata=data.get("metadata", {}),
            context=data.get("context", ""),
            search_type=data.get("search_type", "text"),
        )


class BasePlugin:
    """Base class for all supervisor plugins."""

    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.logger = logging.getLogger(self.__class__.__name__)
        self.initialized = False

    async def initialize(self) -> None:
        """Initialize plugin resources."""
        if not self.initialized:
            await self._setup()
            self.initialized = True

    async def _setup(self) -> None:
        """Plugin-specific setup. Override in subclasses."""
        pass

    async def process(self, query: str, context: Dict = None) -> List[SearchResult]:
        """
        Process query and return results.

        Args:
            query: The search query
            context: Additional context for the search

        Returns:
            List of search results
        """
        raise NotImplementedError("Subclasses must implement process()")

    async def cleanup(self) -> None:
        """Clean up resources."""
        pass

    def __str__(self) -> str:
        return self.__class__.__name__
