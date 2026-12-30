# Struktur-Tracking System

**Ziel:** Verhindern von Fehlannahmen über die Projektstruktur durch automatische Dokumentation und Tracking.

## Problem

Frühere Fehlannahmen:
- "Codemapper existiert nicht mehr" → Tatsächlich: Aktiv unter `/src/ai/code_mapper.py`
- "Swarm Orchestrator verschwunden" → Tatsächlich: Mehrere Instanzen vorhanden
- "Banking Komponenten nicht auffindbar" → Tatsächlich: Modular verteilt

## Lösung

### 1. Automatische Struktur-Dokumentation

**Skript:** `scripts/auto_document_structure.py`

Generiert automatisch:
- `PROJECT_STRUCTURE_CURRENT.md` - Aktuelle Struktur
- `.structure_cache.json` - Cache für Vergleiche

**Ausführung:**
```bash
python scripts/auto_document_structure.py
```

### 2. Regelmäßige Updates

**Option A: Pre-commit Hook**
```bash
# .git/hooks/pre-commit (bereits konfiguriert mit absoluten Pfaden)
python3 /Users/johannesschreiber/PycharmProjects/PythonProject10/scripts/auto_document_structure.py
git add /Users/johannesschreiber/PycharmProjects/PythonProject10/PROJECT_STRUCTURE_CURRENT.md
```

**Option B: CI/CD Integration**
```yaml
# .github/workflows/structure-check.yml
- name: Update Structure Documentation
  run: python scripts/auto_document_structure.py
```

**Option C: Manuelles Update vor wichtigen Änderungen**
```bash
# Vor großen Refactorings
python scripts/auto_document_structure.py
git commit -m "docs: Update structure documentation"
```

### 3. Änderungs-Tracking

**Datei:** `STRUCTURE_CHANGES.md` (manuell gepflegt)

Format:
```markdown
## 2026-07-26
- Codemapper: Bestätigt aktiv unter `/src/ai/code_mapper.py`
- Swarm Orchestrator: Hauptinstanz unter `/swarm/orchestrator.py`
- Banking: Modular verteilt zwischen `/src/core/banking_system.py` und Root-Dateien
```

### 4. Architektur-Dokumentation

**Datei:** `ARCHITECTURE.md`

Wird bei Strukturänderungen aktualisiert mit:
- Datum der letzten Aktualisierung
- Aktuelle Verzeichnisstruktur
- Position der Schlüsselkomponenten

## Workflow für Strukturänderungen

1. **Vor der Änderung:**
   ```bash
   python scripts/auto_document_structure.py
   git commit -m "docs: Structure before change"
   ```

2. **Während der Änderung:**
   - Verschiebe/Refaktoriere Komponenten
   - Aktualisiere `ARCHITECTURE.md` wenn nötig

3. **Nach der Änderung:**
   ```bash
   python scripts/auto_document_structure.py
   git diff PROJECT_STRUCTURE_CURRENT.md  # Überprüfen
   git commit -m "docs: Structure after change"
   ```

## Überprüfung vor Fehlannahmen

Bevor du annimmst, dass eine Komponente nicht existiert:

1. **Check:** `PROJECT_STRUCTURE_CURRENT.md` lesen
2. **Search:** `find . -name "*komponente*" -type f`
3. **Git:** `git log --all --oneline --grep="komponente"`
4. **Cache:** `.codemap_cache.json` prüfen (für Code-Elemente)

## Automatische Alerts

Geplant: Integration mit Supervisor Loop für automatische Struktur-Überprüfung

```python
# src/ai/structure_monitor.py
class StructureMonitor:
    def check_structure_changes(self):
        """Überprüft auf unkommentierte Strukturänderungen."""
        # Vergleicht .structure_cache.json mit aktueller Struktur
        # Warnt bei unerwarteten Änderungen
        pass
```

## Verantwortlichkeiten

- **Vor großen Refactorings:** Manuelles Update der Dokumentation
- **Tägliche Arbeit:** Pre-commit Hook für automatische Updates
- **Wöchentliche Review:** Überprüfung der STRUCTURE_CHANGES.md

## Erfolgsmetriken

- Keine Fehlannahmen über Komponenten-Existenz
- Aktuelle ARCHITECTURE.md bei jedem Release
- Automatische Erkennung von Strukturänderungen
