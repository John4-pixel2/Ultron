# 🍷 24/7 Self-Improving Swarm — Runbook

Minimal-Setup: **FreeLLM-Proxy + SelfImprovingSwarm per launchd**.
Kein Jarvis/OpenUltron-Umbau, keine Auto-Commits/Pushes.

## Architektur

| Dienst | LaunchAgent | Intervall |
|---|---|---|
| FreeLLM-Proxy (lokal auf `127.0.0.1:3001`) | `com.sommelier.freellm` | dauerhaft (`KeepAlive`) |
| Swarm-Zyklus (1 Improvement, 24h-Fenster) | `com.sommelier.swarm` | alle 3600 s (`StartInterval`) |

Der Swarm-Runner `scripts/run_swarm_cycle.py`:
1. nimmt ein nicht-blockierendes Lockfile (`logs/swarm/run.lock`),
2. prüft FreeLLM (`/api/ping`),
3. lädt freigegebene Vorschläge aus `data/swarm_approvals.json`,
4. führt **einen** `SelfImprovingSwarm.run_improvement_cycle()` aus (Timeout 600 s),
5. legt neue `PROTOTYPE`-/Risk-Vorschläge in der Freigabe-Queue ab,
6. fragt FreeLLM optional nach einer kurzen Advisory-Zusammenfassung,
7. schreibt JSON-Logs nach `logs/swarm/`.

## Web-Dashboard

Lokales Streamlit-Control-Center (nur `127.0.0.1`):

```bash
venv_ai_core/bin/streamlit run scripts/swarm_dashboard.py \
  --server.address 127.0.0.1 --server.port 8501 \
  --server.headless true --browser.gatherUsageStats false
```

Danach im Browser öffnen: **http://127.0.0.1:8501**

Hinweis Betrieb: Das Dashboard läuft aktuell als `nohup`-Prozess (PID in
`logs/swarm/dashboard.pid`), **nicht** als eigener LaunchAgent. Nach Reboot/Logout
neu starten:

```bash
kill "$(cat logs/swarm/dashboard.pid)" 2>/dev/null || true
nohup venv_ai_core/bin/streamlit run scripts/swarm_dashboard.py \
  --server.address 127.0.0.1 --server.port 8501 \
  --server.headless true --browser.gatherUsageStats false \
  > logs/swarm/dashboard.log 2>&1 &
echo $! > logs/swarm/dashboard.pid
```

Enthalten:
- **Übersicht**: FreeLLM-Health, letzter Lauf, nächster geplanter Lauf, Top-Chancen,
  FreeLLM-Advisory, Buttons für Dry-Run und 1-Improvement-Lauf.
- **Freigaben**: offene Vorschläge mit geplanten Dateiänderungen, Code-Preview,
  Tests und Rollback; Buttons „Freigeben“, „Freigeben & ausführen“, „Ablehnen“.
  Entscheidungen landen in `data/swarm_approvals.json`.
- **Advisor**: FreeLLM-gestützte, **read-only** Beratung pro Vorschlag:
  - standardmäßig nur offene (`pending`) Vorschläge; Toggle „Auch entschiedene
    Vorschläge anzeigen“ zeigt auch abgelehnte/ausgeführte,
  - Datei-Vorschau mit aktuellem Inhalt und geplantem Code (ohne Schreiben),
  - Aktionen „Bewerten“, „Alternativen“, „Vorschau erzeugen“ und freie Frage,
  - sichtbarer Kontext (Vorschlag, Zielcode, ggf. `RLS_AUDIT.md`),
  - Verlauf der Anfragen in `logs/swarm/advisor_history.jsonl`.
