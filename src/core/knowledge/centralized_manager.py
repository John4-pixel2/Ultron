#!/usr/bin/env python3
"""
🧠 Centralized Knowledge Manager
Unified knowledge base system replacing scattered JSON files
"""

import json
import logging
import re
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, asdict
import threading

logger = logging.getLogger(__name__)

@dataclass
class KnowledgeEntry:
    """Unified knowledge entry structure"""
    id: str
    category: str  # sommelier, security, ui, code, etc.
    source: str  # file, agent, user, system
    content: Dict[str, Any]
    confidence: float
    created_at: str
    updated_at: str
    tags: List[str]
    metadata: Dict[str, Any]
    
class CentralizedKnowledgeManager:
    """Centralized knowledge management system"""
    
    def __init__(self, db_path: str = "data/knowledge_base.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_database()
        self._migrate_existing_data()
    
    def _init_database(self):
        """Initialize SQLite database with proper schema"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS knowledge (
                    id TEXT PRIMARY KEY,
                    category TEXT NOT NULL,
                    source TEXT NOT NULL,
                    content TEXT NOT NULL,
                    confidence REAL DEFAULT 0.0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    tags TEXT DEFAULT '[]',
                    metadata TEXT DEFAULT '{}'
                )
            """)
            
            # Indexes for performance
            conn.execute("CREATE INDEX IF NOT EXISTS idx_category ON knowledge(category)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_source ON knowledge(source)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_confidence ON knowledge(confidence)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_created_at ON knowledge(created_at)")
            
            conn.commit()
    
    def _migrate_existing_data(self):
        """Migrate data from scattered JSON files"""
        json_files = [
            "memory/sommelier_edge_harvest.json",
            "memory/sommelier_harvest.json",
            "data/knowledge_base.json",
            "knowledge_base/knowledge_base.json"
        ]
        
        migrated_count = 0
        for file_path in json_files:
            if Path(file_path).exists():
                try:
                    with open(file_path, 'r') as f:
                        data = json.load(f)
                    
                    if isinstance(data, list):
                        for item in data:
                            self._migrate_json_entry(item, file_path)
                            migrated_count += 1
                    elif isinstance(data, dict):
                        if 'security_skills' in data:
                            for skill in data['security_skills']:
                                self._migrate_security_skill(skill, file_path)
                                migrated_count += 1
                        else:
                            self._migrate_json_entry(data, file_path)
                            migrated_count += 1
                    
                    logger.info(f"Migrated {migrated_count} entries from {file_path}")
                    
                except Exception as e:
                    logger.error(f"Failed to migrate {file_path}: {e}")
        
        if migrated_count > 0:
            logger.info(f"✅ Successfully migrated {migrated_count} knowledge entries")
    
    def _migrate_json_entry(self, entry: Dict[str, Any], source_file: str):
        """Migrate individual JSON entry to unified format"""
        try:
            # Extract common fields
            entry_id = entry.get('id') or f"{source_file}_{hash(str(entry))}"
            category = self._infer_category(entry, source_file)
            confidence = entry.get('confidence', 0.0)
            
            # Create unified entry
            knowledge_entry = KnowledgeEntry(
                id=entry_id,
                category=category,
                source=source_file,
                content=entry,
                confidence=confidence,
                created_at=entry.get('created_at', datetime.now().isoformat()),
                updated_at=entry.get('updated_at', datetime.now().isoformat()),
                tags=entry.get('tags', []),
                metadata={
                    'migrated_from': source_file,
                    'migration_date': datetime.now().isoformat(),
                    'original_structure': True
                }
            )
            
            self.add_entry(knowledge_entry)
            
        except Exception as e:
            logger.error(f"Failed to migrate entry: {e}")
    
    def _migrate_security_skill(self, skill: Dict[str, Any], source_file: str):
        """Migrate security skill entry"""
        try:
            entry_id = f"security_skill_{skill.get('skill_name', hash(str(skill)))}"
            
            knowledge_entry = KnowledgeEntry(
                id=entry_id,
                category="security",
                source=source_file,
                content=skill,
                confidence=0.8,  # Security skills have high confidence
                created_at=datetime.now().isoformat(),
                updated_at=datetime.now().isoformat(),
                tags=skill.get('applicable_agents', []),
                metadata={
                    'skill_name': skill.get('skill_name'),
                    'severity': skill.get('severity'),
                    'migrated_from': source_file
                }
            )
            
            self.add_entry(knowledge_entry)
            
        except Exception as e:
            logger.error(f"Failed to migrate security skill: {e}")
    
    def _infer_category(self, entry: Dict[str, Any], source_file: str):
        """Infer category from entry content and source"""
        if 'sommelier' in source_file.lower():
            return 'sommelier'
        elif 'security' in source_file.lower():
            return 'security'
        elif 'ui' in str(entry).lower() or 'design' in str(entry).lower():
            return 'ui'
        elif 'code' in str(entry).lower() or 'function' in str(entry).lower():
            return 'code'
        elif 'framework' in str(entry).lower():
            return 'framework'
        else:
            return 'general'
    
    def add_entry(self, entry: KnowledgeEntry) -> bool:
        """Add new knowledge entry"""
        try:
            with self._lock:
                with sqlite3.connect(self.db_path) as conn:
                    conn.execute("""
                        INSERT OR REPLACE INTO knowledge 
                        (id, category, source, content, confidence, created_at, updated_at, tags, metadata)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        entry.id,
                        entry.category,
                        entry.source,
                        json.dumps(entry.content),
                        entry.confidence,
                        entry.created_at,
                        entry.updated_at,
                        json.dumps(entry.tags),
                        json.dumps(entry.metadata)
                    ))
                    conn.commit()
            return True
        except Exception as e:
            logger.error(f"Failed to add entry {entry.id}: {e}")
            return False
    
    def get_entry(self, entry_id: str) -> Optional[KnowledgeEntry]:
        """Get specific knowledge entry"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("""
                    SELECT id, category, source, content, confidence, created_at, updated_at, tags, metadata
                    FROM knowledge WHERE id = ?
                """, (entry_id,))
                
                row = cursor.fetchone()
                if row:
                    return KnowledgeEntry(
                        id=row[0],
                        category=row[1],
                        source=row[2],
                        content=json.loads(row[3]),
                        confidence=row[4],
                        created_at=row[5],
                        updated_at=row[6],
                        tags=json.loads(row[7]),
                        metadata=json.loads(row[8])
                    )
        except Exception as e:
            logger.error(f"Failed to get entry {entry_id}: {e}")
        
        return None
    
    def search(self, query: str, category: str = None, limit: int = 10) -> List[KnowledgeEntry]:
        """Search knowledge base"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                
                # Split query into significant terms — OR-match any of them
                # (full-query LIKE almost never matches natural questions)
                stopwords = {
                    'wie', 'zum', 'zur', 'und', 'der', 'die', 'das', 'den', 'dem',
                    'ein', 'eine', 'einen', 'ich', 'ist', 'sind', 'mit', 'für',
                    'von', 'im', 'in', 'am', 'um', 'an', 'auf', 'aus', 'bei',
                    'nach', 'vor', 'über', 'unter', 'durch', 'gegen', 'ohne',
                    'zu', 'the', 'and', 'for', 'with', 'how', 'what', 'can',
                    'you', 'your', 'this', 'that', 'from', 'are', 'was', 'were',
                    'bring', 'bringe', 'bringen', 'laufen', 'lauf'
                }
                terms = [t for t in re.split(r"\W+", query.lower()) if len(t) > 2 and t not in stopwords]
                if terms:
                    sql = """
                        SELECT id, category, source, content, confidence, created_at, updated_at, tags, metadata
                        FROM knowledge WHERE (
                    """
                    sql += " OR ".join(["LOWER(content) LIKE ?"] * len(terms))
                    sql += ")"
                    params = [f"%{t}%" for t in terms]
                else:
                    sql = """
                        SELECT id, category, source, content, confidence, created_at, updated_at, tags, metadata
                        FROM knowledge WHERE content LIKE ?
                    """
                    params = [f"%{query}%"]
                
                if category:
                    sql += " AND category = ?"
                    params.append(category)
                
                sql += " ORDER BY confidence DESC, created_at DESC LIMIT ?"
                # Fetch extra candidates when term-scoring will re-rank
                params.append(limit * 5 if terms else limit)
                
                cursor = conn.execute(sql, params)
                rows = cursor.fetchall()

                # Re-rank: score by how many query terms match the content
                if terms:
                    scored = []
                    for row in rows:
                        content_lower = row['content'].lower()
                        score = sum(1 for t in terms if t in content_lower)
                        scored.append((score, row))
                    scored.sort(key=lambda x: (x[0], x[1]['confidence']), reverse=True)
                    rows = [r for _, r in scored[:limit]]
                else:
                    rows = rows[:limit]

                results = []
                for row in rows:
                    results.append(KnowledgeEntry(
                        id=row['id'],
                        category=row['category'],
                        source=row['source'],
                        content=json.loads(row['content']),
                        confidence=row['confidence'],
                        created_at=row['created_at'],
                        updated_at=row['updated_at'],
                        tags=json.loads(row['tags']),
                        metadata=json.loads(row['metadata'])
                    ))
                
                return results
                
        except Exception as e:
            logger.error(f"Failed to search: {e}")
            return []
    
    def get_by_category(self, category: str, limit: int = 50) -> List[KnowledgeEntry]:
        """Get all entries in a category"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                
                cursor = conn.execute("""
                    SELECT id, category, source, content, confidence, created_at, updated_at, tags, metadata
                    FROM knowledge WHERE category = ?
                    ORDER BY confidence DESC, updated_at DESC
                    LIMIT ?
                """, (category, limit))
                
                results = []
                for row in cursor.fetchall():
                    results.append(KnowledgeEntry(
                        id=row['id'],
                        category=row['category'],
                        source=row['source'],
                        content=json.loads(row['content']),
                        confidence=row['confidence'],
                        created_at=row['created_at'],
                        updated_at=row['updated_at'],
                        tags=json.loads(row['tags']),
                        metadata=json.loads(row['metadata'])
                    ))
                
                return results
                
        except Exception as e:
            logger.error(f"Failed to get category {category}: {e}")
            return []
    
    def get_stats(self) -> Dict[str, Any]:
        """Get knowledge base statistics"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                # Total entries
                total = conn.execute("SELECT COUNT(*) FROM knowledge").fetchone()[0]
                
                # By category
                categories = conn.execute("""
                    SELECT category, COUNT(*) as count 
                    FROM knowledge 
                    GROUP BY category
                """).fetchall()
                
                # Average confidence
                avg_confidence = conn.execute("SELECT AVG(confidence) FROM knowledge").fetchone()[0]
                
                # Recent entries (last 7 days)
                recent = conn.execute("""
                    SELECT COUNT(*) FROM knowledge 
                    WHERE created_at >= datetime('now', '-7 days')
                """).fetchone()[0]
                
                return {
                    'total_entries': total,
                    'by_category': dict(categories),
                    'average_confidence': round(avg_confidence or 0, 3),
                    'recent_entries': recent,
                    'last_updated': datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
            return {}
    
    def update_confidence(self, entry_id: str, new_confidence: float) -> bool:
        """Update confidence score for an entry"""
        try:
            with self._lock:
                with sqlite3.connect(self.db_path) as conn:
                    conn.execute("""
                        UPDATE knowledge 
                        SET confidence = ?, updated_at = ?
                        WHERE id = ?
                    """, (new_confidence, datetime.now().isoformat(), entry_id))
                    conn.commit()
            return True
        except Exception as e:
            logger.error(f"Failed to update confidence for {entry_id}: {e}")
            return False
    
    def export_category(self, category: str, output_path: str):
        """Export entire category to JSON file"""
        try:
            entries = self.get_by_category(category, limit=1000)
            export_data = [asdict(entry) for entry in entries]
            
            with open(output_path, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            logger.info(f"Exported {len(entries)} entries from {category} to {output_path}")
            
        except Exception as e:
            logger.error(f"Failed to export {category}: {e}")

# Global instance for easy access
knowledge_manager = CentralizedKnowledgeManager()
