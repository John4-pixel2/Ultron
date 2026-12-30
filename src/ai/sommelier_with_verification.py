#!/usr/bin/env python3
"""
Sommelier with Verification - Weinregal mit Prüfsiegel Integration

Kombiniert Sommelier Intelligence mit Knowledge Sommelier für
verifizierbare Empfehlungen.
"""

import json
from typing import Any, Dict

from src.ai.knowledge_sommelier import ResourceProcessor
from src.ai.sommelier_intelligence import (
    IntentAnalysis,
    SommelierIntelligence,
    UserIntent,
)


class VerifiedSommelier:
    """
    Sommelier mit verifizierbarem Wissen
    """

    def __init__(self):
        self.intelligence = SommelierIntelligence()
        self.knowledge_processor = ResourceProcessor()

    def craft_verified_response(self, user_input: str) -> str:
        """Erstelle verifizierte Sommelier-Antwort"""

        # 1. Verstehe Intent
        intent = self.intelligence.understand_intent(user_input)

        # 2. Prüfe auf Wissensanfragen
        if self._is_knowledge_query(user_input):
            return self._create_knowledge_response(user_input, intent)
        else:
            # 3. Normale Sommelier-Antwort
            return self.intelligence.craft_sommelier_response(intent, user_input)

    def _is_knowledge_query(self, user_input: str) -> bool:
        """Erkenne Wissensanfragen"""
        knowledge_keywords = [
            "was sagt",
            "was ist",
            "erkläre",
            "erklär",
            "wie funktioniert",
            "was sind",
            "quelle",
            "zitat",
            "nachweis",
            "beweis",
        ]

        user_input_lower = user_input.lower()
        return any(keyword in user_input_lower for keyword in knowledge_keywords)

    def _create_knowledge_response(
        self, user_input: str, intent: IntentAnalysis
    ) -> str:
        """Erstelle Wissensantwort mit Quellen-Verifizierung"""

        # Extrahiere Suchbegriffe
        search_terms = self._extract_search_terms(user_input)

        # Suche im Weinregal
        all_results = []
        for term in search_terms:
            results = self.knowledge_processor.query_knowledge(term)
            all_results.extend(results)

        # Entferne Duplikate
        unique_results = []
        seen_hashes = set()
        for result in all_results:
            if result["hash"] not in seen_hashes:
                unique_results.append(result)
                seen_hashes.add(result["hash"])

        # Generiere verifizierte Antwort
        if unique_results:
            recommendation = self.knowledge_processor.generate_with_sources(
                unique_results[:3], user_input
            )

            return self._format_verified_response(recommendation, user_input)
        else:
            return f"""
🍷 **Wissensanfrage:** {user_input}

📚 **Mein Weinregal:**
Leider habe ich zu dieser Frage noch keine passenden Ressourcen
im Weinregal.

🔍 **Vorschlag:**
Gib mir eine Quelle (URL oder Buch), dann verkoste ich sie
für dich und lege sie im Regal ab!

Beispiel: "Analysiere: https://agents.sabrina.dev/"
"""

    def _extract_search_terms(self, user_input: str) -> list:
        """Extrahiere Suchbegriffe aus User-Input"""
        # Einfache Extraktion - kann verbessert werden
        terms = []

        # Entferne Frage-Wörter
        stop_words = ["was", "wie", "warum", "welche", "sag", "erklär", "ist", "sind"]
        words = user_input.lower().split()

        for word in words:
            if word not in stop_words and len(word) > 2:
                terms.append(word)

        return terms[:3]  # Top 3 Begriffe

    def _format_verified_response(self, recommendation: Dict, user_input: str) -> str:
        """Formatiere verifizierte Antwort"""

        response = f"""
🍷 **Wissensanfrage:** {user_input}

📚 **Aus meinem Weinregal:**
{recommendation['recommendation']}

🔍 **Quellen-Verifizierung:**
"""

        for i, source in enumerate(recommendation["sources"], 1):
            response += f"""
{i}. 📖 **{source['title']}**
   - Expert-Level: {source['expert_level']}
   - Confidence: {source['confidence']:.1%}
   - Hash: {source['hash']}
   - Zitat: "{source['quote'][:100]}..."
"""

        response += f"""
📊 **Verifizierungs-Score:** {recommendation['verification_score']:.1%}
🎯 **Gesamt-Confidence:** {recommendation['confidence']:.1%}

💡 **Mein Sommelier-Tipp:**
Diese Empfehlung basiert auf analysierten Quellen aus meinem Weinregal.
Jede Aussage ist nachverfolgbar und verifizierbar.

Möchtest du mehr Details zu einer Quelle? 🍷
"""

        return response

    def ingest_and_verify(self, resource_url: str, title: str = None) -> str:
        """Ingestiere neue Ressource und verifiziere"""

        try:
            entry = self.knowledge_processor.ingest_knowledge(resource_url, title)

            return f"""
✅ **Wein verkostet und im Regal abgelegt!**

📚 **Details:**
- Titel: {entry.title}
- Hash: {entry.hash}
- Expert-Level: {entry.expert_level}
- Tags: {', '.join(entry.tags)}
- Key Quotes: {len(entry.key_quotes)}
- Confidence: {entry.confidence:.1%}

🔍 **Verifizierungs-Status:** {entry.verification_status}

💡 **Jetzt verfügbar:**
Du kannst mich jederzeit nach diesem Wissen fragen!
Beispiel: "Was sagt {entry.title} über [Thema]?"

🍷 Dein Sommelier
"""
        except Exception as e:
            return f"""
❌ **Fehler bei der Weinverkostung:**

{str(e)}

🔍 **Mögliche Lösungen:**
- Prüfe die URL auf Korrektheit
- Stelle sicher, dass die Seite erreichbar ist
- Versuche es mit einer anderen Quelle

💡 **Alternative:**
Gib mir den Inhalt als Text, dann analysiere ich direkt.

🍷 Dein Sommelier
"""


# Test des Verified Sommelier
if __name__ == "__main__":
    sommelier = VerifiedSommelier()

    print("🍷 VERIFIED SOMMELIER TEST")
    print("=" * 50)

    # Test 1: Normale Begrüßung
    print("\n📋 Test 1: Normale Begrüßung")
    response1 = sommelier.craft_verified_response("hi")
    print(response1[:200] + "...")

    # Test 2: Wissensanfrage (sollte leeren Weinregal zeigen)
    print("\n📋 Test 2: Wissensanfrage (leer)")
    response2 = sommelier.craft_verified_response("Was sagt Drucker über Delegation?")
    print(response2[:300] + "...")

    # Test 3: Ressource ingestieren
    print("\n📋 Test 3: Ressource ingestieren")
    response3 = sommelier.ingest_and_verify(
        "https://agents.sabrina.dev/", "Sabrina.dev Agent Workflows"
    )
    print(response3[:300] + "...")

    # Test 4: Wissensanfrage (sollte jetzt funktionieren)
    print("\n📋 Test 4: Wissensanfrage (mit Inhalt)")
    response4 = sommelier.craft_verified_response(
        "Was sind die wichtigsten Erkenntnisse?"
    )
    print(response4[:400] + "...")

    print("\n✅ Verified Sommelier ready!")
