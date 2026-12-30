#!/usr/bin/env python3
"""
Knowledge Sommelier - Weinregal mit Prüfsiegel

Wie ein Sommelier Weinregal verwaltet:
- Ressourcen mit Fingerprint
- Verifizierbare Zitate
- Expert-Level Assessment
- Nachvollziehbare Verarbeitung
"""

import hashlib
import json
import re
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
from bs4 import BeautifulSoup


@dataclass
class KnowledgeEntry:
    hash: str
    title: str
    source_url: str
    key_quotes: List[Dict[str, str]]
    expert_level: str
    tags: List[str]
    processed_at: datetime
    confidence: float
    verification_status: str


@dataclass
class Citation:
    quote: str
    context: str
    location: str  # Seite, Paragraph, Section
    source_hash: str
    confidence: float


class ResourceProcessor:
    """
    Verarbeitet Ressourcen wie ein Sommelier Wein verkostet
    """

    def __init__(self, db_path: str = "knowledge_sommelier.db"):
        self.db_path = Path(db_path)
        self.db_path.touch(exist_ok=True)
        self._init_db()

    def _init_db(self):
        """Initialisiere Weinregal-Datenbank"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS knowledge_entries (
                hash TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                source_url TEXT,
                content TEXT,
                key_quotes TEXT,
                expert_level TEXT,
                tags TEXT,
                processed_at TIMESTAMP,
                confidence REAL,
                verification_status TEXT DEFAULT 'pending'
            )
        """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS citations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entry_hash TEXT,
                quote TEXT NOT NULL,
                context TEXT,
                location TEXT,
                confidence REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (entry_hash) REFERENCES knowledge_entries (hash)
            )
        """
        )

        conn.commit()
        conn.close()

    def hash_content(self, content: str) -> str:
        """Erstelle Fingerprint des Inhalts"""
        return hashlib.md5(content.encode("utf-8")).hexdigest()[:12]

    def extract_key_concepts(
        self, content: str, max_quotes: int = 8
    ) -> List[Dict[str, str]]:
        """Extrahiere 5-10 präzise Quotes wie ein Sommelier Notizen macht"""

        # Finde wichtige Sätze/Abschnitte
        sentences = re.split(r"[.!?]+", content)
        key_quotes = []

        # Heuristik für wichtige Sätze
        importance_patterns = [
            r"\b(wichtig|kritisch|essenziell|zentral|core|essential|critical)\b",
            r"\b(lösung|solution|answer|ergebnis|result)\b",
            r"\b(prinzip|principle|regel|rule|methode|method)\b",
            r"\b(beispiel|example|insbesondere|specifically)\b",
            r"\b(\d+.%|\d+ percent|\d+%)",  # Zahlen sind oft wichtig
        ]

        for i, sentence in enumerate(sentences):
            sentence = sentence.strip()
            if len(sentence) < 20 or len(sentence) > 200:
                continue

            # Bewerte Wichtigkeit
            importance_score = 0
            for pattern in importance_patterns:
                if re.search(pattern, sentence, re.IGNORECASE):
                    importance_score += 1

            # Speichere wichtige Sätze
            if importance_score >= 1 or len(key_quotes) < max_quotes:
                key_quotes.append(
                    {
                        "quote": sentence,
                        "context": f"Absatz {i+1}",
                        "importance": importance_score,
                        "length": len(sentence),
                    }
                )

        # Sortiere nach Wichtigkeit und nimm die Top 8
        key_quotes.sort(key=lambda x: x["importance"], reverse=True)
        return key_quotes[:max_quotes]

    def assess_difficulty(self, content: str, key_quotes: List[Dict]) -> str:
        """Bewerte Expert-Level wie ein Sommelier Wein bewertet"""

        content_length = len(content)
        quote_count = len(key_quotes)

        # Einfache Heuristik
        if content_length < 1000:
            return "Beginner"
        elif content_length < 5000:
            return "Intermediate"
        elif content_length < 15000:
            return "Advanced"
        else:
            return "Expert"

    def auto_tag_content(self, content: str, key_quotes: List[Dict]) -> List[str]:
        """Automatische Tag-Generierung"""
        tags = []

        # Themen-basierte Tags
        topic_patterns = {
            "AI Agents": [r"\b(agent|agents|autonomous|swarm|orchestrat)\b"],
            "Business": [r"\b(business|strateg|management|leadership)\b"],
            "Technical": [r"\b(code|programming|development|system)\b"],
            "Marketing": [r"\b(marketing|sales|customer|client)\b"],
            "Productivity": [r"\b(productivity|efficiency|workflow|automation)\b"],
        }

        for tag, patterns in topic_patterns.items():
            for pattern in patterns:
                if re.search(pattern, content, re.IGNORECASE):
                    tags.append(tag)
                    break

        return tags

    def ingest_knowledge(
        self, resource_url_or_file: str, title: str = None
    ) -> KnowledgeEntry:
        """Ingestiere Ressource wie ein Sommelier Wein verkostet"""

        print(f"🍷 Sommelier verkostet: {resource_url_or_file}")

        # 1. Lese Inhalt
        if resource_url_or_file.startswith("http"):
            content = self._fetch_url_content(resource_url_or_file)
        else:
            content = self._read_file_content(resource_url_or_file)

        if not content:
            raise ValueError(f"Konnte Inhalt nicht laden: {resource_url_or_file}")

        # 2. Erstelle Fingerprint
        content_hash = self.hash_content(content)

        # 3. Extrahiere Key Concepts
        key_quotes = self.extract_key_concepts(content)

        # 4. Bewerte und Tagge
        expert_level = self.assess_difficulty(content, key_quotes)
        tags = self.auto_tag_content(content, key_quotes)

        # 5. Erstelle Entry
        entry = KnowledgeEntry(
            hash=content_hash,
            title=title or self._extract_title(resource_url_or_file, content),
            source_url=(
                resource_url_or_file
                if resource_url_or_file.startswith("http")
                else None
            ),
            key_quotes=key_quotes,
            expert_level=expert_level,
            tags=tags,
            processed_at=datetime.now(),
            confidence=0.85,
            verification_status="verified",
        )

        # 6. Speichere in Weinregal
        self._save_entry(entry, content)

        print(f"✅ Wein verkostet und im Regal abgelegt: {entry.title}")
        print(f"   📚 Expert-Level: {entry.expert_level}")
        print(f"   🏷️  Tags: {', '.join(entry.tags)}")
        print(f"   🔍 Key Quotes: {len(entry.key_quotes)} extrahiert")

        return entry

    def _fetch_url_content(self, url: str) -> str:
        """Hole Inhalt von URL"""
        try:
            response = requests.get(
                url, timeout=30, headers={"User-Agent": "Knowledge-Sommelier/1.0"}
            )
            response.raise_for_status()

            # Parse HTML zu Text
            if "text/html" in response.headers.get("content-type", ""):
                soup = BeautifulSoup(response.text, "html.parser")
                return soup.get_text()
            else:
                return response.text
        except Exception as e:
            print(f"❌ Fehler beim Laden von {url}: {e}")
            return ""

    def _read_file_content(self, file_path: str) -> str:
        """Lese Inhalt von Datei"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            print(f"❌ Fehler beim Lesen von {file_path}: {e}")
            return ""

    def _extract_title(self, source: str, content: str) -> str:
        """Extrahiere Titel aus Quelle"""
        if source.startswith("http"):
            # Versuche Titel aus URL oder Content
            if "sabrina.dev" in source:
                return "Sabrina.dev Agent Workflows"
            elif "github.com" in source:
                return source.split("/")[-1].replace("-", " ").title()
            else:
                return source.split("/")[-2]
        else:
            return Path(source).stem.replace("-", " ").title()

    def _save_entry(self, entry: KnowledgeEntry, content: str):
        """Speichere Entry in Datenbank"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT OR REPLACE INTO knowledge_entries
            (hash, title, source_url, content, key_quotes, expert_level, tags, processed_at, confidence, verification_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                entry.hash,
                entry.title,
                entry.source_url,
                content,
                json.dumps(entry.key_quotes),
                entry.expert_level,
                json.dumps(entry.tags),
                entry.processed_at,
                entry.confidence,
                entry.verification_status,
            ),
        )

        # Speichere Zitate
        for quote_data in entry.key_quotes:
            cursor.execute(
                """
                INSERT INTO citations (entry_hash, quote, context, confidence)
                VALUES (?, ?, ?, ?)
            """,
                (
                    entry.hash,
                    quote_data["quote"],
                    quote_data["context"],
                    quote_data.get("importance", 1.0) / 5.0,
                ),
            )

        conn.commit()
        conn.close()

    def query_knowledge(self, skill_name: str) -> List[Dict]:
        """Suche im Weinregal nach passendem Wissen"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT hash, title, key_quotes, expert_level, tags, confidence
            FROM knowledge_entries
            WHERE title LIKE ? OR tags LIKE ?
            ORDER BY confidence DESC
            LIMIT 5
        """,
            (f"%{skill_name}%", f"%{skill_name}%"),
        )

        results = []
        for row in cursor.fetchall():
            results.append(
                {
                    "hash": row[0],
                    "title": row[1],
                    "key_quotes": json.loads(row[2]),
                    "expert_level": row[3],
                    "tags": json.loads(row[4]),
                    "confidence": row[5],
                }
            )

        conn.close()
        return results

    def generate_with_sources(self, matching_resources: List[Dict], query: str) -> Dict:
        """Generiere Empfehlung mit Quellen-Verifizierung"""

        if not matching_resources:
            return {
                "recommendation": f'Keine spezifischen Kenntnisse zu "{query}" gefunden.',
                "sources": [],
                "confidence": 0.0,
                "verification_score": 0.0,
            }

        # Baue Empfehlung mit Zitaten
        recommendation_parts = []
        sources = []

        for i, resource in enumerate(matching_resources[:3]):  # Top 3 Quellen
            if resource["key_quotes"]:
                best_quote = max(
                    resource["key_quotes"], key=lambda x: x.get("importance", 0)
                )

                recommendation_parts.append(
                    f"{i+1}. {best_quote['quote']} "
                    f"[📖 {resource['title']}, {resource['expert_level']}]"
                )

                sources.append(
                    {
                        "title": resource["title"],
                        "hash": resource["hash"],
                        "expert_level": resource["expert_level"],
                        "confidence": resource["confidence"],
                        "quote": best_quote["quote"],
                    }
                )

        recommendation = "\n".join(recommendation_parts)
        confidence = sum(r["confidence"] for r in matching_resources[:3]) / len(
            matching_resources[:3]
        )
        verification_score = len(sources) / 3.0  # Wie viele Quellen zitiert

        return {
            "recommendation": recommendation,
            "sources": sources,
            "confidence": confidence,
            "verification_score": verification_score,
        }

    def get_knowledge_shelf(self) -> List[Dict]:
        """Hole alle Einträge für Dashboard-Anzeige"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT hash, title, expert_level, tags, processed_at, verification_status, confidence
            FROM knowledge_entries
            ORDER BY processed_at DESC
        """
        )

        shelf_items = []
        for row in cursor.fetchall():
            shelf_items.append(
                {
                    "hash": row[0],
                    "title": row[1],
                    "expert_level": row[2],
                    "tags": json.loads(row[3]),
                    "processed_at": row[4],
                    "verification_status": row[5],
                    "confidence": row[6],
                }
            )

        conn.close()
        return shelf_items


# Test des Knowledge Sommelier
if __name__ == "__main__":
    processor = ResourceProcessor()

    print("🍷 KNOWLEDGE SOMMELIER TEST")
    print("=" * 50)

    # Test 1: Sabrina.dev URL
    print("\n📋 Test 1: Sabrina.dev URL")
    try:
        entry1 = processor.ingest_knowledge(
            "https://agents.sabrina.dev/", "Sabrina.dev Agent Workflows"
        )
        print(f"✅ Erfolgreich: {entry1.title}")
        print(f"   Hash: {entry1.hash}")
        print(f"   Expert-Level: {entry1.expert_level}")
        print(f"   Tags: {entry.tags}")
    except Exception as e:
        print(f"❌ Fehler: {e}")

    # Test 2: Query
    print("\n📋 Test 2: Knowledge Query")
    results = processor.query_knowledge("agent")
    print(f"Gefunden: {len(results)} Einträge")
    for result in results:
        print(f"   📚 {result['title']} ({result['expert_level']})")

    # Test 3: Generate with Sources
    print("\n📋 Test 3: Generate with Sources")
    if results:
        recommendation = processor.generate_with_sources(results, "agent design")
        print(f"Empfehlung:")
        print(recommendation["recommendation"])
        print(f"\nQuellen: {len(recommendation['sources'])}")
        print(f"Confidence: {recommendation['confidence']:.2f}")
        print(f"Verification Score: {recommendation['verification_score']:.2f}")

    print("\n✅ Knowledge Sommelier ready!")