- **🍷 Sommelier**: read-only Chat-Guide zur Seite selbst (FreeLLM):
  - freundliche Master-Sommelier-Persona (herzlich, einladend, ehrlich,
    Du-Form) mit Begrüßungsfenster, Status-Pills, 3-Schritte-Erklärung und
    Schnellnavigation,
  - kontextabhängige „💡 Schnellfragen“ (z. B. offene Freigaben, Dry-Run vs.
    1 Improvement, RLS-Migration prüfen, Logs) starten per Klick direkt eine
    Chat-Frage; „Ersten offenen Vorschlag im Advisor öffnen“ wechselt direkt,
  - erklärt Tabs, Buttons und Workflows („Was ist das?“, „Worauf klicke ich?“,
    „Welche Schritte mache ich?“) anhand einer festen Seitenkarte und des
    aktuellen Swarm-Zustands,
  - beantwortet als Mentor Projektfragen zu Techstack, Architektur (z. B.
    Agent Factory, Zero Pain, 24/7-Swarm), Verbindungen/Integrationen,
    Projekten (Banking, GitHub/Knowledge Harvester, YouTube/NoteGPT,
    Research Lab, Masterschool), Dashboards/Zuständen und seinem eigenen
    Fundort in Datei/Pfad,
  - nutzt dafür das kuratierte Projektwissen `docs/PROJECT_KNOWLEDGE.md`
    (DE) bzw. `docs/PROJECT_KNOWLEDGE_EN.md` (EN), geladen über
    `swarm/project_knowledge.py` mit Quellenpfaden im Wissen, plus
    einen read-only Live-Umgebungsstatus (Loopback-Port-Checks 8501–8504 und
    3001, Dashboard-PID, Git-Branch/Remote, LaunchAgents, Harvester-Daten);
    historische Snapshots wie `.knowledge/dashboard_health.json` werden als
    solche gekennzeichnet,
  - erfindet keine Dateien/Pfade/Ports: fehlt eine Information, sagt er das und
    verweist auf `docs/PROJECT_KNOWLEDGE.md` zum Ergänzen,
  - schlägt optional whitelisted Seitenaktionen vor (Tab öffnen oder offenen
    Vorschlag im Advisor auswählen), die als explizite Buttons erscheinen,
  - kann nichts freigeben, ablehnen, ausführen oder schreiben; Verlauf in
    `logs/swarm/sommelier_chat.jsonl`.
- **Verlauf & Logs**: Zyklus-Historie, Swarm- und FreeLLM-Logs.

Freigegebene Vorschläge werden beim nächsten stündlichen Lauf automatisch
ausgeführt; „Freigeben & ausführen“ startet den Zyklus sofort. Der Advisor
ändert oder genehmigt nie selbstständig etwas.

## Status & Logs

```bash
launchctl print gui/$(id -u)/com.sommelier.freellm | grep -E 'state|pid|last exit'
launchctl print gui/$(id -u)/com.sommelier.swarm   | grep -E 'state|pid|last exit|run interval'

tail -f logs/swarm/launchd.out.log logs/swarm/launchd.err.log
tail -f logs/freellm/launchd.out.log logs/freellm/launchd.err.log
cat logs/swarm/latest.json
ls -lt logs/swarm/cycle_*.json | head
```

FreeLLM-Health:

```bash
curl -sS http://127.0.0.1:3001/api/ping
```

## Manuell ausführen

```bash
venv_ai_core/bin/python scripts/run_swarm_cycle.py --max-improvements 1
# nur beobachten/analysieren, nichts anwenden:
venv_ai_core/bin/python scripts/run_swarm_cycle.py --max-improvements 0
```

## Pausieren / Fortsetzen

```bash
# Swarm pausieren
launchctl bootout gui/$(id -u)/com.sommelier.swarm

# Swarm wieder aktivieren (führt auch sofort einen Lauf aus)
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.sommelier.swarm.plist
```

FreeLLM hält `KeepAlive` — bei Absturz startet launchd automatisch neu.

## Intervall ändern

1. `deploy/launchd/com.sommelier.swarm.plist` bearbeiten (`StartInterval` in Sekunden).
2. Kopieren und neu laden:

```bash
cp deploy/launchd/com.sommelier.swarm.plist ~/Library/LaunchAgents/
launchctl bootout gui/$(id -u)/com.sommelier.swarm
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.sommelier.swarm.plist
```

## Guards

- FreeLLM bindet nur an `127.0.0.1` (per launchd-Env `HOST=127.0.0.1`).
- Max. 1 Improvement pro Lauf; Prototypen und High-Risk-Vorschläge brauchen
  menschliche Freigabe und werden nur geloggt.
- `add` überschreibt bestehende Dateien nicht; `modify` dupliziert identische
  Snippets nicht (z. B. Makefile-Targets).
- Bereits automatisierte repetitive Commands werden vom Observer übersprungen.
- RLS-Audit-Findings werden nur aus dem Abschnitt „Exposed tables WITHOUT repo
  policy definitions“ in `RLS_AUDIT.md` gelesen (keine Fehlgriffe auf bereits
  abgedeckte Tabellen, RPCs oder Schema-Drift-Tabellen).
- Für RLS-Findings erzeugt der Proposer konkrete SQL-Migrationen unter
  `supabase/migrations/enable_rls_<table>.sql` (RLS aktivieren, Owner-Spalte
  erkennen und Owner-Policy anlegen, sonst deny-all) statt generischer
  Python-Validierung. Der Validator lehnt gefährliches SQL (z. B. `DROP TABLE`)
  ab; Freigabe bleibt manuell.
