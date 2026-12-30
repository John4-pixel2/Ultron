#!/usr/bin/env python3
"""
🧠 Master Sommelier - Weaviate Knowledge Base Initialisierung
Erstellt die persistente Knowledge Base für QnA Validation
"""

import weaviate
import json
from datetime import datetime

def initialize_knowledge_base():
    """Initialisiert die Master Sommelier Knowledge Base in Weaviate"""
    
    print("=" * 70)
    print("🧠 MASTER SOMMELIER - Knowledge Base Initialisierung")
    print("=" * 70)
    
    client = weaviate.Client("http://localhost:8080")
    
    # Prüfe Verbindung
    if not client.is_ready():
        print("❌ Weaviate ist nicht bereit!")
        return False
    
    print("✅ Weaviate verbunden")
    
    # 1. Schema/Collection erstellen (falls nicht existiert)
    collection_name = "MasterSommelierKnowledge"
    
    try:
        # Prüfe ob Collection existiert
        schema = client.schema.get()
        existing_classes = [c['class'] for c in schema.get('classes', [])]
        
        if collection_name in existing_classes:
            print(f"ℹ️  Collection '{collection_name}' existiert bereits")
        else:
            print(f"🆕 Erstelle Collection '{collection_name}'...")
            
            class_schema = {
                "class": collection_name,
                "description": "Master Sommelier Knowledge Base for QnA Validation",
                "vectorizer": "text2vec-contextionary",
                "moduleConfig": {
                    "text2vec-contextionary": {
                        "vectorizeClassName": True
                    }
                },
                "properties": [
                    {
                        "name": "content",
                        "dataType": ["text"],
                        "description": "Knowledge content text",
                        "moduleConfig": {
                            "text2vec-contextionary": {
                                "skip": False,
                                "vectorizePropertyName": False
                            }
                        }
                    },
                    {
                        "name": "category",
                        "dataType": ["text"],
                        "description": "Knowledge category (wine, certification, region, etc.)"
                    },
                    {
                        "name": "source",
                        "dataType": ["text"],
                        "description": "Source of the knowledge"
                    },
                    {
                        "name": "confidence",
                        "dataType": ["number"],
                        "description": "Confidence score (0-1)"
                    },
                    {
                        "name": "metadata",
                        "dataType": ["text"],
                        "description": "Additional metadata as JSON string"
                    },
                    {
                        "name": "timestamp",
                        "dataType": ["date"],
                        "description": "ISO timestamp of creation (Weaviate date format for better querying)"
                    }
                ]
            }
            
            client.schema.create_class(class_schema)
            print(f"✅ Collection '{collection_name}' erstellt")
    
    except Exception as e:
        print(f"❌ Fehler beim Erstellen der Collection: {e}")
        return False
    
    # 2. Initiale Knowledge Documents einfügen
    print("\n📚 Füge initiale Knowledge Documents ein...")
    
    knowledge_documents = [
        {
            "content": "The Master Sommelier Diploma is the highest level of certification in the wine industry, awarded by the Court of Master Sommeliers. It requires passing four rigorous levels: Introductory, Certified, Advanced, and Master.",
            "category": "certification",
            "source": "Court of Master Sommeliers",
            "confidence": 0.98,
            "metadata": json.dumps({"levels": 4, "difficulty": "extreme"}),
            "timestamp": datetime.now().isoformat()
        },
        {
            "content": "Wine tasting involves three main steps: visual examination (color, clarity, viscosity), olfactory evaluation (nose, bouquet), and gustatory assessment (palate, finish). Professional sommeliers use a systematic approach.",
            "source": "Wine Tasting Fundamentals",
            "category": "tasting",
            "confidence": 0.95,
            "metadata": json.dumps({"steps": ["visual", "olfactory", "gustatory"]}),
            "timestamp": datetime.now().isoformat()
        },
        {
            "content": "Bordeaux is the largest wine region in France, known for its red blends primarily using Cabernet Sauvignon, Merlot, and Cabernet Franc. The region is divided by the Gironde estuary into Left Bank (Cabernet-dominant) and Right Bank (Merlot-dominant).",
            "source": "Bordeaux Wine Guide",
            "category": "region",
            "confidence": 0.96,
            "metadata": json.dumps({"country": "France", "primary_grapes": ["Cabernet Sauvignon", "Merlot", "Cabernet Franc"]}),
            "timestamp": datetime.now().isoformat()
        },
        {
            "content": "Chardonnay is a green-skinned grape variety used to make white wine. It originated in the Burgundy region of France but is now grown worldwide. Styles range from crisp, mineral-driven (Chablis) to rich, buttery (oaked California).",
            "source": "Grape Varieties Encyclopedia",
            "category": "grape",
            "confidence": 0.94,
            "metadata": json.dumps({"origin": "Burgundy, France", "color": "white", "styles": ["crisp", "buttery"]}),
            "timestamp": datetime.now().isoformat()
        },
        {
            "content": "The Court of Master Sommeliers was established in 1977 in the United Kingdom. It is an independent examining body that offers four levels of certification for wine service professionals.",
            "source": "CMS History",
            "category": "certification",
            "confidence": 0.97,
            "metadata": json.dumps({"founded": 1977, "origin": "United Kingdom"}),
            "timestamp": datetime.now().isoformat()
        },
        {
            "content": "Champagne is a sparkling wine that must come from the Champagne region of France. It is made using the traditional method (méthode champenoise) where secondary fermentation happens in the bottle. Primary grapes are Chardonnay, Pinot Noir, and Pinot Meunier.",
            "source": "Champagne Guide",
            "category": "region",
            "confidence": 0.98,
            "metadata": json.dumps({"method": "traditional", "bubbles": "in-bottle fermentation"}),
            "timestamp": datetime.now().isoformat()
        },
        {
            "content": "Tannins in wine are polyphenols that create a drying, astringent sensation in the mouth. They come from grape skins, seeds, stems, and oak barrels. Red wines have more tannins than white wines due to skin contact during fermentation.",
            "source": "Wine Chemistry",
            "category": "tasting",
            "confidence": 0.93,
            "metadata": json.dumps({"source": ["skins", "seeds", "stems", "oak"]}),
            "timestamp": datetime.now().isoformat()
        },
        {
            "content": "The three main factors affecting wine quality are: terroir (soil, climate, topography), viticulture (grape growing practices), and vinification (winemaking techniques). Great wine requires excellence in all three.",
            "source": "Wine Quality Factors",
            "category": "general",
            "confidence": 0.91,
            "metadata": json.dumps({"factors": ["terroir", "viticulture", "vinification"]}),
            "timestamp": datetime.now().isoformat()
        }
    ]
    
    inserted_count = 0
    for doc in knowledge_documents:
        try:
            client.data_object.create(doc, collection_name)
            inserted_count += 1
            print(f"   ✅ {doc['category']}: {doc['content'][:50]}...")
        except Exception as e:
            print(f"   ❌ Fehler: {e}")
    
    print(f"\n📊 {inserted_count}/{len(knowledge_documents)} Dokumente eingefügt")
    
    # 3. Statistiken anzeigen
    print("\n📈 Knowledge Base Statistiken:")
    try:
        result = (
            client.query
            .aggregate(collection_name)
            .with_meta_count()
            .do()
        )
        count = result['data']['Aggregate'][collection_name][0]['meta']['count']
        print(f"   📚 Total Dokumente: {count}")
    except Exception as e:
        print(f"   ⚠️  Statistik-Fehler: {e}")
    
    print("\n" + "=" * 70)
    print("✅ KNOWLEDGE BASE INITIALISIERT!")
    print("=" * 70)
    print("\n🔍 Test-Queries:")
    print("   - Semantic Search: 'wine certification'")
    print("   - Semantic Search: 'tannins taste'")
    print("   - Semantic Search: 'Bordeaux region'")
    print("\n💾 Alle Daten sind PERSISTENT gespeichert!")
    print("   (Überlebt Container-Neustarts)")
    
    return True

if __name__ == "__main__":
    initialize_knowledge_base()
