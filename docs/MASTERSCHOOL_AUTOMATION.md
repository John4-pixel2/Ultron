# Masterschool Automation — Dokumentation

Stand: 2026-12-29

## Übersicht

Vollständige Pipeline zur automatisierten Bearbeitung des Masterschool-Campus:
Login → Fortschritt → Lektionen lösen (mit Retry) → Insights → semantischer Index → Mentor-Q&A.

Alles unter `scripts/masterschool/` — API-basiert (Playwright nur für Session + Exercise-UI).

## Module

| Datei | Zweck |
|-------|-------|
| `auth.py` | Playwright-Login, speichert `storage_state` (7 Tage gültig). Magic-Link oder manuell. |
| `progress.py` | Holt `/api/v1/campus/user/progress` + `/program` via API → `data/masterschool_progress.json` |
| `lesson.py` | Findet nächste Lektion, extrahiert Aufgaben + Exercise-IDs, generiert Code via LLM, führt Run/Review aus, Retry-Loop (3 Versuche mit Reviewer-Feedback), generiert Insight-Notiz |
| `mentor.py` | Beantwortet Fragen auf Basis des Gelernten (semantisch via Supabase, Fallback: Keyword) |
| `rag.py` | Embeddings (sentence-transformers, lokal) + Supabase pgvector Index/Suche |

## Datenfluss

```
auth.py ──► storage_state.json
progress.py ──► data/masterschool_progress.json (Units/Sprints/Lessons, isCompleted, locked)
lesson.py ──► data/masterschool_lessons.json (Codes, Reviews, Versuche)
          ──► insights/masterschool/*.md (LLM-Lernnotizen pro Lektion)
          ──► insights/masterschool/SAMMEL.md (Konsolidierung via mentor --consolidate)
rag.py ──► Supabase-Tabelle masterschool_embeddings (vector(384))
mentor.py ──► semantische Suche → UnifiedLLMClient (Mentor-Prompt, Socratic-Stil)
```

## Befehle

```bash
# Session (einmalig / bei Ablauf)
.venv/bin/python -m scripts.masterschool.auth
.venv/bin/python -m scripts.masterschool.auth --check

# Fortschritt
.venv/bin/python -m scripts.masterschool.progress

# Lektionen
.venv/bin/python -m scripts.masterschool.lesson --next          # nächste anzeigen
.venv/bin/python -m scripts.masterschool.lesson --solve         # eine lösen
.venv/bin/python -m scripts.masterschool.lesson --solve --dry   # nur Code generieren
.venv/bin/python -m scripts.masterschool.lesson --all --max=50  # alle sequentiell

# RAG
.venv/bin/python -m scripts.masterschool.rag --setup    # SQL für Supabase (1× ausführen)
.venv/bin/python -m scripts.masterschool.rag --index    # Insights+Lessons indizieren
.venv/bin/python -m scripts.masterschool.rag --search "..."

# Mentor
.venv/bin/python -m scripts.masterschool.mentor --ask "Was ist eine Liste?"
.venv/bin/python -m scripts.masterschool.mentor --list
.venv/bin/python -m scripts.masterschool.mentor --consolidate
```

## Technische Details

- **Session**: `data/masterschool_storage_state.json`, max. 7 Tage alt, sonst Re-Login (Magic-Link an `MASTERSCHOOL_EMAIL` in `.env`)
- **API-Auth**: `accessToken` aus localStorage, `Authorization: Bearer` + `credentials: include`
- **Code-Insert**: Monaco-API `monaco.editor.getModels()[0].setValue(code)`
- **Erfolgs-Erkennung**: Review-Text — "Congratulations"/"Well done" ohne "Have another look" = bestanden
- **Retry**: `MAX_ATTEMPTS = 3`, Reviewer-Feedback wird als Kontext an LLM zurückgegeben
- **Embeddings**: `all-MiniLM-L6-v2` (sentence-transformers, lokal, 384 Dim) — kein API-Key
- **LLM**: `UnifiedLLMClient` (agent_type: `coder` für Code, `mentor` für Q&A)

## Bekannte Grenzen