- Kein Auto-Commit, kein Auto-Push, kein Schreibzugriff auf `.env`.
- Keine kostenpflichtigen Provider-Keys im Agenten; FreeLLM nutzt die lokal
  konfigurierten Free-Tier-Provider.

## Entscheidungen & Single Source of Truth

- **Mensch entscheidet:** Freigeben, Ablehnen und Ausführen passieren nur per
  Klick im Dashboard. Advisor und Sommelier-Chat sind strikt read-only und
  dürfen weder schreiben noch freigeben oder Zyklen starten.
- **Freigabe-Queue:** `data/swarm_approvals.json` ist die einzige Quelle für
  Freigabe-Entscheidungen; Schreibzugriffe laufen ausschließlich über
  `swarm.approvals` (Lock + atomares Schreiben). `logs/swarm/latest.json` ist
  ein abgeleitetes Read-Model; `logs/swarm/*.jsonl` sind Audit-Logs.
- **RLS-Migrationen:** Nur der Abschnitt „Exposed tables WITHOUT repo policy
  definitions“ aus `RLS_AUDIT.md` erzeugt RLS-Vorschläge. Executete/approved
  Migrationen liegen unter `supabase/migrations/enable_rls_<table>.sql`;
  Pending-Entwürfe existieren nur in der Freigabe-Queue. `RLS_AUDIT.md` ist ein
  Mess-Snapshot, die Live-Datenbank bleibt die Realität. Root-`*RLS*.sql` sind
  historisch/legacy und nicht die kanonische Migrationsquelle.
- **Stand 2026-12-30 (`domain_facts`):** Freigabe `swarm_42d7ca6d58733615`
  wurde per Dashboard als `executed` markiert und erzeugte
  `supabase/migrations/enable_rls_domain_facts.sql` (nur Repo-Datei;
  DB-Anwendung/Staging-Verifikation nicht verifiziert). Der Live-Check gegen
  `ffzmgcajavqkmhizgqzq` zeigte: direkter `anon`-REST-Zugriff auf
  `domain_facts` liefert `[]` (2733 Zeilen nur mit `service_role`), aber der
  RPC `search_domain_facts` liefert mit `anon`-Key Zeilen inklusive
  `fact_text`. Tabellen-RLS allein reicht daher nicht; RPC-Rechte/
  `SECURITY DEFINER` müssen zusätzlich geprüft und eingeschränkt werden.
  Details und offene Staging-Schritte: `RLS_AUDIT.md` („Verification Update —
  2026-12-30“).
- **Legacy-Freigaben:** `data/approval_requests.json` ist ein altes paralleles
  System und nicht an den Swarm angebunden (nicht für Swarm-Entscheidungen
  nutzen).
- **Qualität statt Templates:** Die 5 alten generischen `validation.py`-RLS-
  Vorschläge wurden mit Begründung abgelehnt; neue RLS-Vorschläge sind konkrete
  SQL-Migrationen (RLS aktivieren, Owner-Policy falls Owner-Spalte erkannt,
  sonst deny-all) und werden vom SQL-Validator geprüft.
- **Sommelier-Chat:** Master-Sommelier-Persona (herzlich, einladend, ehrlich,
  Du-Form). Seitenaktionen sind auf `goto` (Tab wechseln) und
  `select_proposal` (offenen Vorschlag im Advisor auswählen) whitelisted;
  alles andere wird serverseitig verworfen. Projektfakten stammen nur aus
  `docs/PROJECT_KNOWLEDGE.md`/`docs/PROJECT_KNOWLEDGE_EN.md` (je nach Sprache)
  + Live-Umgebungsstatus; bei Widersprüchen gilt:
  Live-Check > aktueller Code > Projektwissen > historische Markdown-Snapshots.
  Fundort des aktiven Sommeliers: Chat-Logik `swarm/sommelier_chat.py`,
  Projektwissen `swarm/project_knowledge.py` + `docs/PROJECT_KNOWLEDGE.md`/
  `docs/PROJECT_KNOWLEDGE_EN.md`,
  UI-Tab `🍷 Sommelier` in `scripts/swarm_dashboard.py`, Tests
  `tests/unit/test_sommelier_chat.py`, Betriebsdoku dieses Runbook.
- **Sicherung:** Code, Tests, Docs und ausgeführte Migrationen liegen in Git
  (Branch `ai-testing-experiment`, Remote `origin`). Runtime-Daten
  (`data/swarm_approvals.json`, `logs/swarm/`) sind absichtlich gitignored und
  nur lokal vorhanden — bei Bedarf separat sichern:
  `cp data/swarm_approvals.json data/swarm_approvals.backup.json`.
