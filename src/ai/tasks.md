# Aufgabenliste: Sommelier Kontext-Awareness Bugfix

Dieses Dokument beschreibt die notwendigen Schritte zur Implementierung des Bugfixes für die fehlende Kontext-Awareness des Master Sommelier Agenten. Der Ansatz konzentriert sich auf eine schlanke Lösung durch das direkte Laden relevanter Markdown-Dateien in den System-Prompt beim Start des Agenten.

## 🎯 Ziel
Der Master Sommelier Agent soll beim Start automatisch relevante Projektinformationen aus ausgewählten Markdown-Dateien laden und diese in seinen System-Prompt injizieren, um fundiertere und kontextbezogenere Antworten zu liefern, ohne dabei die Architektur unnötig zu erweitören.

## 🔧 Technische Umsetzung

### Phase 1: Kontext-Laden und System-Prompt-Injektion

1.  **Identifikation der relevanten Kontext-Dateien:**
    *   Bestimme die 3-5 wichtigsten `.md`-Dateien im Projekt-Root-Verzeichnis (z.B. `CONSOLIDATED_ROADMAP.md`, `PROJECT_MASTER_PLAN.md`, etc.), die den Kernkontext für den Master Sommelier bilden.
    *   *Verantwortlich:* Entwickler
    *   *Geschätzte Zeit:* 0.5 Stunden

2.  **Anpassung von `src/core/agents/master_sommelier_agent.py`:**
    *   **Importe:** Stelle sicher, dass `os` und `pathlib.Path` importiert sind.
    *   **Kontext-Ladefunktion:**
        *   Füge eine private Methode (z.B. `_load_project_context()`) zur Klasse `MasterSommelierAgent` hinzu.
        *   Diese Methode soll eine Liste der identifizierten `.md`-Dateipfade (relativ zum Projekt-Root) definieren.
        *   Iteriere über diese Dateipfade. Für jede Datei:
            *   Versuche, den Inhalt der Datei zu lesen.
            *   Füge den Inhalt zu einem akkumulierten String hinzu, idealerweise mit einem klaren Trennzeichen oder Header (z.B. `--- Kontext aus [Dateiname] ---\n[Inhalt]\n`).
            *   Behandle `FileNotFoundError` und andere Lese-Fehler elegant (logge eine Warnung, aber fahre fort).
        *   Die Methode gibt den akkumulierten Kontext-String zurück.
    *   **Integration in `__init__`:**
        *   Rufe `self._load_project_context()` einmalig im `__init__` des `MasterSommelierAgent` auf.
        *   Speichere den geladenen Kontext in einer Instanzvariable (z.B. `self.project_context`).
    *   **System-Prompt-Erweiterung:**
        *   Modifiziere die Logik, die den `system_prompt` für den `UnifiedLLMClient` erstellt.
        *   Präpariere den `self.project_context` an den bestehenden Basis-System-Prompt des Master Sommelier.
        *   Stelle sicher, dass die Kombination von Kontext und Basis-Prompt eine kohärente Anweisung für das LLM bildet.
    *   *Verantwortlich:* Entwickler
    *   *Geschätzte Zeit:* 2-3 Stunden

### Phase 2: Tests und Validierung

1.  **Funktionale Tests:**
    *   Starte das System und den Master Sommelier Agenten.
    *   Stelle Fragen, deren Antworten direkt von den Inhalten der geladenen `.md`-Dateien abhängen (z.B. "Was ist der aktuelle Stand der Swarm-Orchestrator Enhancement gemäß der Roadmap?").
    *   Verifiziere, dass die Antworten des Master Sommelier Agenten die Informationen aus den `.md`-Dateien korrekt widerspiegeln.
    *   Stelle allgemeine Fragen, um sicherzustellen, dass die Kontext-Injektion keine negativen Auswirkungen auf die Fähigkeit des Agenten hat, generische Anfragen zu beantworten.
    *   Teste das Verhalten, wenn eine der konfigurierten `.md`-Dateien fehlt (es sollte eine Warnung geloggt werden, aber der Agent sollte weiterhin funktionieren).
    *   *Verantwortlich:* Entwickler / Tester
    *   *Geschätzte Zeit:* 1-2 Stunden

## ✅ Definition of Done
*   Der Master Sommelier Agent lädt beim Start die konfigurierten `.md`-Dateien.
*   Der Inhalt der `.md`-Dateien wird erfolgreich in den System-Prompt injiziert.
*   Der Agent kann Fragen beantworten, die spezifisches Wissen aus den geladenen `.md`-Dateien erfordern.
*   Das System verhält sich robust bei fehlenden Kontext-Dateien.
*   Keine neuen Klassen oder Verzeichnisse wurden erstellt.
*   Der Code-Fix ist auf ca. 20-30 Zeilen beschränkt.