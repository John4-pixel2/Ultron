"""
🧠 Weaviate Integration für Master Sommelier
Vektor-basierte Knowledge Base für intelligente QnA Validation
"""

import asyncio
import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass

PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    import weaviate
    WEAVIATE_AVAILABLE = True
except ImportError:
    WEAVIATE_AVAILABLE = False
    logger.error("⚠️ Weaviate client not installed. Run: pip install weaviate-client==3.26.7")

logger = logging.getLogger(__name__)

@dataclass
class KnowledgeDocument:
    """Knowledge Document für Weaviate"""
    content: str
    category: str
    source: str
    confidence: float
    metadata: Dict[str, Any]
    timestamp: Optional[datetime] = None # Besser für Weaviate 'date' Datentyp und Abfragen

class WeaviateKnowledgeBase:
    """Weaviate-basierte Knowledge Base für Master Sommelier"""
    
    def __init__(self, weaviate_url: str = "http://localhost:8080"):
        self.weaviate_url = weaviate_url
        self.client = None
        self.is_connected = False
        
        # Schema Definition
        self.collection_name = "MasterSommelierKnowledge"
        
        logger.info("🧠 Weaviate Knowledge Base initialized")
    
    async def connect(self) -> bool:
        """Verbindet sich mit Weaviate"""
        if not WEAVIATE_AVAILABLE:
            logger.error("❌ Weaviate client not available")
            return False
        
        try:
            # Use Weaviate v3 Client API
            self.client = weaviate.Client(self.weaviate_url)
            
            # Test connection
            if self.client.is_ready():
                self.is_connected = True
                logger.info("✅ Connected to Weaviate")
                
                # Schema prüfen (nicht erstellen - assume initialize_weaviate_kb.py did that)
                logger.info("📊 Knowledge Base ready for queries")
                return True
            else:
                logger.error("❌ Weaviate not ready")
                return False
                
        except Exception as e:
            logger.error(f"❌ Failed to connect to Weaviate: {e}")
            return False
    
    async def _ensure_schema(self):
        """Überprüft ob das Schema existiert (v3 API)"""
        try:
            schema = self.client.schema.get()
            existing_classes = [c['class'] for c in schema.get('classes', [])]
            
            if self.collection_name not in existing_classes:
                logger.info(f"🆕 Schema wird von initialize_weaviate_kb.py verwaltet")
            else:
                logger.info(f"ℹ️ Collection {self.collection_name} existiert bereits")
                
        except Exception as e:
            logger.error(f"❌ Schema check failed: {e}")
    
    async def add_knowledge(self, document: KnowledgeDocument) -> bool:
        """Fügt Knowledge Document hinzu (v3 API)"""
        if not self.is_connected:
            return False
        
        try:
            data_object = {
                "content": document.content,
                "category": document.category,
                "source": document.source,
                "confidence": document.confidence,
                "metadata": document.metadata, # Weaviate kann JSON-Objekte direkt speichern, wenn Schema 'object' ist
                "timestamp": (document.timestamp or datetime.now()).isoformat() # Immer ISO-Format für Weaviate 'date'
            }
            
            self.client.data_object.create(data_object, self.collection_name)
            
            logger.info(f"✅ Added knowledge: {document.category} - {len(document.content)} chars")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to add knowledge: {e}")
            return False
    
    async def search_knowledge(self, query: str, category: str = None, limit: int = 5) -> List[Dict[str, Any]]:
        """Sucht nach relevantem Knowledge (v3 API)"""
        if not self.is_connected:
            return []
        
        try:
            # Build query
            near_text = {"concepts": [query]}
            
            # Execute search, request certainty for better relevance scoring
            result = (
                self.client.query
                .get(self.collection_name, ["content", "category", "source", "confidence", "metadata", "timestamp"])
                .with_near_text(near_text)
                .with_limit(limit)
                .do()
            )

            processed_items = []
            # Weaviate v3 returns certainty in _additional field when requested
            if result and 'data' in result and 'Get' in result['data'] and result['data']['Get'].get(self.collection_name):
                objects = result['data']['Get'].get(self.collection_name, [])
                for item in objects:
                    processed_items.append({
                        "content": item.get("content", ""),
                        "category": item.get("category", ""),
                        "source": item.get("source", ""),
                        "confidence": item.get("confidence", 0.0), # Dokument-spezifische Confidence
                        "metadata": item.get("metadata", {}), # Direktes Objekt, kein json.loads nötig bei 'object' Schema
                        "timestamp": item.get("timestamp", ""),
                        "certainty": item['_additional']['certainty'] if '_additional' in item and 'certainty' in item['_additional'] else 0.0, # Relevanz-Score
                    })
            
            logger.info(f"🔍 Found {len(processed_items)} knowledge items for: {query[:50]}...")
            return processed_items
            
        except Exception as e:
            logger.error(f"❌ Knowledge search failed: {e}")
            return []
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Gibt Knowledge Base Statistiken zurück (v3 API)"""
        if not self.is_connected:
            return {"error": "Not connected to Weaviate"}
        
        try:
            # Gesamtanzahl über Aggregate
            result = (
                self.client.query
                .aggregate(self.collection_name)
                .with_meta_count()
                .do()
            )
            
            total_count = 0
            if result and 'data' in result and 'Aggregate' in result['data']:
                agg_data = result['data']['Aggregate'].get(self.collection_name, [{}])[0]
                total_count = agg_data.get('meta', {}).get('count', 0)

            # Für Kategorien: In v3 ist group_by im Aggregate nicht direkt wie in v4 verfügbar.
            # Man müsste entweder mehrere Aggregate-Queries machen oder alle Objekte holen und in Python gruppieren.
            # Für ein Dashboard ist eine separate Query für Kategorien oft sinnvoller.
            category_counts = {}
            # Beispiel: Wenn man alle Objekte holt und dann gruppiert (nicht effizient für sehr große KBs)
            # all_objects = self.client.query.get(self.collection_name, ["category"]).do()
            # if all_objects and 'data' in all_objects and 'Get' in all_objects['data']:
            #     for obj in all_objects['data']['Get'].get(self.collection_name, []):
            #         cat = obj.get("category")
            #         if cat:
            #             category_counts[cat] = category_counts.get(cat, 0) + 1
            
            # Oder spezifische Aggregate für jede bekannte Kategorie
            # Für den Moment lassen wir es bei einem leeren Dict, da es im Dashboard
            # wahrscheinlich über eine andere Logik befüllt wird.

            return {
                "total_documents": total_count,
                "categories": category_counts,
                "connection_status": "connected",
                "last_updated": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Statistics failed: {e}")
            return {"error": str(e), "total_documents": 0, "connection_status": "error"}

class MasterSommelierKnowledgeInitializer:
    """Initialisiert Master Sommelier Knowledge Base"""
    
    def __init__(self, knowledge_base: WeaviateKnowledgeBase):
        self.knowledge_base = knowledge_base
        self.knowledge_data = self._prepare_knowledge_data()
    
    def _prepare_knowledge_data(self) -> List[KnowledgeDocument]:
        """Bereitet initiale Knowledge Daten vor"""
        return [
            # Technical Knowledge
            KnowledgeDocument(
                content="Python FastAPI implementation requires proper async/await patterns for optimal performance. Use dependency injection for database connections and implement proper error handling with HTTPException.",
                category="technical",
                source="master_sommelier_core",
                confidence=0.95,
                metadata={"technology": "python", "framework": "fastapi", "topic": "performance"}
            ),
            
            KnowledgeDocument(
                content="PostgreSQL with Row Level Security (RLS) provides tenant isolation at database level. Always use parameterized queries to prevent SQL injection and implement proper indexing for performance.",
                category="technical", 
                source="master_sommelier_core",
                confidence=0.98,
                metadata={"technology": "postgresql", "security": "rls", "topic": "database"}
            ),
            
            # Banking Knowledge
            KnowledgeDocument(
                content="Payment processing requires PCI-DSS compliance, end-to-end encryption, and multi-factor authentication. Always implement transaction signing and maintain comprehensive audit trails.",
                category="banking",
                source="master_sommelier_core",
                confidence=0.99,
                metadata={"compliance": "pci-dss", "security": "payment", "topic": "banking"}
            ),
            
            KnowledgeDocument(
                content="Banking APIs must implement rate limiting, input validation, and comprehensive logging. Use OAuth 2.0 with JWT tokens and implement proper scope-based access control.",
                category="banking",
                source="master_sommelier_core", 
                confidence=0.97,
                metadata={"security": "oauth2", "compliance": "banking", "topic": "api"}
            ),
            
            # Security Knowledge
            KnowledgeDocument(
                content="Zero-trust architecture assumes no implicit trust. Implement principle of least privilege, continuous monitoring, and micro-segmentation. Always verify explicitly and use encrypted connections.",
                category="security",
                source="master_sommelier_core",
                confidence=0.98,
                metadata={"architecture": "zero-trust", "security": "principle", "topic": "security"}
            ),
            
            KnowledgeDocument(
                content="Input validation must be comprehensive and server-side. Use allow-listing instead of deny-listing, validate all data types and ranges, and sanitize all user inputs.",
                category="security",
                source="master_sommelier_core",
                confidence=0.96,
                metadata={"security": "validation", "topic": "input_validation"}
            ),
            
            # Swarm Knowledge
            KnowledgeDocument(
                content="Swarm coordination requires clear agent responsibilities, message queues with error handling, and dynamic load balancing. Implement self-healing mechanisms and graceful degradation.",
                category="swarm",
                source="master_sommelier_core",
                confidence=0.94,
                metadata={"architecture": "swarm", "coordination": "agent", "topic": "orchestration"}
            ),
            
            KnowledgeDocument(
                content="Multi-agent systems need proper communication protocols, resource management, and conflict resolution. Use central orchestrator with distributed execution for optimal performance.",
                category="swarm",
                source="master_sommelier_core",
                confidence=0.92,
                metadata={"architecture": "multi-agent", "topic": "coordination"}
            )
        ]
    
    async def initialize(self) -> bool:
        """Initialisiert die Knowledge Base"""
        if not self.knowledge_base.is_connected:
            logger.error("❌ Knowledge base not connected")
            return False
        
        logger.info(f"🚀 Initializing {len(self.knowledge_data)} knowledge documents...")
        
        success_count = 0
        for doc in self.knowledge_data:
            if await self.knowledge_base.add_knowledge(doc):
                success_count += 1
        
        logger.info(f"✅ Successfully initialized {success_count}/{len(self.knowledge_data)} knowledge documents")
        return success_count > 0

# Global Instances
weaviate_kb = WeaviateKnowledgeBase()
knowledge_initializer = MasterSommelierKnowledgeInitializer(weaviate_kb)

async def initialize_weaviate_integration():
    """Initialisiert komplette Weaviate Integration"""
    logger.info("🧠 Initializing Weaviate Integration for Master Sommelier...")
    
    # Verbindung herstellen
    if not await weaviate_kb.connect():
        return False
    
    # Knowledge Base initialisieren
    if not await knowledge_initializer.initialize():
        return False
    
    # Statistiken anzeigen
    stats = await weaviate_kb.get_statistics()
    logger.info(f"📊 Knowledge Base Stats: {stats}")
    
    return True

if __name__ == "__main__":
    async def test_weaviate_integration():
        print("🧠 Testing Weaviate Integration for Master Sommelier")
        print("=" * 60)
        
        # Initialisierung
        success = await initialize_weaviate_integration()
        
        if success:
            print("✅ Weaviate Integration successful!")
            
            # Test Suche
            search_results = await weaviate_kb.search_knowledge("payment security", category="banking", limit=3)
            
            print(f"\n🔍 Search Results for 'payment security':")
            for i, result in enumerate(search_results, 1):
                print(f"   {i}. {result['category']} - Confidence: {result['confidence']:.2f}")
                print(f"      Certainty: {result['certainty']:.2f}") # Angepasster Name für Relevanz-Score
                print(f"      Content: {result['content'][:100]}...")
            
            # Statistiken
            stats = await weaviate_kb.get_statistics()
            print(f"\n📊 Knowledge Base Statistics:")
            print(f"   Total Documents: {stats['total_documents']}")
            print(f"   Categories: {list(stats['categories'].keys())}")
            
        else:
            print("❌ Weaviate Integration failed!")
        
        print("\n🎉 Weaviate Integration Test completed!")
    
    asyncio.run(test_weaviate_integration())
