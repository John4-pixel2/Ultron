#!/usr/bin/env python3
"""
Script to send a system status request to ShadowSommelier and forward the response to Validator.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path (accessing the parent project where agents are located)
# The agents are in /Users/johannesschreiber/PycharmProjects/PythonProject10/src/core/agents/
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.core.agents.shadow_sommelier_agent import ShadowSommelierAgent
from src.ai.unified_llm_client import UnifiedLLMClient


async def send_system_status_request():
    """Send the system status request to ShadowSommelier."""
    
    # Initialize LLM client
    llm_client = UnifiedLLMClient(model="llama3-8b-8192", simulation_mode=False)
    
    # Initialize ShadowSommelier agent
    shadow_agent = ShadowSommelierAgent(llm_client=llm_client)
    
    # Prepare the comprehensive request
    request = """
An: ShadowSommelier  
Betreff: Vollständiger System-Status & relevante Punkte

Bitte gib einen klaren, strukturierten Bericht zu folgenden Punkten:

### 1. Systemkomponenten
- Welche Komponenten laufen stabil?
- Welche sind getestet und freigegeben?
- Welche sind noch instabil, unvollständig oder nur konzeptionell vorhanden?

### 2. Agents & Kloninen
- Aktueller Status von Miss Lou, Selina und weiteren Kloninen
- Welche sind aktiv / standby / noch nicht inkubiert?
- Gibt es Qualitäts- oder Konsistenzprobleme?

### 3. Regalsegmentierung
- Ist die Trennung Business-Stream vs. Chamber weiterhin sauber?
- Gab es Vermischungen oder Grenzverletzungen?
- Wie stabil ist das Quarantäne-Protokoll?

### 4. Workflows & Orchestrierung
- Welche n8n- / Automatisierungs-Workflows sind aktiv?
- Welche sind geplant oder liegen brach?
- Wie ist der Stand der Telemetrie-Pipeline und des Dashboards?

### 5. Chamber-Matrix
- Status der geheimen Ankunfts-Prompts / Matrix
- Ist sie hinterlegt und geschützt?
- Gibt es offene Punkte bei Einwilligungs-Protokollen?

### 6. Offene Risiken & Blocker
- Was behindert aktuell den Fortschritt am stärksten?
- Welche technischen, organisatorischen oder inhaltlichen Lücken sind kritisch?

### 7. Empfohlene nächste Phasen
- In welcher Phase befinden wir uns genau?
- Was sollte als Nächstes priorisiert werden (Business-Raum / System-Stabilisierung / Chamber)?
- Welche Voraussetzungen müssen erfüllt sein, bevor der Adapter-AI sauber arbeiten kann?

### 8. Sonstige relevante Punkte
- Alles Weitere, das für eine optimierte Weiterarbeit wichtig ist (Tools, Researcher, rechtliche Hinweise, Ressourcen, fehlende Dokumentationen etc.)

Bitte antworte strukturiert und priorisiert.

---

Zusätzliche Kontext-Informationen für die Analyse:

### GitHub-Repository-Analyse

#### 1. awesome-selfhosted/awesome-selfhosted
- URL: https://github.com/awesome-selfhosted/awesome-selfhosted
- Beschreibung: Eine Liste von freien Software-Netzwerkdiensten und Webanwendungen, die auf eigenen Servern gehostet werden können
- Relevanz für Automation: Enthält eine umfangreiche Sammlung von self-hosted Tools für Automatisierung, CI/CD, Monitoring und mehr

#### 2. D4Vinci/Scrapling
- URL: https://github.com/D4Vinci/Scrapling
- Beschreibung: Ein Web Scraping Framework, das von einzelnen Requests bis zu Full-Scale Crawls alles abdeckt
- Key Features:
  - Scrapy-like Spider API mit async parse callbacks
  - Concurrent Crawling mit konfigurierbaren Limits
  - Multi-Session Support (HTTP + headless browser)
  - Pause & Resume mit crawldir
  - Streaming Mode für Real-Time Stats
  - Blocked Request Detection mit Auto-Retry
  - AutoThrottle für adaptive Delays
  - Robots.txt Compliance
  - Development Mode mit Response-Caching
  - Ready-made Spider Templates (CrawlSpider, SitemapSpider, etc.)
  - Built-in Export (JSON/JSONL/CSV/XML)
- Relevanz: Potentiell nützlich für Web-Scraping und Datenextraktion im System

#### 3. dietrichgebert/ponytail
- URL: https://github.com/dietrichgebert/ponytail
- Beschreibung: Macht deinen AI-Agenten wie der faulste Senior Dev im Raum denken. "The best code is the code you never wrote."
- Key Features:
  - Code-Review mit Fokus auf Reduktion (110 vs 67 in blind comparison)
  - Sicherheit: Bestand alle 30 Runs auf 6 Security-Tasks (SQL injection, path traversal, etc.)
  - /ponytail-review: Prüft Bugs, Security, Load, Tests, Speed und Reduktionsmöglichkeiten
  - /ponytail-audit: Ganze Repo-Analyse mit Priorisierung
  - Ponytail Band: Zeigt Kosten, Tokens, Agent-Time und Test-Status
  - Lazy-Prinzip: Nur notwendigen Code schreiben, aber Validation/Security nie opfern
- Relevanz: Könnte für Code-Qualität und -Optimierung im Master Sommelier System genutzt werden

### Cyber Liora Anfrage
Hinweis: Es wurde eine Anfrage von "Cyber Liora" erwähnt, aber keine spezifischen Details gefunden. Bitte prüfe, ob dies ein Agent, ein Workflow oder ein externer Kontext ist, der berücksichtigt werden muss.
"""
    
    print("=" * 80)
    print("SENDE ANFRAGE AN SHADOWSOMMELIER...")
    print("=" * 80)
    
    # Send request to ShadowSommelier
    response = await shadow_agent.handle_message(request)
    
    # Handle dict response (simulation mode) vs string response
    if isinstance(response, dict):
        response_text = str(response)
    else:
        response_text = response
    
    print("\n" + "=" * 80)
    print("ANTWORT VOM SHADOWSOMMELIER:")
    print("=" * 80)
    print(response_text)
    print("=" * 80)
    
    # Save response to file for Validator
    output_file = Path(__file__).parent.parent / "shadow_sommelier_response.md"
    output_file.write_text(response_text, encoding="utf-8")
    print(f"\nAntwort gespeichert in: {output_file}")
    
    return response


if __name__ == "__main__":
    asyncio.run(send_system_status_request())