- **LaunchAgents:** Installierte Dateien in `~/Library/LaunchAgents/` müssen
  nach Änderungen aus `deploy/launchd/` kopiert und neu geladen werden.
- **Secret-Hygiene:** Keine API-Keys in Git/Logs committen. Alte Klartext-Keys
  in `FREELLM_SETUP_GUIDE.md` / `LLM_CONFIG.md` sollten rotiert werden.

## FreeLLM-Betrieb & Grenzen

FreeLLM ist ein lokaler OpenAI-kompatibler Proxy (`http://127.0.0.1:3001`), der Anfragen über
mehrere kostenlose Provider (Groq, OpenRouter, Mistral, NVIDIA NIM, Cerebras, Google,
Cloudflare, Pollinations…) fallbacks. Er ist **nicht als zuverlässige Quelle für kritische
Antworten geeignet**:

- **Ping ≠ Chat verfügbar:** `GET /api/ping` liefert 200, solange der Node.js-Prozess lebt.
  Der Chat-Endpunkt `POST /v1/chat/completions` kann 401, 402, 404, 429 oder 413 liefern,
  abhängig davon, welcher Upstream-Provider gerade erreichbar ist.
- **Bis zu 20 Fallback-Versuche pro Anfrage:** Der Proxy probiert Provider nacheinander durch.
  Das erhöht Latenz und Fehlerwahrscheinlichkeit. Lange Prompts (>25k Zeichen) erhöhen
  die 413-/Timeout-Wahrscheinlichkeit.
- **Nur ein Prozess (PID 2398):** Kein Rate-Limit durch uns selbst, aber der Proxy selbst
  bombardiert Upstream-Provider mit vielen Anfragen.
- **Log-Dateien:** `logs/freellm/launchd.out.log` und `logs/freellm/launchd.err.log` zeigen
  Transport-Fehler (Invalid IV, aborted, fetch failed) sowie Provider-API-Fehler.

**Betriebsregeln:**
- Der Sommelier-Chat hat einen **lokalen Wissens-Fallback** (`swarm/project_knowledge.py` +
  `docs/PROJECT_KNOWLEDGE.md` für DE / `docs/PROJECT_KNOWLEDGE_EN.md` für EN), der sofort
  einsetzt, wenn FreeLLM nicht antwortet. Er ist als „🔌 Offline-Modus (ohne FreeLLM)"
  bzw. „Offline mode (without FreeLLM)" gekennzeichnet; Umgebungsstatus und
  Wissenspunkte folgen der Dashboard-Sprache. Der FreeLLM-Client-Timeout liegt bei
  **45 s** (wie beim Advisor), damit die Fallback-Kette auch bei langsamen Providern
  antworten kann, bevor der Offline-Fallback greift.
- Dashboard-Status differenziert drei Zustände: „🟢 online" (Ping + Chat), „🟡 ping nur"
  (Ping OK, Chat ungewiss), „🔴 offline" (Ping fehlgeschlagen).
- Keine API-Keys oder Secret-Werte in Logs/Antworten ausgeben; nur Variablennamen nennen.
- Bei wiederholtem Chat-Fehler: FreeLLM-Logs prüfen, kurz warten, oder lokal im Offline-Modus
  weiterarbeiten.

## LLM-Routing & Modellauflösung

Der Python-Stack löst Modelle provider-bewusst auf, bevor eine Anfrage gesendet wird.
Dies verhindert zwei Fehlerklassen, die zuvor beobachtet wurden:

- **FreeLLM/OpenRouter-Modellname an Groq** → HTTP 404 (Groq kennt z. B. `qwen/qwen3-coder:free` nicht).
- **Groq-natives Modell an FreeLLM** → HTTP 400 `model_not_found` (FreeLLM pinnt Modelle exakt auf den Katalog; kein Auto-Routing bei gesetztem `model`).

### Komponenten

| Datei | Aufgabe |
|---|---|
| `src/ai/model_routing.py` | Reine, netzwerkunabhängige Funktionen: `infer_provider()`, `is_provider_compatible()`, `filter_models_for_provider()`, `resolve_model_for_provider()`. |
| `src/ai/unified_llm_client.py` | Ruft `_resolve_active_model()` nach der Provider-Entscheidung auf; FreeLLM nutzt nur katalogisierte Modelle oder `auto`; Groq versucht bei Fehler erst `agent_fallback_models`, dann FreeLLM. |
| `src/ai/agent_factory.py` | `get_client(agent_type=...)` priorisiert Kandidaten nach `config/agent_model_mapping.json` (`task_types`, `primary_model`, `fallback_models`); `accuracy`-Ranking nutzt Präfix-Matching. |
| `config/agent_model_mapping.json` | Unverändert gelesen; definiert pro Agent `primary_model`, `fallback_models`, `task_types`. |