- Nur Python-Code-Exercises (`/campus/exercise/`-iframes); HTML/CSS/JS, Quizze, Textaufgaben nicht abgedeckt
- Aufgabenstellung = erster Body-Text (max. 60 Zeilen) — bei komplexen Lektionen evtl. unvollständig
- `--all` ist sequentiell (~1 Lektion/Minute); Volllauf über Stunden
- ToS-Risiko: Vollautomatisierung kann gegen Masterschool-Richtlinien verstoßen

## Visuelle Diagnose & Zustands-Polling (2026-12-29)

`masterschool_vision_debug.py` (Projekt-Root) kombiniert lokale Bildanalyse
(`operator_ultron/core/vision.py`: Apple Vision, Fallback Tesseract/Pillow)
mit URL/Titel/DOM-Text und klassifiziert Seiten deterministisch (ohne LLM):
`login_required`, `email_verification`, `dashboard`, `course`, `quiz`,
`error`, `loading`, `unknown` — inklusive Konfidenz und Belegen (`url:`,
`text:`, `ocr:`).

- **CLI:** `venv_ai_core/bin/python masterschool_vision_debug.py <screenshot> [--url URL] [--title T] [--text TEXT] [--json]`
- **Selenium:** `wait_for_browser_state(driver, timeout=..., poll=0.2, require_change_from=...)` pollt `document.readyState`/URL/Text und analysiert optional den finalen Screenshot; `diagnose_page(...)` liefert Bildfakten (OCR, Farben, Layout) plus Zustand.
- **Playwright:** `wait_for_playwright_state(page, ...)` als async-Pendant.
- **Aktive Pipeline:** `scripts/masterschool/auth.py` wartet adaptiv auf Login-/Verify-/Campus-Zustände statt fester `wait_for_timeout`-Blöcke; `scripts/masterschool/progress.py` pollt `accessToken` bis 8 s statt 4 s blind zu warten.
- **Legacy-Skripte:** `stable_masterschool_workflow.py` und `screenshot_analyzer.py` nutzen Zustands-Polling, Screenshot-Diagnosen und sichere URL-Ausgabe; `screenshot_analyzer.py` analysiert vorhandene PNGs lokal und schreibt `screenshot_vision_report_*.json`.
- **Sicherheit:** hartcodierte Login-Tokens in `stable_masterschool_workflow.py`, `screenshot_analyzer.py` und `start_masterschool_automation.py` entfernt; Login-URL kommt aus `MASTERSCHOOL_LOGIN_URL` oder `jwt_token_manager`; `safe_url()` maskiert `login-proxy`-Tokens/JWTs in Ausgaben und Reports.
- **Tests:** `venv_ai_core/bin/python -m unittest tests.test_masterschool_vision_debug -v` (17 Tests: Zustände, URL-Maskierung, Polling/Timeout, Playwright-Adapter, Script-Hygiene). Live-Login/Browser wurde nicht ausgeführt.

## Agenten-Anbindung & Local-only-Speicherung (2026-12-29)

`src/ai/vision_audit.py` ist der lokale Tool-Wrapper für Agenten (`ui_audit`,
`vision_inspect`, `audit_screenshot`, `smoke_check`, `run_visual_smoke_tests`,
`task_visual_smoke`). Er liefert nur deterministische Textfakten (Zustand,
Konfidenz, Belege, Farben, Stil, Layout, OCR-Auszug) plus Storage-Policy.

- **Speicherung:** Screenshots bleiben am Aufrufer-Pfad (keine Kopie); der
  Vision-Cache in `operator_ultron/core/vision.py` liegt nur im Arbeitsspeicher
  (max. 16 Einträge). **Kein Schreiben nach Supabase oder ins Vektor-Gedächtnis**
  (`persisted: false`, `storage: {supabase: "never written", vector_memory: "never written"}`).
  Ausnahmen sind bestehende explizite RAG-Flows (`masterschool/rag.py`) und der
  lokale Report von `screenshot_analyzer.py`; die visuelle Agenten-Prüfung schreibt nichts.
