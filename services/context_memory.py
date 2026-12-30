"""
🧠 Context Memory Service for Master Sommelier
Persistent user/project context across sessions

Part of Phase 3: Memory & Personalization
"""

import json
import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
import hashlib


@dataclass
class ContextEntry:
    """Single context memory entry"""
    user_id: str
    key: str
    value: Any
    scope: str  # session, user, project, global
    timestamp: str
    access_count: int
    last_accessed: Optional[str] = None
    tags: List[str] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []


class ContextMemory:
    """
    Persistent context memory for contextual AI assistance
    
    Features:
    - Multi-scope storage (session/user/project/global)
    - Semantic retrieval with keyword matching
    - Usage-based ranking (frequently accessed = more relevant)
    - Automatic cleanup of old entries
    """
    
    def __init__(self, user_id: str, storage_path: Optional[Path] = None):
        self.user_id = str(user_id)
        self.storage_path = storage_path or Path(".knowledge/context_memory.json")
        self._cache: Dict[str, ContextEntry] = {}
        self._dirty = False
        self._load_storage()
    
    def _load_storage(self):
        """Load persisted context from disk"""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                    for entry_data in data.get("entries", []):
                        if entry_data["user_id"] == self.user_id:
                            entry = ContextEntry(**entry_data)
                            cache_key = f"{entry.scope}:{entry.key}"
                            self._cache[cache_key] = entry
            except Exception as e:
                print(f"⚠️ Failed to load context memory: {e}")
    
    async def store(
        self, 
        key: str, 
        value: Any, 
        scope: str = "session",
        tags: Optional[List[str]] = None,
        persist: bool = True
    ) -> bool:
        """
        Store context entry
        
        Args:
            key: Context key (e.g., "last_project", "preferred_agent")
            value: Context value (any JSON-serializable data)
            scope: "session", "user", "project", or "global"
            tags: Optional tags for categorization
            persist: Whether to persist to disk
        """
        entry = ContextEntry(
            user_id=self.user_id,
            key=key,
            value=value,
            scope=scope,
            timestamp=datetime.now().isoformat(),
            access_count=0,
            tags=tags or []
        )
        
        cache_key = f"{scope}:{key}"
        self._cache[cache_key] = entry
        self._dirty = True
        
        if persist:
            await self._persist()
        
        return True
    
    async def retrieve(
        self, 
        key: str, 
        scope: str = "session", 
        default: Any = None,
        update_access: bool = True
    ) -> Any:
        """
        Retrieve context with fallback to broader scopes
        
        Scope hierarchy: session → user → project → global
        """
        # Try exact scope first
        cache_key = f"{scope}:{key}"
        entry = self._cache.get(cache_key)
        
        if entry is None:
            # Fallback to broader scopes
            for broader_scope in self._get_broader_scopes(scope):
                cache_key = f"{broader_scope}:{key}"
                entry = self._cache.get(cache_key)
                if entry is not None:
                    break
        
        if entry is None:
            return default
        
        if update_access:
            entry.access_count += 1
            entry.last_accessed = datetime.now().isoformat()
            self._dirty = True
            await self._persist()
        
        return entry.value
    
    def _get_broader_scopes(self, scope: str) -> List[str]:
        """Get list of scopes to try for fallback"""
        hierarchy = ["session", "user", "project", "global"]
        try:
            idx = hierarchy.index(scope)
            return hierarchy[idx + 1:]
        except ValueError:
            return []
    
    async def suggest_relevant_context(
        self, 
        current_query: str, 
        limit: int = 5,
        recency_boost: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Proactively suggest relevant context for current query
        
        Uses keyword matching + recency + access frequency
        """
        keywords = current_query.lower().split()
        scored_entries = []
        
        for cache_key, entry in self._cache.items():
            score = 0.0
            
            # Keyword matching score
            key_lower = entry.key.lower()
            value_str = str(entry.value).lower()
            
            for kw in keywords:
                if kw in key_lower:
                    score += 0.3
                if kw in value_str:
                    score += 0.2
                # Tag matching
                for tag in entry.tags:
                    if kw in tag.lower():
                        score += 0.25
            
            # Recency boost (newer = more relevant)
            if recency_boost:
                try:
                    entry_time = datetime.fromisoformat(entry.timestamp)
                    hours_ago = (datetime.now() - entry_time).total_seconds() / 3600
                    if hours_ago < 24:
                        score += 0.3  # Recent
                    elif hours_ago < 168:  # 1 week
                        score += 0.15
                except:
                    pass
            
            # Frequency boost (frequently accessed = important)
            if entry.access_count > 5:
                score += 0.2
            elif entry.access_count > 1:
                score += 0.1
            
            if score > 0:
                scored_entries.append({
                    "key": entry.key,
                    "value": entry.value,
                    "scope": entry.scope,
                    "score": score,
                    "timestamp": entry.timestamp,
                    "access_count": entry.access_count
                })
        
        # Sort by score descending
        scored_entries.sort(key=lambda x: x["score"], reverse=True)
        return scored_entries[:limit]
    
    async def build_user_profile(self) -> Dict[str, Any]:
        """Build user preference profile from interaction history"""
        profile = {
            "preferred_agents": {},
            "common_topics": [],
            "session_count": 0,
            "last_active": None,
            "preferences": {}
        }
        
        # Analyze agent usage
        for entry in self._cache.values():
            if entry.key == "last_agent_used":
                agent = entry.value
                profile["preferred_agents"][agent] = profile["preferred_agents"].get(agent, 0) + 1
            
            if entry.key == "session_start":
                profile["session_count"] += 1
            
            if entry.key == "preferred_language":
                profile["preferences"]["language"] = entry.value
            
            # Track last activity
            try:
                entry_time = datetime.fromisoformat(entry.timestamp)
                if profile["last_active"] is None:
                    profile["last_active"] = entry.timestamp
                else:
                    last_time = datetime.fromisoformat(profile["last_active"])
                    if entry_time > last_time:
                        profile["last_active"] = entry.timestamp
            except:
                pass
        
        # Sort agents by usage
        profile["preferred_agents"] = dict(sorted(
            profile["preferred_agents"].items(),
            key=lambda x: x[1],
            reverse=True
        ))
        
        return profile
    
    async def get_conversation_history(
        self, 
        limit: int = 10,
        include_timestamps: bool = True
    ) -> List[Dict[str, Any]]:
        """Get recent conversation history"""
        history = []
        
        # Look for conversation entries
        for entry in self._cache.values():
            if entry.key.startswith("msg_") or entry.key in ["last_query", "last_response"]:
                history.append({
                    "key": entry.key,
                    "value": entry.value,
                    "timestamp": entry.timestamp if include_timestamps else None
                })
        
        # Sort by timestamp
        history.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return history[:limit]
    
    async def store_interaction(
        self, 
        query: str, 
        response: str,
        agent: str,
        metadata: Optional[Dict] = None
    ) -> bool:
        """Store a complete interaction for future context"""
        timestamp = datetime.now().isoformat()
        msg_id = hashlib.md5(f"{self.user_id}:{timestamp}:{query[:20]}".encode()).hexdigest()[:8]
        
        # Store query and response
        await self.store(f"msg_{msg_id}_query", query, "session", tags=["interaction", "query"])
        await self.store(f"msg_{msg_id}_response", response, "session", tags=["interaction", "response"])
        await self.store(f"msg_{msg_id}_agent", agent, "session", tags=["interaction", "agent"])
        
        # Update last interaction
        await self.store("last_query", query, "user", tags=["meta"])
        await self.store("last_response", response, "user", tags=["meta"])
        await self.store("last_agent_used", agent, "user", tags=["meta", "agent_preference"])
        await self.store("last_interaction_time", timestamp, "user", tags=["meta"])
        
        if metadata:
            await self.store(f"msg_{msg_id}_meta", metadata, "session", tags=["interaction", "meta"])
        
        return True
    
    async def clear_scope(self, scope: str) -> int:
        """Clear all entries of a specific scope"""
        keys_to_remove = [
            k for k in self._cache.keys() 
            if k.startswith(f"{scope}:")
        ]
        
        for key in keys_to_remove:
            del self._cache[key]
        
        self._dirty = True
        await self._persist()
        
        return len(keys_to_remove)
    
    async def _persist(self):
        """Persist context to disk"""
        if not self._dirty:
            return
        
        try:
            # Load existing data
            all_entries = []
            if self.storage_path.exists():
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                    # Keep entries from other users
                    all_entries = [
                        e for e in data.get("entries", [])
                        if e["user_id"] != self.user_id
                    ]
            
            # Add current user's entries
            for entry in self._cache.values():
                all_entries.append(asdict(entry))
            
            # Save
            self.storage_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.storage_path, 'w') as f:
                json.dump({"entries": all_entries}, f, indent=2, default=str)
            
            self._dirty = False
            
        except Exception as e:
            print(f"⚠️ Failed to persist context: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get memory statistics"""
        scopes = {}
        for entry in self._cache.values():
            scopes[entry.scope] = scopes.get(entry.scope, 0) + 1
        
        return {
            "total_entries": len(self._cache),
            "by_scope": scopes,
            "user_id": self.user_id,
            "storage_path": str(self.storage_path)
        }


# Convenience function for quick context retrieval
async def get_context_for_prompt(
    user_id: str, 
    query: str,
    storage_path: Optional[Path] = None
) -> str:
    """
    Quick helper to get formatted context string for LLM prompts
    
    Returns: Formatted context string ready to inject into prompt
    """
    memory = ContextMemory(user_id, storage_path)
    
    # Get relevant context
    relevant = await memory.suggest_relevant_context(query, limit=5)
    
    if not relevant:
        return ""
    
    # Format for prompt injection
    context_parts = ["Relevant context from past interactions:"]
    for ctx in relevant:
        value_str = str(ctx["value"])
        if len(value_str) > 200:
            value_str = value_str[:200] + "..."
        context_parts.append(f"- {ctx['key']}: {value_str}")
    
    return "\n".join(context_parts)


# Demo
async def demo_context_memory():
    """Demo the context memory functionality"""
    print("🧠 Context Memory Demo")
    print("=" * 50)
    
    # Create memory for test user
    memory = ContextMemory("user_123", Path(".knowledge/demo_context.json"))
    
    # Store some context
    print("\n1️⃣ Storing context...")
    await memory.store("last_project", "AI Banking Dashboard", "user", tags=["project"])
    await memory.store("preferred_agent", "Sommelier", "user", tags=["preference"])
    await memory.store("tech_stack", ["Python", "FastAPI", "Streamlit"], "project", tags=["tech"])
    
    # Simulate a query
    query = "Help me optimize my banking dashboard"
    
    print(f"\n2️⃣ Query: '{query}'")
    print("\n3️⃣ Suggesting relevant context...")
    
    relevant = await memory.suggest_relevant_context(query)
    for ctx in relevant:
        print(f"   • {ctx['key']} (score: {ctx['score']:.2f}): {ctx['value']}")
    
    # Build user profile
    print("\n4️⃣ User Profile:")
    profile = await memory.build_user_profile()
    print(f"   Preferred agents: {profile['preferred_agents']}")
    print(f"   Preferences: {profile['preferences']}")
    
    # Store interaction
    await memory.store_interaction(
        query=query,
        response="I'll help optimize your banking dashboard using the existing tech stack.",
        agent="Sommelier"
    )
    
    # Get formatted context string
    print("\n5️⃣ Formatted context for LLM prompt:")
    context_str = await get_context_for_prompt("user_123", query, Path(".knowledge/demo_context.json"))
    print(context_str)
    
    # Stats
    print("\n6️⃣ Memory Stats:")
    print(memory.get_stats())
    
    # Cleanup
    import os
    if os.path.exists(".knowledge/demo_context.json"):
        os.remove(".knowledge/demo_context.json")
    
    print("\n✅ Demo complete!")


if __name__ == "__main__":
    asyncio.run(demo_context_memory())