### Ablauf (Beispiel: `developer_ai` über UnifiedLLMClient)

1. `_apply_agent_model_mapping()` liest `primary_model: qwen/qwen3-coder:free` und `fallback_models: [llama-3.3-70b-versatile, codestral-latest]`, schreibt diese in **getrennte** Attribute (nicht in `self.model`).
2. `_initialize_providers()` wählt Groq (falls erreichbar) oder FreeLLM.
3. `_resolve_active_model(provider)`:
   - **Groq:** nur Groq-kompatible Kandidaten (`llama-3.3-70b-versatile`, `openai/gpt-oss-*`, …), sonst Default `llama-3.3-70b-versatile`.
   - **FreeLLM:** nur Kandidaten aus dem FreeLLM-Katalog (`GET /v1/models`, gecachet 10 Min); sonst `auto`.
4. Die Antwort enthält zusätzlich `model_used` und `model_source` (z. B. `mapping-primary`, `mapping-fallback`, `provider-default-auto`).

### Bekannte Grenzen

- **DeepSeek** ist im FreeLLM-Proxy verfügbar (`platform: 'deepseek'`, `api.deepseek.com/v1`; über OpenRouter auch `deepseek/deepseek-v3.1:free`) und wird vom Proxy unterstützt. Das Agent-Modell-Mapping (`config/agent_model_mapping.json`) verwendet DeepSeek aber **nicht** aktiv. DeepSeek kann erst genutzt werden, wenn das Mapping um DeepSeek-Einträge ergänzt wird (aktuell out of Scope).
- Der FreeLLM-Katalog-Cache hat 10 Minuten TTL; kurzfristige Katalogänderungen können zu einem einmaligen 400 `model_not_found` führen, der automatisch mit `auto` wiederholt wird.
- `agent_factory.get_client(agent_type=...)` nutzt das Mapping nur zur **Priorisierung** bestehender Groq/Qwen-Clients; es werden keine neuen Client-Instanzen erzeugt.

## Tests & Checks

```bash
~/.cache/ci-venv312/bin/python -m pytest -q \
  tests/unit/test_sommelier_chat.py \
  tests/unit/test_swarm_rls_proposals.py \
  tests/unit/test_swarm_advisor.py \
  tests/unit/test_swarm_approvals.py \
  tests/unit/test_swarm_automation_guards.py \
  tests/unit/test_konstrukteur_safe_repair.py \
  tests/unit/test_coding_knowledge_reuse.py

venv_ai_core/bin/python -m py_compile \
  swarm/sommelier_chat.py swarm/project_knowledge.py \
  swarm/advisor.py scripts/swarm_dashboard.py

# Tool-Evolution-Lab (read-only, schreibt nur logs/lab/)
venv_ai_core/bin/python -m py_compile scripts/tool_evolution_lab.py
venv_ai_core/bin/python -m unittest tests.unit.test_tool_evolution_lab -v
venv_ai_core/bin/python scripts/tool_evolution_lab.py \
  [--candidate-cmd "/path/to/mini_worker"]
```

Der Lab-Harness integriert nichts automatisch und ändert keine
Produktionspfade; Strategie, Gates und Phasen stehen in
`docs/TOOL_EVOLUTION_TESTPLAN.md`. Report:
`logs/lab/tool_evolution_latest.json`.

## Grenzen

- „24/7“ läuft nur, solange der Mac wach ist; launchd startet nach Login/Wake neu.
- Free-Tier-Provider können rate-limiten oder ausfallen. Der Runner loggt
  Fehler und läuft beim nächsten Intervall weiter; ohne erreichbares FreeLLM
  wird die Advisory-Zusammenfassung übersprungen.
- Aktuell landen die Top-Chancen (RLS-Audit) als konkrete SQL-Migrations-
  `PROTOTYPE`-Vorschläge in der Freigabe-Queue und warten auf menschliche
  Freigabe — der Swarm beobachtet/analysiert also, ändert aber ohne Freigabe
  nichts. Vor der Freigabe prüfen: Staging-Migration, tatsächliche Owner-Spalte
  und ob Clients `anon`/`authenticated` statt `service_role` nutzen.