- **UI/UX-Agent:** `src/ai_developer_team/generated_agents/ui_ux_designer_20260223_193404.py`
  (und neue via `dynamic_agent_generator.py`) prüft `task.metadata["screenshot_path"]`
  bzw. Bildpfade in Titel/Beschreibung, injiziert die Fakten in den Prompt, verbietet
  erfundene Spalten/Farben/Elemente und gibt `visual_audit` + `tools_used: ["ui_audit"]` zurück.
  `DevelopmentTask.metadata` ist optional.
- **UIUXDecisionEngine:** `propose_from_audit(audit, context)` erzeugt eine Entscheidung
  (Layout oder Farbschema je nach Fakten), kappt Confidence auf 0,85 (Pending-Approval),
  hängt den `visual_audit`-Eintrag mit Belegen/Storage an den Audit-Trail und persistiert
  Enum-sicher in `.knowledge/uiux_decisions.json`.
- **QA/Frontend/Backend-Agenten:** `task_visual_smoke(task)` prüft optional den Task-Screenshot
  gegen `metadata["expected_state"]` und hängt `details.visual_smoke` an (`smoke_ok`,
  `persisted: false`); ohne Screenshot keine Änderung.
- **Tests:** `venv_ai_core/bin/python -m unittest tests.test_vision_audit_agent_integration -v`
  (7 Tests: Local-only-Policy/Prompt, Task-Smoke, UI-Agent, QA-Agent, DecisionEngine-Persistenz,
  Generator-Template/Compile).

## Dashboard-Tab im Swarm Control Center (2026-12-29)

Der aktive Swarm-Dashboard-Tab **Masterschool** ist read-only und liest direkte
lokale Daten (keine Schreiboperationen, keine Secrets, keine Session-Inhalte):

- `scripts/swarm_dashboard.py`: Tab `Masterschool` mit Zielstatus (Programm,
  Gesamtfortschritt, erledigte Lektionen, Datenalter), Session-Frische
  (Dateialter des Storage-States, max. 7 Tage), nächster Schritt (Unit/Sprint/
  offene Lektionen), Unit-/Sprint-Roadmap mit Status `erledigt/läuft/offen/gesperrt`,
  Aktivität aus `data/masterschool_lessons.json`, Lernnotizen-Zähler,
  Terminal-Befehle und lokaler Bilddiagnose (`vision_audit`; Upload wird nur
  temporär lokal verarbeitet und gelöscht). Die Oberfläche und die
  Bilddiagnose-Fakten sind vollständig DE/EN (`format_audit_for_prompt(..., lang=...)`);
  der DE/EN-Umschalter sitzt sichtbar im Kopfbereich des Dashboards (Session-Key `ui_language`).
  Er wirkt auch auf den Sommelier-Tab: Schnellfragen, System-/Offline-Antwort,
  Live-Umgebungsstatus, Projektwissen (`docs/PROJECT_KNOWLEDGE_EN.md` bei EN)
  und getrennte Chat-Historien pro Sprache (`sommelier_messages_{language}`).
- `scripts/masterschool/overview.py`: Streamlit-freie Datenhelfer
  (`load_progress`, `goal_overview`, `session_status`, `lesson_activity`,
  `insights_summary`, `build_overview`), unit-testbar.
- `start_masterschool_automation.py`: hartcodiertes Login-Token entfernt;
  Login nutzt `resolve_masterschool_login_url()` und adaptives
  `wait_for_browser_state()`.
- **Start:** `venv_ai_core/bin/streamlit run scripts/swarm_dashboard.py --server.address 127.0.0.1 --server.port 8501`
- **Tests:** `venv_ai_core/bin/python -m unittest tests.test_masterschool_overview -v`
  (8 Tests: Ziel-/Sprintlogik, Session-Frische, Aktivität, fehlende Dateien,
  Tab-Verdrahtung/Übersetzungen, Starter-Hygiene).

## Supabase Setup (1×)

```bash
.venv/bin/python -m scripts.masterschool.rag --setup > /tmp/ms_rag.sql
# Inhalt im Supabase SQL Editor ausführen
```
