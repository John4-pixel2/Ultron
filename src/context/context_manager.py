#!/usr/bin/env python3
"""
Context Window Manager

Optimiert die Nutzung von Context Windows für maximale Effizienz.
"""

import json
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional


@dataclass
class ContextEntry:
    """Ein einzelner Context-Eintrag."""

    id: str
    content: str
    timestamp: datetime
    size_tokens: int
    priority: float  # 0.0 - 1.0
    access_count: int = 0
    last_accessed: datetime = None

    def __post_init__(self):
        if self.last_accessed is None:
            self.last_accessed = self.timestamp


class ContextWindowManager:
    """Manager für optimierte Context Window Nutzung."""

    def __init__(self, max_tokens: int = 4000):
        self.max_tokens = max_tokens
        self.context_entries: Dict[str, ContextEntry] = {}
        self.current_usage = 0
        self.optimization_stats = {
            "total_optimizations": 0,
            "memory_saved": 0,
            "entries_evicted": 0,
        }

    def add_context(self, content: str, priority: float = 0.5) -> str:
        """Füge neuen Context hinzu."""
        entry_id = f"ctx_{int(time.time() * 1000)}"
        estimated_tokens = len(content.split()) * 1.3  # Grobe Schätzung

        entry = ContextEntry(
            id=entry_id,
            content=content,
            timestamp=datetime.now(),
            size_tokens=int(estimated_tokens),
            priority=priority,
        )

        # Prüfe ob optimiert werden muss
        if self.current_usage + entry.size_tokens > self.max_tokens:
            self._optimize_context()

        self.context_entries[entry_id] = entry
        self.current_usage += entry.size_tokens

        return entry_id

    def get_context(self, entry_id: str) -> Optional[str]:
        """Hole Context-Eintrag."""
        if entry_id in self.context_entries:
            entry = self.context_entries[entry_id]
            entry.access_count += 1
            entry.last_accessed = datetime.now()
            return entry.content
        return None

    def get_relevant_context(
        self, query: str, max_tokens: Optional[int] = None
    ) -> List[str]:
        """Hole relevantesten Context für Query."""
        if max_tokens is None:
            max_tokens = self.max_tokens

        # Sortiere nach Priorität und letztem Zugriff
        sorted_entries = sorted(
            self.context_entries.values(),
            key=lambda x: (x.priority, x.last_accessed),
            reverse=True,
        )

        relevant_context = []
        current_tokens = 0

        for entry in sorted_entries:
            if current_tokens + entry.size_tokens <= max_tokens:
                relevant_context.append(entry.content)
                current_tokens += entry.size_tokens
                entry.access_count += 1
                entry.last_accessed = datetime.now()
            else:
                break

        return relevant_context

    def _optimize_context(self):
        """Optimiere Context durch Entfernen alter/niedrig-priorität Einträge."""
        # Sortiere nach Entfernungskriterien
        entries_to_remove = sorted(
            self.context_entries.items(),
            key=lambda x: (x[1].priority, x[1].last_accessed, x[1].access_count),
        )

        removed_tokens = 0
        removed_count = 0

        # Entferne Einträge bis genug Platz frei ist
        for entry_id, entry in entries_to_remove:
            if self.current_usage <= self.max_tokens * 0.8:  # Behalte 20% Puffer
                break

            self.current_usage -= entry.size_tokens
            removed_tokens += entry.size_tokens
            removed_count += 1
            del self.context_entries[entry_id]

        # Update Statistiken
        self.optimization_stats["total_optimizations"] += 1
        self.optimization_stats["memory_saved"] += removed_tokens
        self.optimization_stats["entries_evicted"] += removed_count

    def get_statistics(self) -> Dict[str, Any]:
        """Hole Context Manager Statistiken."""
        return {
            "total_entries": len(self.context_entries),
            "current_usage": self.current_usage,
            "max_tokens": self.max_tokens,
            "utilization_percent": (self.current_usage / self.max_tokens) * 100,
            "optimization_stats": self.optimization_stats,
            "memory_efficiency": 1.0
            - (self.optimization_stats["memory_saved"] / max(self.current_usage, 1)),
        }


# Agent Integration
class ContextAwareAgent:
    """Agent mit optimiertem Context Management."""

    def __init__(self, agent_name: str, max_context_tokens: int = 4000):
        self.agent_name = agent_name
        self.context_manager = ContextWindowManager(max_context_tokens)
        self.performance_stats = {
            "total_queries": 0,
            "avg_response_time": 0,
            "context_hits": 0,
        }

    def add_knowledge(self, content: str, priority: float = 0.7):
        """Füge Wissen zum Agent-Context hinzu."""
        return self.context_manager.add_context(content, priority)

    def query_with_context(self, query: str) -> Dict[str, Any]:
        """Führe Query mit optimiertem Context aus."""
        start_time = time.time()

        # Hole relevanten Context
        relevant_context = self.context_manager.get_relevant_context(query)

        # Simuliere Verarbeitung mit Context
        response_time = (time.time() - start_time) * 1000

        # Update Statistiken
        self.performance_stats["total_queries"] += 1
        self.performance_stats["context_hits"] += len(relevant_context)

        # Berechne durchschnittliche Response Time
        if self.performance_stats["total_queries"] > 1:
            self.performance_stats["avg_response_time"] = (
                self.performance_stats["avg_response_time"]
                * (self.performance_stats["total_queries"] - 1)
                + response_time
            ) / self.performance_stats["total_queries"]
        else:
            self.performance_stats["avg_response_time"] = response_time

        return {
            "query": query,
            "context_entries": len(relevant_context),
            "response_time_ms": response_time,
            "context_usage": self.context_manager.current_usage,
            "context_efficiency": self.context_manager.get_statistics()[
                "memory_efficiency"
            ],
        }


# Demo
if __name__ == "__main__":
    # Erstelle Agent mit Context Management
    agent = ContextAwareAgent("demo_agent", max_context_tokens=2000)

    # Füge Wissen hinzu
    knowledge_base = [
        "Python is a high-level programming language.",
        "Machine learning requires large datasets.",
        "Context windows limit model memory.",
        "Optimization improves performance significantly.",
    ]

    for i, knowledge in enumerate(knowledge_base):
        agent.add_knowledge(knowledge, priority=0.8 - i * 0.1)

    # Teste Queries
    queries = [
        "What is Python?",
        "How does machine learning work?",
        "What are context windows?",
    ]

    print("🧠 Context Window Management Demo")
    print("=" * 50)

    for query in queries:
        result = agent.query_with_context(query)
        print(f"\nQuery: {query}")
        print(f"Context Entries: {result['context_entries']}")
        print(f"Response Time: {result['response_time_ms']:.1f}ms")
        print(f"Context Usage: {result['context_usage']} tokens")
        print(f"Efficiency: {result['context_efficiency']:.2%}")

    print(f"\n📊 Agent Statistics:")
    stats = agent.performance_stats
    print(f"Total Queries: {stats['total_queries']}")
    print(f"Avg Response Time: {stats['avg_response_time']:.1f}ms")
    print(f"Context Hits: {stats['context_hits']}")

    print(f"\n🔧 Context Manager Statistics:")
    ctx_stats = agent.context_manager.get_statistics()
    print(f"Total Entries: {ctx_stats['total_entries']}")
    print(f"Utilization: {ctx_stats['utilization_percent']:.1f}%")
    print(f"Memory Efficiency: {ctx_stats['memory_efficiency']:.2%}")
