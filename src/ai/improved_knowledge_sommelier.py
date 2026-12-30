#!/usr/bin/env python3
"""
Improved Knowledge Sommelier - Bessere Content-Verarbeitung

Verbesserte Version mit:
- Besserer Text-Extraktion
- Intelligenterer Key-Quote-Extraktion
- Markdown-Unterstützung
- Bessere Tag-Generierung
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


class ImprovedResourceProcessor:
    """
    Verbesserte Ressourcen-Verarbeitung
    """

    def __init__(self, db_path: str = "improved_knowledge_sommelier.db"):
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

        conn.commit()
        conn.close()

    def hash_content(self, content: str) -> str:
        """Erstelle Fingerprint des Inhalts"""
        return hashlib.md5(content.encode("utf-8")).hexdigest()[:12]

    def clean_content(self, content: str) -> str:
        """Bereinige Content von HTML/Markdown Tags"""

        # Entferne HTML-Tags
        if "<" in content and ">" in content:
            soup = BeautifulSoup(content, "html.parser")
            content = soup.get_text()

        # Entferne Markdown-Formatierungen
        content = re.sub(r"#+\s*", "", content)  # Headers
        content = re.sub(r"\*\*(.*?)\*\*", r"\1", content)  # Bold
        content = re.sub(r"\*(.*?)\*", r"\1", content)  # Italic
        content = re.sub(r"`(.*?)`", r"\1", content)  # Inline code
        content = re.sub(r"```(.*?)```", r"\1", content, flags=re.DOTALL)  # Code blocks
        content = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", content)  # Links

        # Entferne überflüssige Whitespaces
        content = re.sub(r"\s+", " ", content)
        content = content.strip()

        return content

    def extract_key_concepts_improved(
        self, content: str, max_quotes: int = 10
    ) -> List[Dict[str, str]]:
        """Verbesserte Key-Concept-Extraktion"""

        # Bereinige Content zuerst
        clean_content = self.clean_content(content)

        # Finde wichtige Sätze
        sentences = re.split(r"[.!?]+", clean_content)
        key_quotes = []

        # Verbesserte Wichtigkeits-Patterns
        importance_patterns = {
            "definitions": [
                r"\b(is|are|defines?|means?|refers to)\b.*?\b(frame|framework|system|approach|method|technique)\b",
                r"\b(frame|framework|system|approach|method|technique)\b.*?\b(is|are|defines?|means?|refers to)\b",
            ],
            "benefits": [
                r"\b(help|enables?|allows?|supports?|provides?|offers?)\b.*?\b(to|for|with)\b",
                r"\b(benefit|advantage|strength|feature|capability)\b.*?\b(is|are)\b",
            ],
            "technical": [
                r"\b(implement|build|create|develop|design|architecture)\b",
                r"\b(api|interface|component|module|library|tool)\b",
                r"\b(integration|connection|workflow|pipeline|process)\b",
            ],
            "quantitative": [
                r"\b(\d+\.?\d*%|\d+\.?\d*\s*(percent|times?|x|fold))\b",
                r"\b(\d+)\s*(examples?|cases?|instances?|scenarios?)\b",
            ],
        }

        for i, sentence in enumerate(sentences):
            sentence = sentence.strip()
            if len(sentence) < 30 or len(sentence) > 300:
                continue

            # Bewerte Wichtigkeit
            importance_score = 0
            matched_patterns = []

            for category, patterns in importance_patterns.items():
                for pattern in patterns:
                    if re.search(pattern, sentence, re.IGNORECASE):
                        importance_score += 1
                        matched_patterns.append(category)
                        break

            # Bonus für Sätze mit Keywords
            keywords = [
                "langchain",
                "agent",
                "framework",
                "automation",
                "ai",
                "machine learning",
            ]
            for keyword in keywords:
                if keyword.lower() in sentence.lower():
                    importance_score += 0.5

            if importance_score >= 0.5 or len(key_quotes) < max_quotes:
                key_quotes.append(
                    {
                        "quote": sentence,
                        "context": f"Absatz {i+1}",
                        "importance": importance_score,
                        "matched_patterns": matched_patterns,
                        "length": len(sentence),
                    }
                )

        # Sortiere nach Wichtigkeit
        key_quotes.sort(key=lambda x: x["importance"], reverse=True)
        return key_quotes[:max_quotes]

    def assess_difficulty_improved(self, content: str, key_quotes: List[Dict]) -> str:
        """Verbesserte Difficulty Assessment"""

        clean_content = self.clean_content(content)
        content_length = len(clean_content)

        # Technische Komplexität
        tech_keywords = [
            "api",
            "interface",
            "integration",
            "architecture",
            "system",
            "framework",
        ]
        tech_score = sum(
            1 for keyword in tech_keywords if keyword.lower() in clean_content.lower()
        )

        # Strukturelle Komplexität
        sections = len(re.findall(r"\n#{1,3}\s+", clean_content))
        lists = len(re.findall(r"\n[*+-]\s+", clean_content))

        # Gesamtbewertung
        complexity_score = content_length / 1000 + tech_score + sections + lists / 10

        if complexity_score < 2:
            return "Beginner"
        elif complexity_score < 8:
            return "Intermediate"
        elif complexity_score < 20:
            return "Advanced"
        else:
            return "Expert"

    def auto_tag_content_improved(
        self, content: str, key_quotes: List[Dict]
    ) -> List[str]:
        """Verbesserte Tag-Generierung"""

        clean_content = self.clean_content(content)
        tags = []

        # Themen-basierte Tags mit mehr Patterns
        topic_patterns = {
            "AI Agents": [
                r"\b(agent|agents?|autonomous|swarm|orchestrat|multi-agent)\b",
                r"\b(llm|large language model|gpt|claude|gemini)\b",
            ],
            "Business": [
                r"\b(business|strateg|management|leadership|organization)\b",
                r"\b(productivity|efficiency|workflow|automation)\b",
            ],
            "Technical": [
                r"\b(code|programming|development|system|architecture)\b",
                r"\b(api|interface|integration|framework|library)\b",
            ],
            "Machine Learning": [
                r"\b(machine learning|ml|deep learning|neural|model)\b",
                r"\b(training|inference|prediction|classification)\b",
            ],
            "Data": [
                r"\b(data|database|storage|processing|analysis)\b",
                r"\b(vector|embedding|search|retrieval)\b",
            ],
        }

        for tag, patterns in topic_patterns.items():
            for pattern in patterns:
                if re.search(pattern, clean_content, re.IGNORECASE):
                    tags.append(tag)
                    break

        return list(set(tags))  # Entferne Duplikate

    def ingest_knowledge_improved(
        self, resource_url_or_file: str, title: str = None
    ) -> KnowledgeEntry:
        """Verbesserte Knowledge-Ingestion"""

        print(f"🍷 Verbesserter Sommelier verkostet: {resource_url_or_file}")

        # 1. Lese Inhalt
        if resource_url_or_file.startswith("http"):
            content = self._fetch_url_content(resource_url_or_file)
        else:
            content = self._read_file_content(resource_url_or_file)

        if not content:
            raise ValueError(f"Konnte Inhalt nicht laden: {resource_url_or_file}")

        # 2. Erstelle Fingerprint
        content_hash = self.hash_content(content)

        # 3. Verbesserte Key Concepts Extraktion
        key_quotes = self.extract_key_concepts_improved(content)

        # 4. Verbesserte Bewertung und Tagging
        expert_level = self.assess_difficulty_improved(content, key_quotes)
        tags = self.auto_tag_content_improved(content, key_quotes)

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
            confidence=0.90,  # Höhere Confidence durch verbesserte Verarbeitung
            verification_status="verified",
        )

        # 6. Speichere in Weinregal
        self._save_entry(entry, content)

        print(f"✅ Verbesserte Weinverkostung: {entry.title}")
        print(f"   📚 Expert-Level: {entry.expert_level}")
        print(f"   🏷️  Tags: {', '.join(entry.tags)}")
        print(f"   🔍 Key Quotes: {len(entry.key_quotes)}")
        print(f"   📈 Confidence: {entry.confidence:.1%}")

        return entry

    def _fetch_url_content(self, url: str) -> str:
        """Hole Inhalt von URL mit besserer Fehlerbehandlung"""
        try:
            headers = {"User-Agent": "Knowledge-Sommelier-Improved/1.0"}
            response = requests.get(url, timeout=30, headers=headers)
            response.raise_for_status()

            # Spezielle Behandlung für GitHub Raw URLs
            if "raw.githubusercontent.com" in url:
                return response.text

            # HTML zu Text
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
            if "sabrina.dev" in source:
                return "Sabrina.dev Agent Workflows"
            elif "github.com" in source:
                return source.split("/")[-1].replace("-", " ").title()
            elif "raw.githubusercontent.com" in source:
                path_parts = source.split("/")
                return (
                    path_parts[-1].replace("-", " ").title()
                    or path_parts[-2].replace("-", " ").title()
                )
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


# Test des Improved Knowledge Sommelier
if __name__ == "__main__":
    processor = ImprovedResourceProcessor()

    print("🍷 IMPROVED KNOWLEDGE SOMMELIER TEST")
    print("=" * 50)

    # Test 1: LangChain README (verbessert)
    print("\n📋 Test 1: LangChain README (verbessert)")
    try:
        entry1 = processor.ingest_knowledge_improved(
            "https://raw.githubusercontent.com/langchain-ai/langchain/master/README.md",
            "LangChain README (Improved)",
        )
        print(f"✅ Erfolgreich: {entry1.title}")
        print(f"   Hash: {entry1.hash}")
        print(f"   Expert-Level: {entry1.expert_level}")
        print(f"   Tags: {entry.tags}")
        print(f"   Confidence: {entry1.confidence:.1%}")

        # Zeige die besten Quotes
        print(f"   Top 3 Quotes:")
        for i, quote in enumerate(entry1.key_quotes[:3], 1):
            print(
                f"     {i}. \"{quote['quote'][:80]}...\" (Wichtigkeit: {quote['importance']})"
            )

    except Exception as e:
        print(f"❌ Fehler: {e}")

    print("\n✅ Improved Knowledge Sommelier ready!")
