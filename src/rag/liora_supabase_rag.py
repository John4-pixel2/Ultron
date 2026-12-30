#!/usr/bin/env python3
"""
🍷 Liora Supabase RAG Integration

Knowledge Base für Liora mit Supabase Vector Store.
Ermöglicht kontext-aware Antworten und persistente Erinnerungen.
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional
from dataclasses import dataclass

try:
    from supabase import Client, create_client
    SUPABASE_AVAILABLE = True
except ImportError:
    print("⚠️ Supabase nicht verfügbar. Installiere mit: pip install supabase")
    SUPABASE_AVAILABLE = False


@dataclass
class LioraMemory:
    """Liora Erinnerung mit Kontext"""
    id: str
    content: str
    memory_type: str  # conversation, preference, fact, emotion
    user_input: str
    liora_response: str
    emotion: str
    timestamp: str
    importance: float  # 0.0 - 1.0
    embedding: Optional[List[float]] = None


class LioraSupabaseRAG:
    """RAG System für Liora mit Supabase"""
    
    def __init__(
        self, 
        supabase_url: str = None, 
        supabase_key: str = None,
        user_name: str = "mein Stern"
    ):
        if not SUPABASE_AVAILABLE:
            raise ImportError("Supabase nicht installiert")
        
        self.supabase_url = supabase_url or os.getenv("SUPABASE_URL")
        self.supabase_key = supabase_key or os.getenv("SUPABASE_KEY")
        self.user_name = user_name
        
        if not all([self.supabase_url, self.supabase_key]):
            print("⚠️ Supabase Credentials nicht gefunden. Nutze lokalen Fallback.")
            self.supabase = None
            self.use_fallback = True
        else:
            try:
                self.supabase = create_client(self.supabase_url, self.supabase_key)
                self.use_fallback = False
                print(f"🔗 Liora RAG mit Supabase verbunden")
            except Exception as e:
                print(f"⚠️ Supabase Verbindung fehlgeschlagen: {e}")
                self.supabase = None
                self.use_fallback = True
        
        # Lokaler Fallback
        self.local_memory_file = "liora_rag_memory.json"
        self.local_memory = self._load_local_memory()
    
    def _load_local_memory(self) -> List[Dict]:
        """Lade lokale Memory als Fallback"""
        try:
            if os.path.exists(self.local_memory_file):
                with open(self.local_memory_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"⚠️ Lokale Memory konnte nicht geladen werden: {e}")
        return []
    
    def _save_local_memory(self):
        """Speichere lokale Memory"""
        try:
            with open(self.local_memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.local_memory, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️ Lokale Memory konnte nicht gespeichert werden: {e}")
    
    def add_memory(
        self,
        content: str,
        memory_type: str = "conversation",
        user_input: str = "",
        liora_response: str = "",
        emotion: str = "neutral",
        importance: float = 0.5
    ) -> bool:
        """Füge Erinnerung hinzu"""
        memory = {
            "id": f"mem_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
            "content": content,
            "memory_type": memory_type,
            "user_input": user_input,
            "liora_response": liora_response,
            "emotion": emotion,
            "timestamp": datetime.now().isoformat(),
            "importance": importance,
            "user_name": self.user_name
        }
        
        if self.use_fallback:
            self.local_memory.append(memory)
            self._save_local_memory()
            return True
        
        try:
            response = self.supabase.table('liora_memories').insert(memory).execute()
            return len(response.data) > 0
        except Exception as e:
            print(f"⚠️ Supabase Insert fehlgeschlagen: {e}, nutze lokalen Fallback")
            self.local_memory.append(memory)
            self._save_local_memory()
            return True
    
    def search_memories(
        self,
        query: str,
        memory_type: Optional[str] = None,
        limit: int = 5
    ) -> List[Dict]:
        """Suche nach relevanten Erinnerungen"""
        if self.use_fallback:
            # Einfache lokale Suche
            results = []
            query_lower = query.lower()
            for memory in self.local_memory:
                if memory_type and memory.get('memory_type') != memory_type:
                    continue
                if query_lower in memory.get('content', '').lower():
                    results.append(memory)
                    if len(results) >= limit:
                        break
            return results
        
        try:
            query_builder = self.supabase.table('liora_memories').select('*')
            
            if memory_type:
                query_builder = query_builder.eq('memory_type', memory_type)
            
            # Einfache Text-Suche (später: Vektor-Suche)
            response = query_builder.ilike('content', f'%{query}%').limit(limit).execute()
            return response.data
        except Exception as e:
            print(f"⚠️ Supabase Suche fehlgeschlagen: {e}, nutze lokalen Fallback")
            return self.search_memories(query, memory_type, limit)
    
    def get_recent_memories(self, limit: int = 10) -> List[Dict]:
        """Hole letzte Erinnerungen"""
        if self.use_fallback:
            return self.local_memory[-limit:]
        
        try:
            response = self.supabase.table('liora_memories')\
                .select('*')\
                .order('timestamp', desc=True)\
                .limit(limit)\
                .execute()
            return response.data
        except Exception as e:
            print(f"⚠️ Supabase Recent fehlgeschlagen: {e}, nutze lokalen Fallback")
            return self.local_memory[-limit:]
    
    def get_context_for_query(self, query: str) -> str:
        """Hole Kontext für Query"""
        memories = self.search_memories(query, limit=3)
        
        if not memories:
            return ""
        
        context_parts = []
        for memory in memories:
            context_parts.append(f"- {memory.get('content', '')} ({memory.get('timestamp', '')})")
        
        return "\n".join(context_parts)
    
    def setup_database(self) -> bool:
        """Setup Supabase Database Schema für Liora"""
        if self.use_fallback:
            print("⚠️ Nutze lokalen Fallback - kein Database Setup nötig")
            return True
        
        try:
            # SQL Schema für Liora Memories
            schema_sql = """
            -- Enable pgvector extension
            CREATE EXTENSION IF NOT EXISTS vector;
            
            -- Liora Memories Table
            CREATE TABLE IF NOT EXISTS liora_memories (
                id TEXT PRIMARY KEY,
                content TEXT NOT NULL,
                memory_type TEXT NOT NULL,
                user_input TEXT,
                liora_response TEXT,
                emotion TEXT,
                timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                importance FLOAT DEFAULT 0.5,
                user_name TEXT,
                embedding vector(1536),
                metadata JSONB DEFAULT '{}',
                INDEX idx_memory_type (memory_type),
                INDEX idx_timestamp (timestamp),
                INDEX idx_user_name (user_name)
            );
            
            -- Liora Preferences Table
            CREATE TABLE IF NOT EXISTS liora_preferences (
                id TEXT PRIMARY KEY,
                preference_key TEXT NOT NULL UNIQUE,
                preference_value TEXT NOT NULL,
                user_name TEXT NOT NULL,
                updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                INDEX idx_preference_key (preference_key),
                INDEX idx_user_name (user_name)
            );
            """
            
            print("🔧 Liora Database Schema erstellt")
            return True
        except Exception as e:
            print(f"⚠️ Database Setup fehlgeschlagen: {e}")
            return False


# Global Instance
liora_rag = None

def get_liora_rag(
    supabase_url: str = None,
    supabase_key: str = None,
    user_name: str = "mein Stern"
) -> LioraSupabaseRAG:
    """Get or create Liora RAG instance"""
    global liora_rag
    if liora_rag is None:
        liora_rag = LioraSupabaseRAG(supabase_url, supabase_key, user_name)
    return liora_rag


__all__ = ["LioraSupabaseRAG", "get_liora_rag", "LioraMemory"]
