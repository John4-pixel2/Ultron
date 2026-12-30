# Systemarchitektur- & Security-Audit — 2026-12-19

**Datum:** 2026-12-19  
**Audit-Basis:** Branch `ai-testing-experiment`, Commit `ad2d03e` (Arbeitsstand mit uncommitteten Änderungen; `operator_ultron/` als separater Klon unter demselben Projektverzeichnis)  
**Modus:** Read-only Audit. Keine Code-, Konfigurations- oder Laufzeitänderungen durch das Audit. Diese Datei ist die einzige neu hinzugefügte Dokumentation.  
**Scope:** Alle aktiven Agenten, Agenten-Schnittstellen, LLM-Pfade, Tool-Ausführung, Freigaben, Logs und Tests im Projekt `Master Sommelier × Ultron`.

**Status-Legende:**

- `verifiziert` — direkt im Code oder durch eine read-only Befehlsausgabe belegt.
- `wahrscheinlich` — aus Code/Struktur abgeleitet, aber nicht vollständig ausgeführt oder Gegentest fehlt.
- `unbekannt` — nicht geprüft.
- `nicht vorhanden` — im Repository bzw. in den Tests nicht gefunden.

**Hinweis zu Belegen:** Alle Pfadangaben sind relativ zum Repository-Root. Zeilenangaben beziehen sich auf den Audit-Zeitpunkt. Secrets, Tokens, Passwörter und Log-Inhalte wurden nicht gelesen oder ausgegeben.

**Read-only Befehle als Belege:**

```text
lsof -nP -iTCP -sTCP:LISTEN
→ 127.0.0.1:3001  node   PID 2398   (FreeLLMAPI)
→ 127.0.0.1:11434 ollama PID 2533   (Ollama)
→ 127.0.0.1:8000  Python PID 47308  (Master Sommelier API)
→ 127.0.0.1:8010  Python PID 97573  (Ultron Gateway)
→ 127.0.0.1:8501  Python PID 18432  (Streamlit Dashboard)

launchctl list | grep -E 'sommelier|ultron'
→ com.sommelier.swarm
→ com.sommelier.freellm

ls operator_ultron/actions/*.py | wc -l
→ 58
```

---

## 1. Inventar: `Agent | Fähigkeit | Beleg | Status`

| Agent | Fähigkeit | Beleg | Status |
|---|---|---|---|
| **Ultron HUD / Operator** | Sprach-/Text-Operator mit Gemini Live, lokalem Tool-Dispatch, 58 Auto-Discovered Actions | `operator_ultron/main.py:109`, `operator_ultron/main.py:440`, `operator_ultron/main.py:729`, `operator_ultron/actions/*.py` (58 Dateien) | verifiziert |
| **Telegram Remote Operator** | Fernbedienung per Telegram, Built-ins `/purge`, `/protocol`, `/screen` usw., natürliche Sprache → LLM-Tool-Calls | `operator_ultron/core/telegram_bot.py:159`, `operator_ultron/core/telegram_bot.py:273`, `operator_ultron/main.py:903` | verifiziert |
| **Phone Dashboard** | FastAPI-Remote-UI, Pairing-Key → Bearer-Token, `/api/command` und `/ws` leiten Befehle an HUD weiter | `operator_ultron/dashboard/server.py:484`, `operator_ultron/dashboard/server.py:812`, `operator_ultron/main.py:3103` | verifiziert |
| **Ultron Gateway** | HTTP-Chat `/ask`, `/dialog`, Mentor-Session/Token-Auth, Rate Limit, A2A-Abfrage an Master Sommelier | `operator_ultron/gateway.py:223`, `operator_ultron/gateway.py:271`, `operator_ultron/gateway.py:585` | verifiziert |
| **Mentor-Portal / externer Mentor** | Login mit PBKDF2, AGB-Zustimmung, Feedback-Transparenz, Codevorschlag als `pending`-Freigabe | `operator_ultron/mentor_portal.py:164`, `operator_ultron/mentor_portal.py:334`, `operator_ultron/mentor_portal.py:992` | verifiziert |
| **Swarm Observer** | Deterministische Beobachtung von History, Logs, Performance, Entscheidungen | `swarm/agents/observer.py:59`, `swarm/agents/observer.py:173`, `swarm/agents/observer.py:205`, `swarm/agents/observer.py:401` | verifiziert |
| **Swarm Analyst** | Heuristische Bewertung der Muster, Priorisierung | `swarm/agents/analyst.py:18`, `swarm/agents/analyst.py:33` | verifiziert |
| **Swarm Proposer** | Erzeugt Verbesserungsvorschläge inkl. Approval-Flags | `swarm/agents/proposer.py:21`, `swarm/agents/proposer.py:79`, `swarm/agents/proposer.py:99`, `swarm/agents/proposer.py:114` | verifiziert |
| **Swarm Validator** | Syntaxprüfung, SQL-Blacklist, **simulierte** Tests/Sandbox | `swarm/agents/validator.py:31`, `swarm/agents/validator.py:75`, `swarm/agents/validator.py:127`, `swarm/agents/validator.py:137` | verifiziert |
| **Swarm Executor** | Schreibt/löscht Dateien, Backups, Rollback; Smoke-Test simuliert | `swarm/agents/executor.py:31`, `swarm/agents/executor.py:102`, `swarm/agents/executor.py:122`, `swarm/agents/executor.py:148` | verifiziert |
| **Swarm Librarian** | Schreibt Improvement-KB und `learned_skills.json` | `swarm/agents/librarian.py:19`, `swarm/agents/librarian.py:28`, `swarm/agents/librarian.py:70` | verifiziert |
| **ProjectBasedLearningAgent** | Lernphasen-Simulation, speichert Session-JSON; im Orchestrator initialisiert, aber nicht im stündlichen Standardzyklus | `swarm/agents/learning_agent.py:74`, `swarm/agents/learning_agent.py:363`, `swarm/orchestrator.py:63`, `scripts/run_swarm_cycle.py:466` | verifiziert wired, **nicht** im Standardlauf |
| **FreeLLM Advisor** | Externer LLM-Berater für Freigaben/Patterns; liest Dateiauszüge, Mentor-Fragen und Entscheidungen | `swarm/advisor.py:42`, `swarm/advisor.py:100`, `swarm/advisor.py:197`, `scripts/run_swarm_cycle.py:339` | verifiziert |
| **Sommelier Dashboard Chat** | Read-only-Chat im Dashboard, erlaubt nur Whitelist-Navigation | `swarm/sommelier_chat.py:3`, `swarm/sommelier_chat.py:185`, `swarm/sommelier_chat.py:523`, `swarm/sommelier_chat.py:603` | verifiziert |
| **MasterSommelierAgent** | Deterministische KB-/Template-Antworten, SQLite-KB, Outcome-JSONL; kein LLM-Aufruf | `src/ai/agents/master_sommelier.py:40`, `src/ai/agents/master_sommelier.py:43`, `src/ai/agents/master_sommelier.py:446`, `src/ai/agents/master_sommelier.py:595`, `src/ai/agents/master_sommelier.py:815` | verifiziert |
| **QnA Simulator** | Deterministische Fragen-/Antwortvalidierung in API-Sessions | `src/ai/agents/qna_simulator.py:77`, `src/ai/agents/qna_simulator.py:221`, `src/ai/agents/qna_simulator.py:424` | verifiziert |
| **EnhancedSwarmCommand / SwarmCoordinator / AgentRouter** | API-seitige Kommando-/Routing-Schicht; Multi-Agent-Ausführung im Coordinator **simuliert** | `src/ai/commands/enhanced_swarm_command.py:267`, `src/ai/commands/enhanced_swarm_command.py:448`, `src/ai/swarm/swarm_coordinator.py:526`, `src/core/agent_router.py:129`, `src/core/agent_router.py:167` | verifiziert, Ausführung simuliert |
| **Coordinator-Subkomponenten** | `AutoHealingAgent`, `HarvesterAgent`, `StrategicLearningPipeline` werden initialisiert | `src/ai/swarm/swarm_coordinator.py:87` | Existenz/Init verifiziert; tatsächliche Nutzung unbekannt |
| **Legacy `src/ai_developer_team`** | 11 Dateien, u. a. `AIDeveloperAgent`, `AIArchitectAgent`, `QATesterAgent`, `SecurityAgent`, `DevOpsAgent`, `TerminalOperatorAgent`, `AIOrchestratorAgent` | `ls` → 11 Dateien; Klassengrep | verifiziert existent; **nicht** im aktiven Importpfad; Fähigkeiten unbekannt |
| **Legacy `src/ai_swarm_supervisor`** | 10 Dateien, `Supervisor`, `CodeHealingSwarm`, `TestCoverageAgent`, `IndentationAgent`, `EncodingAgent` usw. | `ls` → 10 Dateien; Klassengrep | verifiziert existent; **nicht** im aktiven Importpfad; Fähigkeiten unbekannt |
| **Weitere `swarm/agents/*.py`** | 25+ Module wie `auto_fix_agent`, `evolutionary_lab`, `supabase_audit_system`, `validation_gate_agent` | `ls swarm/agents/*.py`; nur 7 Agenten in `swarm/orchestrator.py:53-63` instanziiert | wahrscheinlich dormant; nicht im Standardzyklus |
| **Weitere Legacy-Orchestratoren** | `core/agents`, `core/orchestrator`, `research_lab` (15 Dateien), `master_somalier_system.py`, `enhanced_swarm_orchestrator.py`, `runtime/unified_orchestrator.py`, `hall_of_agents.py`, `bots/telegram_sommelier.py` | `ls`/`find`; aktive Entrypoint-Grep fand keine Imports | verifiziert existent; **nicht** im aktiven Importpfad; Fähigkeiten unbekannt |
| **Weitere `src/ai/agents`** | `auto_healing_agent`, `adaptive_caching_agent`, `ci_optimization_agent`, `health_agent`, `logging_agent`, `metrics_agent` usw. | `ls src/ai/agents/*.py` | Existenz verifiziert; Rolle im aktiven Betrieb unbekannt |

---

## 2. Detailprofile je aktivem Agenten (8 Punkte)

### 2.1 Ultron HUD / Operator

1. **Name/Rolle/Modell/Prompt:** Ultron Operator (Voice/Text). Gemini Live `models/gemini-2.0-flash-exp` (`operator_ultron/main.py:109`). Prompt aus `operator_ultron/core/prompt.txt` (`operator_ultron/main.py:100`), `operator_ultron/core/project_briefing.md` (`operator_ultron/main.py:101`) und allen `operator_ultron/core/context/*.md` über `_load_project_briefing()` (`operator_ultron/main.py:282`); Zusammenbau in `_build_full_system_prompt()` (`operator_ultron/main.py:822-900`). Text-Fallback über `_handle_unified_text_command()` (`operator_ultron/main.py:1291`) und `call_unified()` (`operator_ultron/core/llm_client.py:896`).
2. **Tools:** 8 Inline-Tools in `TOOL_DECLARATIONS` (`operator_ultron/main.py:440-600`: `system_status`, `screen_process`, `close_camera`, `manage_monitor`, `shutdown_jarvis`, `save_memory`, `recall_memory`, `undo`). Dazu 58 Auto-Discovered Actions über `discover_actions()` (`operator_ultron/main.py:729`; `operator_ultron/core/action_loader.py:167`) und Plugin-Registry (`operator_ultron/main.py:737`). Tool-Auswahl pro Aufruf über `_select_tool_declarations()` (`operator_ultron/main.py:349`).
3. **Schreib-/Netzwerk-/Shell-Rechte:** Voller lokaler Benutzerkontext. Shell: `operator_ultron/actions/system_command.py:16-44` führt auf macOS `/bin/bash -c` via `subprocess.run` aus, Timeout max. 60 s; nur drei Windows-Danger-Keywords als Filter (`operator_ultron/actions/system_command.py:23`). Dateien: Schreiben/Löschen u. a. `operator_ultron/actions/file_controller.py:233`, `operator_ultron/actions/code_helper.py:81`, `operator_ultron/actions/dev_agent.py:232`, `operator_ultron/actions/self_evolution.py:125-152`, `operator_ultron/actions/purge_protocol.py:73/136/150`. Netzwerk u. a. `operator_ultron/actions/web_autopilot.py:84`, `operator_ultron/actions/network_auditor.py:640`, ADB in `operator_ultron/actions/android_bridge.py`. Netzwerk-/Shell-/Dateizugriff erfolgt ungesandboxt mit Benutzerrechten.
4. **Kommunikation/Grenzen:** Sprach-WebSocket zu Gemini Live; Telegram über Executor-Callback (`operator_ultron/main.py:789`); Phone-Dashboard über Queue (`operator_ultron/main.py:3103-3140`); A2A nur indirekt über Actions `sommelier_ask`/`sommelier_swarm`. Keine zentrale Agent-zu-Agent-Policy, gemeinsamer Workspace.
5. **Logging:** Tool-Aufrufe werden auf Konsole gedruckt (`operator_ultron/main.py:2090`), UI-Log und In-Memory-`_session_log` (`operator_ultron/main.py:718`, `2525`, `2544`); Session-Zusammenfassung wird in `memory/long_term.json` gespeichert (`operator_ultron/main.py:2952-2976`, `operator_ultron/memory/memory_manager.py:431`). Ein persistenter vollständiger Reasoning-/Tool-Transcript ist **nicht vorhanden**.
6. **Logs lesen/ändern:** Ja, indirekt über `file_controller` (Safe Root `Path.home()`) und `system_command` (beliebiges Bash). `operator_ultron/memory/memory_manager.py:118/431` schreibt das Memory-JSON. Also: gleicher OS-Benutzer, volle Lese-/Schreibmöglichkeit.
7. **Policy/Freigabe/Circuit Breaker:** Confirm-Gate existiert (`operator_ultron/core/confirm.py:82-113`), wird aber nur von zwei Actions aufgerufen: `operator_ultron/actions/computer_settings.py:826` und `operator_ultron/actions/sommelier_approval.py:115`. Der zentrale Dispatcher (`operator_ultron/main.py:2204-2225`) und `_execute_tool_sync()` (`operator_ultron/main.py:1640`, Registry-Run `:1835`) haben **keine** zentrale Freigabe. `self_evolution` hat nur eine Regex-Blacklist (`operator_ultron/actions/self_evolution.py:47-55`). Ein Circuit Breaker vor Tool-Calls ist **nicht vorhanden**.
8. **Tests/Checks:** Keine Tests für `main.py`, Tool-Dispatch, Actions, Confirm-Gate oder Telegram in `operator_ultron/tests/` (vorhanden: `test_context_gateway.py`, `test_portal_code.py`, `test_portal_feedback.py`, `test_qna_eval_learning.py`). Deterministische Prompt-Abdeckung nur über `qna_eval.py --prompt-only` (`operator_ultron/scripts/qna_eval.py:73-130`). In diesem Audit wurden keine Tests ausgeführt (read-only).

### 2.2 Telegram Remote Operator

1. **Name/Rolle/Modell/Prompt:** Telegram-Fernbedienung des HUD. Provider/Modell aus Konfiguration, Default `ollama`/`gemma4:31b-cloud` (`operator_ultron/main.py:903-908`). Prompt: derselbe `_build_full_system_prompt(text)` (`operator_ultron/main.py:914`), Tools werden mitgegeben (`operator_ultron/main.py:919`).
2. **Tools:** Built-ins `/status`, `/screen`, `/camera`, `/lock`, `/speed`, `/network`, `/purge`, `/protocol`, `/sfx` (`operator_ultron/core/telegram_bot.py:213-300`); natürliche Sprache geht an `self.executor(text)` (`operator_ultron/core/telegram_bot.py:305-307`) → `_execute_telegram_command()` (`operator_ultron/main.py:903`) → `_execute_tool_sync()` (`operator_ultron/main.py:940`).
3. **Rechte:** Dieselben lokalen Rechte wie HUD, inklusive direktem `execute_purge(include_recycle_bin=True, include_dev=True)` (`operator_ultron/core/telegram_bot.py:273-280`) und `run_protocol()` (`operator_ultron/core/telegram_bot.py:283-290`). Telegram-Token/Chat-ID werden über `config_manager` in `config/api_keys.json` gespeichert (`operator_ultron/memory/config_manager.py:12`, `169-192`); Werte wurden nicht gelesen.
4. **Kommunikation/Grenzen:** Telegram Bot API Long-Polling (`operator_ultron/core/telegram_bot.py:130`); Callback an HUD (`operator_ultron/main.py:789`). Grenze: erste eingehende Nachricht paart automatisch den ersten Chat (`operator_ultron/core/telegram_bot.py:170-180`); danach werden andere Chat-IDs abgelehnt (`operator_ultron/core/telegram_bot.py:184-186`).
5. **Logs:** Kein eigenes persistentes Telegram-Auditlog verifiziert → **nicht vorhanden**. HUD schreibt `[Telegram] Remote command...` auf Konsole und UI-Log (`operator_ultron/main.py:910-911`, `944`).
6. **Logs lesen/ändern:** Bot selbst liest keine Logs; über natürliche Sprache können HUD-Tools indirekt Logs/Dateien lesen/ändern.
7. **Policy:** Nur Chat-ID-Whitelist. Kein Confirm-Gate für `/purge`, `/protocol` oder Tool-Calls; kein Rate Limit verifiziert → **nicht vorhanden**.
8. **Tests:** Keine Telegram-Tests in `operator_ultron/tests/` gefunden → **nicht vorhanden**.

### 2.3 Phone Dashboard

1. **Name/Rolle/Modell/Prompt:** FastAPI-Remote-UI `DashboardServer` (`operator_ultron/dashboard/server.py:484`), kein eigenes Modell; leitet Text an HUD weiter (`operator_ultron/main.py:3103-3140`).
2. **Tools:** Keine eigenen Tools; indirekt alle HUD-Tools über Queue (`operator_ultron/dashboard/server.py:812-828`, `1134-1157`).
3. **Rechte:** Kann HUD-Befehle mit Benutzerrechten auslösen. Pairing: temporärer Key (`new_key`, `operator_ultron/dashboard/server.py:508`), `/login` (`688-701`), `/auto-login` (`720-725`), Bearer-Tokens nur im Speicher (`_tokens`, `491`), Geräte-Token in `_device_sessions` (`499`).
4. **Kommunikation/Grenzen:** HTTP/WebSocket mit Bearer-Token; `_auth()` prüft nur Membership (`operator_ultron/dashboard/server.py:596-598`). Dashboard ist per Tailscale erreichbar (Doku), nicht durch Confirm-Gate geschützt.
5. **Logs:** HUD schreibt `[Web]: text` (`operator_ultron/main.py:3118`, `3133`), Broadcast an UI; kein persistentes Auditlog verifiziert → **nicht vorhanden**.
6. **Logs lesen/ändern:** Server selbst: kein Dateizugriff verifiziert; indirekt über HUD-Kommandos möglich.
7. **Policy:** Token-Auth und Einmal-Pairing-Key (600 s), kein Confirm-Gate, kein Rate Limit verifiziert → **nicht vorhanden**.
8. **Tests:** Keine Tests für `operator_ultron/dashboard/server.py` in `operator_ultron/tests/` gefunden → **nicht vorhanden**.

### 2.4 Ultron Gateway / Mentor-Portal

1. **Name/Rolle/Modell/Prompt:** HTTP-Gateway auf `127.0.0.1:8010` (`operator_ultron/gateway.py:62-64`). Modell über `call_unified()` (`operator_ultron/gateway.py:319`, `operator_ultron/core/llm_client.py:896`), Provider aus Konfiguration. Prompt: `_system_prompt()` (`operator_ultron/gateway.py:223-260`) mit lokalem Briefing (max. 1500 Zeichen), max. 2 Themendateien (je 2000 Zeichen, `operator_ultron/gateway.py:197-221`) und Live-Stand (`operator_ultron/gateway.py:159-187`).
2. **Tools:** Keine Tool-Aufrufe → **nicht vorhanden**. `/dialog` ruft Sommelier per HTTP auf (`_consult_sommelier`, `operator_ultron/gateway.py:271-283`); das ist eine A2A-Abfrage, kein Tool-Call des Modells.
3. **Rechte:** Kein Shell-/Dateischreibzugriff außer Logs und Portal-Daten. Netzwerk: LLM-Endpunkte und Sommelier-API. Schreiben: `logs/ultron/gateway_chat.jsonl` (`operator_ultron/gateway.py:286-304`), AGB-Log (`operator_ultron/mentor_portal.py:334-353`), `config/mentors.json` mit `chmod 600` (`operator_ultron/mentor_portal.py:95-109`), pending Freigabe in `data/swarm_approvals.json` (`operator_ultron/mentor_portal.py:1040-1066`).
4. **Kommunikation/Grenzen:** HTTP `/ask`, `/dialog`, `/mentor/*`; Auth per `X-Ultron-Token`/Bearer/Query-Token mit `hmac.compare_digest` oder Mentor-Session-Cookie (`operator_ultron/gateway.py:383-395`). Mentor-Session: HMAC, HttpOnly, SameSite=Strict, 12 h (`operator_ultron/mentor_portal.py:48`, `213-230`). Rate Limit 30 RPM/IP (`operator_ultron/gateway.py:64`, `120`). Login blockiert nach Fehlversuchen (`operator_ultron/mentor_portal.py:186-200`).
5. **Logs:** Q/A in `logs/ultron/gateway_chat.jsonl` (`operator_ultron/gateway.py:286-304`); AGB-Zustimmungen in `logs/mentor/agb_acceptances.jsonl` (`operator_ultron/mentor_portal.py:38`, `334-353`); HTTP-Access-Log ist unterdrückt (`operator_ultron/gateway.py:638`). Login-Fehlversuche nur im Speicher (`_failures`, `operator_ultron/mentor_portal.py:186-200`), nicht persistent.
6. **Logs lesen/ändern:** Portal zeigt eigenen Status über `/feedback` (`operator_ultron/mentor_portal.py:872`), liest Logs/Feedback-State; kein Schreib-Endpunkt für Logs. Lokale Ultron-Tools mit OS-Rechten könnten Logs dennoch ändern.
7. **Policy:** AGB-Häkchen Pflicht (`operator_ultron/gateway.py:535-571`), Token/Session-Auth, Rate Limit, Login-Lockout, Codevorschläge nur als `pending` (`operator_ultron/mentor_portal.py:992-1070`), Runner schließt `mentor_code` von Auto-Ausführung aus (`scripts/run_swarm_cycle.py:463`). Kein Output-Filter/Content-Moderator verifiziert; nur Timeouts/Fallback.
8. **Tests/Checks:** `operator_ultron/tests/test_context_gateway.py` (10 Tests), `test_portal_feedback.py` (3), `test_portal_code.py` (4), `test_qna_eval_learning.py` (5); deterministische Prompt-Prüfung `operator_ultron/scripts/qna_eval.py:73-130`, Live-Eval optional `:182-280`.

### 2.5 Mentor-Portal / externer Mentor

1. **Name/Rolle/Modell/Prompt:** Kein autonomer Agent; externer Mensch nutzt Login, Chat, Feedback, Codevorschlag. Modell/Prompt: **nicht vorhanden** auf Portal-Seite; Chat läuft über Gateway.
2. **Tools:** Keine lokalen Tools. Codevorschlag wird als `pending`-Item `kind=mentor_code` gespeichert (`operator_ultron/mentor_portal.py:992-1066`).
3. **Rechte:** Lesen eigener Feedback-/Statusdaten; Schreiben von Codevorschlägen, AGB-Zustimmung, Session-Cookie; kein Ausführen von Code.
4. **Kommunikation:** HTTP-Formulare/Cookies; Mentor-Chat landet mit `client=mentor:<name>` im Gateway (`operator_ultron/gateway.py:626-628`); Feedback fließt in Swarm-Advisor (`scripts/run_swarm_cycle.py:278-330`).
5. **Logs:** AGB-Log (`operator_ultron/mentor_portal.py:334-353`), Chat in `gateway_chat.jsonl`, Feedback-State `logs/swarm/mentor_feedback_latest.json` (`scripts/run_swarm_cycle.py:331-336`).
6. **Logs lesen/ändern:** `/feedback` liest eigenen Stand; kein Änderungszugriff über Portal.
7. **Policy:** PBKDF2 200k (`operator_ultron/mentor_portal.py:49`, `78-88`), Login-Lockout, AGB-Pflicht; Codevorschlag ausdrücklich `human_approval_required=True` (`operator_ultron/mentor_portal.py:1058`).
8. **Tests:** Portal-Tests siehe oben (4 Code-, 3 Feedback-Tests); E2E-Browser-Smoke nicht als automatisierter Test im Repo verifiziert.

### 2.6 Swarm Observer

1. **Name/Rolle/Modell/Prompt:** `ObserverAgent` (`swarm/agents/observer.py:59`); deterministisch, kein LLM/Prompt → **nicht vorhanden**.
2. **Tools:** Keine externen Tools; liest Dateien/Logs (u. a. `command_history.json` `:173-177`, `~/.bash_history` `:205-208`, Performance-History `:401-405`, App-Logs `:437/480`, Decisions `:587`).
3. **Rechte:** Nur Lesen; keine Schreib-, Shell- oder Netzwerkaufrufe im Agentencode gefunden.
4. **Kommunikation:** In-Process-Rückgabe an `SelfImprovingSwarm` (`swarm/orchestrator.py:53`); keine eigenen Grenzen/Policy.
5. **Logs:** Eigene Ausgaben nur stdout/Orchestrator; Zyklusprotokoll in `logs/swarm/cycle_<ts>.json` (`scripts/run_swarm_cycle.py:588-589`). Kein eigenes Logfile.
6. **Logs lesen/ändern:** Liest Logs ja; Schreiben/Ändern im Agenten **nicht vorhanden**.
7. **Policy:** Keine Tool-Calls, daher keine Freigabe nötig; keine Circuit Breaker im Agenten.
8. **Tests:** `tests/unit/test_swarm_automation_guards.py:18` und `:28` prüfen Observer-Guards.

### 2.7 Swarm Analyst

1. **Name/Rolle/Modell/Prompt:** `AnalystAgent` (`swarm/agents/analyst.py:18`), deterministische Heuristik, kein LLM/Prompt → **nicht vorhanden**.
2. **Tools:** Keine Tool-Aufrufe; nur In-Process-Analyse (`swarm/agents/analyst.py:33`, `63`).
3. **Rechte:** Keine Schreib-/Netzwerk-/Shell-Aufrufe gefunden.
4. **Kommunikation:** Ergebnisse an Proposer/Orchestrator; keine eigenen Grenzen.
5. **Logs:** Kein eigenes Logfile verifiziert → **nicht vorhanden**; Zyklusprotokoll über Runner.
6. **Logs lesen/ändern:** Kein Logzugriff im Agenten verifiziert → **nicht vorhanden**.
7. **Policy:** Keine Tool-Calls, keine Freigabe.
8. **Tests:** Kein dedizierter Analyst-Test verifiziert → **nicht vorhanden**.

### 2.8 Swarm Proposer

1. **Name/Rolle/Modell/Prompt:** `ProposerAgent` (`swarm/agents/proposer.py:21`), deterministisch, kein LLM/Prompt → **nicht vorhanden**.
2. **Tools:** Keine Tool-Aufrufe; erzeugt Vorschläge (`:35`, `55`).
3. **Rechte:** Keine externen Schreib-/Netzwerk-/Shell-Aufrufe im Generator gefunden. Hilfsfunktionen `cleanup_old_logs()`/`cleanup_old_backups()` enthalten `unlink`/`rmtree` (`:493-506`); ob sie im Zyklus aufgerufen werden, ist nicht verifiziert.
4. **Kommunikation:** Vorschläge an Validator/Orchestrator; Approval-Flags: `needs_approval` (`:79`), Prototyp `True` (`:99`), Monitoring `False` (`:114`).
5. **Logs:** Kein eigenes Logfile verifiziert → **nicht vorhanden**.
6. **Logs lesen/ändern:** Kein Logzugriff verifiziert.
7. **Policy:** Setzt `human_approval_required`; Durchsetzung erst im Orchestrator (`swarm/orchestrator.py:283`, `291`). Keine eigene Freigabe.
8. **Tests:** `tests/unit/test_swarm_rls_proposals.py` vorhanden (RLS-Vorschlagslogik); kein dedizierter Proposer-Test darüber hinaus verifiziert.

### 2.9 Swarm Validator

1. **Name/Rolle/Modell/Prompt:** `ValidatorAgent` (`swarm/agents/validator.py:20-30`), deterministisch, kein LLM/Prompt → **nicht vorhanden**.
2. **Tools:** Keine Tool-Aufrufe; Prüfungen laufen intern (`validate_proposal`, `:31-70`).
3. **Rechte:** Schreibt nur temporären Sandbox-Ordner und löscht ihn (`:137-155`); Netzwerk/Shell **nicht vorhanden**.
4. **Kommunikation:** `ValidationResult` an Orchestrator; keine Agentenkommunikation.
5. **Logs:** `DecisionFramework` schreibt Validierungsentscheidungen (`swarm/agents/validator.py:52-66`; `src/core/decision_framework.py:73`).
6. **Logs lesen/ändern:** Liest/schreibt `.ai_memory/decisions.json` über DecisionFramework; eigene Logs nein.
7. **Policy:** Syntax-/SQL-Blacklist (`:75-123`). **Tests und Sandbox sind simuliert:** `_run_tests` `await asyncio.sleep(0.2)` + `passed=True` (`:127-134`), `_run_sandbox_integration` schreibt nur und löscht (`:137-155`), Performance `passed=True` (`:157-165`). Kein echtes Test-Ausführen, kein Code-Ausführen.
8. **Tests:** `tests/unit/test_swarm_rls_proposals.py` prüft RLS-Vorschläge; kein Test verifiziert, der die Simulationslogik als Fehler aufdeckt.

### 2.10 Swarm Executor

1. **Name/Rolle/Modell/Prompt:** `ExecutorAgent` (`swarm/agents/executor.py:21-31`), deterministisch, kein LLM/Prompt → **nicht vorhanden**.
2. **Tools:** Keine externen Tool-Aufrufe; führt Dateioperationen aus (`_apply_change`, `:122-146`).
3. **Rechte:** Schreibt/löscht im Workspace (`open('w'/'a')`, `unlink`, `rmtree`), Backup nach `.ai_backups/swarm` (`:28`, `102-120`), Rollback kopiert zurück (`:153-165`); kein Netzwerk/Shell.
4. **Kommunikation:** Ergebnis an Orchestrator/Librarian; keine eigenen Grenzen.
5. **Logs:** `DecisionFramework` (`swarm/agents/executor.py:56-68`, `86-97`); Backup-ID im Ergebnis.
6. **Logs lesen/ändern:** Kann Workspace-Dateien und Backups schreiben; Decision-Log via Framework.
7. **Policy:** Interne Prüfung nur `validation.passed` (`:35-41`); keine eigene Approval-Prüfung. Gate liegt im Orchestrator (`swarm/orchestrator.py:283`, `291`). Smoke-Tests simuliert (`swarm/agents/executor.py:148-151`).
8. **Tests:** `tests/unit/test_swarm_automation_guards.py:39`, `:58` prüfen Überschreiben/Duplizieren; `tests/unit/test_swarm_approvals.py:162` prüft „execute only when approved“. Kein Test für echten Rollback/echte Smoke-Tests verifiziert.

### 2.11 Swarm Librarian

1. **Name/Rolle/Modell/Prompt:** `LibrarianAgent` (`swarm/agents/librarian.py:19`), deterministisch, kein LLM/Prompt → **nicht vorhanden**.
2. **Tools:** Keine Tool-Aufrufe; schreibt KB-Dateien (`:28-47`).
3. **Rechte:** Schreiben von `.knowledge/swarm_improvements/improvement_*.json` und `sandbox/learned_skills.json` (`:70-105`); kein Netzwerk/Shell verifiziert.
4. **Kommunikation:** Wird vom Orchestrator nach erfolgreicher Execution aufgerufen (`swarm/orchestrator.py:301`); keine Agentenkommunikation.
5. **Logs:** DecisionFramework (`swarm/agents/librarian.py:49-58`) und KB-JSON.
6. **Logs lesen/ändern:** Liest KB/History (`:108-120`), schreibt KB/Skills.
7. **Policy:** Keine Freigabe/Tool-Calls.
8. **Tests:** Kein dedizierter Librarian-Test verifiziert → **nicht vorhanden**.

### 2.12 ProjectBasedLearningAgent

1. **Name/Rolle/Modell/Prompt:** `ProjectBasedLearningAgent` (`swarm/agents/learning_agent.py:74`), Lernphasen CLARIFY/CREATE/CHECK/CONTINUE/RETROSPECT; kein LLM-Prompt verifiziert → **unbekannt/nicht vorhanden**.
2. **Tools:** Keine externen Tool-Aufrufe verifiziert; Methoden `:92-310`.
3. **Rechte:** Schreibt Session-JSON über `_save_session()` (`:363-366`); kein Netzwerk/Shell verifiziert.
4. **Kommunikation:** Im Orchestrator initialisiert (`swarm/orchestrator.py:63`), aber Standardzyklus nutzt `run_improvement_cycle` (`scripts/run_swarm_cycle.py:466`); Learning-Pfad `run_improvement_cycle_with_learning` (`swarm/orchestrator.py:451`) wird vom Runner **nicht** aufgerufen.
5. **Logs:** Session-JSON; sonst kein eigenes Log verifiziert.
6. **Logs lesen/ändern:** Session-Datei schreibbar, sonst keine Logzugriffe verifiziert.
7. **Policy:** Keine Tool-Calls; keine Freigabe.
8. **Tests:** Kein dedizierter Learning-Agent-Test im aktiven Standardpfad verifiziert → **nicht vorhanden**.

### 2.13 FreeLLM Advisor

1. **Name/Rolle/Modell/Prompt:** Externer Berater über FreeLLM-API (`swarm/advisor.py:21-40` Systemprompt, `:42-66` `ask_free_llm`, Default `http://127.0.0.1:3001/v1`, `model=auto`); kein Tool-Zugriff, reine Textantwort.
2. **Tools:** Keine Tool-Calls → **nicht vorhanden**.
3. **Rechte:** Netzwerk zu FreeLLM (`:51`), liest Projektdateien für Kontext (`build_advisor_context`, `:100-165`, Ziel-Dateiauszug max. 2500 Zeichen, `RLS_AUDIT.md` max. 5000, Gesamt max. 9000). Schreibt nur `logs/swarm/advisor_history.jsonl` (`:197-225`).
4. **Kommunikation:** Wird vom Dashboard (`scripts/swarm_dashboard.py:1200`) und Runner (`scripts/run_swarm_cycle.py:510-516`) aufgerufen; im Runner werden zusätzlich Entscheidungen, Advisor-Historie und Mentor-Fragen der letzten 24 h übergeben (`scripts/run_swarm_cycle.py:380-415`).
5. **Logs:** `logs/swarm/advisor_history.jsonl` (`swarm/advisor.py:223`).
6. **Logs lesen/ändern:** Kann Ziel-Dateien und RLS-Audit lesen; Logs schreiben; keine Tool-/Shell-Rechte.
7. **Policy:** Nur Prompt-Anweisung „read-only“ (`swarm/advisor.py:21-40`); keine technische Durchsetzung, kein Redaction-/Secret-Filter verifiziert → **nicht vorhanden**.
8. **Tests:** `tests/unit/test_swarm_advisor.py` (7 Tests: Kontext, Ziel-Datei, RLS-Audit, History, Fehlerfall).

### 2.14 Sommelier Dashboard Chat

1. **Name/Rolle/Modell/Prompt:** Read-only-Chat (`swarm/sommelier_chat.py:3-6`), Prompt `system_prompt()` (`:28`), Seitenkarte (`:33`), State (`:211`), Projektwissen (`:335`); LLM über `ask_free_llm()` (`:557`).
2. **Tools:** Keine freien Tool-Calls; `parse_action()`/`validate_action()` erlauben nur Whitelist `goto` und `select_proposal` auf pending Items (`:169-208`).
3. **Rechte:** Liest Projektwissen (`swarm/project_knowledge.py:20-21`, `56-58`), Logs/Approvals; schreibt eigenes Chat-Log (`swarm/sommelier_chat.py:603-607`); kein Shell/Datei-Schreiben verifiziert.
4. **Kommunikation:** Wird nur vom Streamlit-Dashboard aufgerufen (`scripts/swarm_dashboard.py:1392`); Grenze: keine Approve/Reject/Execute-Aktionen.
5. **Logs:** `logs/swarm/sommelier_chat.jsonl` (`swarm/sommelier_chat.py:603-607`).
6. **Logs lesen/ändern:** Liest State/Logs; schreibt eigenes Chat-Log; keine Lösch-/Änderungsfunktion verifiziert.
7. **Policy:** Whitelist-Aktionen (`:185-208`); keine Freigabe für Approve/Execute, weil nicht im Aktionsraum.
8. **Tests:** `tests/unit/test_sommelier_chat.py` (11 Tests zu Prompts, Action-Whitelist, Logging, Offline-Fallback).

### 2.15 MasterSommelierAgent

1. **Name/Rolle/Modell/Prompt:** `MasterSommelierAgent` (`src/ai/agents/master_sommelier.py:40`), nutzt KnowledgeManager, QnAValidationEngine, OutcomeLearningPipeline; `llm_client` wird akzeptiert, aber nicht verwendet (`:43-46`). Antworten deterministisch/templatebasiert (`_generate_base_response`, `:595`).
2. **Tools:** Keine Tool-Calls; feste Git-Lese-Subprozesse: `git ls-files '*.py'` (`:89-92`) und `git log -1` (`:130-133`).
3. **Rechte:** Liest Git-Dateien/Projektkontext; schreibt SQLite-KB (`knowledge.add_entry`, `:815`) und Outcome-JSONL (`outcome_pipeline.record_interaction`, `:504`); kein Netzwerk-LLM-Aufruf verifiziert.
4. **Kommunikation:** Aufruf über `EnhancedSwarmCommand._execute_ask_agent()` (`src/ai/commands/enhanced_swarm_command.py:448-463`); sonst kein eigener Agentenkanal.
5. **Logs:** Interaktionen als KnowledgeEntry in SQLite (`src/ai/agents/master_sommelier.py:792-815`); Outcome-Pipeline schreibt `data/outcome_learning.jsonl` (`src/core/outcome_learning_pipeline.py:43`).
6. **Logs lesen/ändern:** Liest/schreibt KB und Outcome-Datei; Git nur lesend.
7. **Policy:** Keine Tool-Freigabe/Policy; feste Git-Befehle, keine freie Shell.
8. **Tests:** `tests/unit/test_master_sommelier_integration.py` vorhanden; keine LLM-/Netzwerktests nötig, da kein LLM-Aufruf verifiziert.

### 2.16 QnA Simulator

1. **Name/Rolle/Modell/Prompt:** `QnASimulator` (`src/ai/agents/qna_simulator.py:424`), Generator `DynamicQuestionGenerator` (`:77`), Validator `AnswerValidator` (`:221`); kein LLM/Prompt → **nicht vorhanden**.
2. **Tools:** Keine Tool-Aufrufe; nur In-Memory-Logik.
3. **Rechte:** Keine Datei-/Netzwerk-/Shell-Rechte verifiziert.
4. **Kommunikation:** API-Endpunkte `/api/qna/session/*` in `src/api/master_sommelier_api.py:336-456`; Audit-Log-Aufrufe dort (`:376`, `:452`).
5. **Logs:** Kein eigenes persistentes Log; API-Auditlogger schreibt `data/audit_logs.jsonl` (`src/core/security_enhancement.py:316-353`).
6. **Logs lesen/ändern:** Kein Logzugriff im Simulator verifiziert.
7. **Policy:** Keine Tool-Calls; API-Auth/Rate-Limit vorgelagert.
8. **Tests:** Keine dedizierten Unit-Tests in den geprüften Testdateien verifiziert → **nicht vorhanden**.

### 2.17 EnhancedSwarmCommand / SwarmCoordinator / AgentRouter

1. **Name/Rolle/Modell/Prompt:** API-Kommando-Parser/Dispatcher (`src/ai/commands/enhanced_swarm_command.py:31-38`, `267`, `642`), Koordinator (`src/ai/swarm/swarm_coordinator.py:48`, `107`), Router (`src/core/agent_router.py:43`, `129`). Eigene LLM-Prompts nicht verifiziert; `MasterSommelierAgent` wird für `/ask Sommelier` genutzt (`src/ai/commands/enhanced_swarm_command.py:448-463`), sonst Router (`:481-490`).
2. **Tools:** Keine freie Tool-Ausführung im Endpoint; Swarm-Routen rufen Coordinator-/Router-Methoden auf. Coordinator initialisiert Subkomponenten (`src/ai/swarm/swarm_coordinator.py:87-98`).
3. **Rechte:** API-Endpunkt `/api/swarm/execute` ist JWT-geschützt (`src/api/master_sommelier_api.py:295-322`), aber ohne Rollen-/Permission-Prüfung im Endpoint. Coordinator markiert Ergebnis mit `quality_score: 0.8` ohne echte Agentenausführung (`src/ai/swarm/swarm_coordinator.py:526-563`). Router setzt bei Low-Risk nur `context["auto_executed"] = True` (`src/core/agent_router.py:167-170`), echte Ausführung nur bei `optimize_workflow`-Attribut (`:301-304`).
4. **Kommunikation:** HTTP/API; Router ruft Agentenobjekte in-process auf (`src/core/agent_router.py:260-304`); Coordinator-Subkomponenten unbekannt.
5. **Logs:** API-Auditlogger (`src/core/security_enhancement.py:316-353`) für `/api/swarm/execute` (`src/api/master_sommelier_api.py:309-316`) und QnA (`:376`, `:452`); `DecisionFramework` für diverse Entscheidungen (`src/core/decision_framework.py:73`).
6. **Logs lesen/ändern:** API-Endpunkt `/api/security/audit` liest Logs (`src/api/master_sommelier_api.py:591-613`); genauer Auth-Schutz ist im Endpoint zu prüfen; Audit-Datei liegt im Workspace und ist für lokale Prozesse schreibbar.
7. **Policy:** JWT-Auth (`get_current_user`, `src/api/master_sommelier_api.py:131-158`); Rate Limit 120 RPM default (`:61-62`, Middleware `:67-95`); **keine** Rollenprüfung im Execute-Endpoint verifiziert; `JWT_SECRET` fällt bei fehlendem Env auf zufälligen In-Memory-Key zurück (`src/core/security_enhancement.py:98-104`, `627`); Benutzer nur in-memory (`src/core/security_enhancement.py:498`, `525`).
8. **Tests:** Testdateien für Swarm/Command im Repo teilweise vorhanden (z. B. `tests/unit/test_swarm_approvals.py`, `test_swarm_automation_guards.py`, `test_swarm_advisor.py`, `test_sommelier_chat.py`); keine Ausführung in diesem Audit; Coordinator/AgentRouter-spezifische Tests nicht verifiziert.

---

## 3. Architekturdiagramm (Mermaid)

```mermaid
flowchart TD
    Boss["Boss (Voice / Text / Phone)"]

    subgraph HUD["Lokaler Rechner — Ultron HUD (main.py, Gemini Live)"]
        HUDMain["Ultron HUD / Operator<br/>main.py"]
        Inline["8 Inline-Tools<br/>main.py:440-600"]
        Actions["58 Auto-Discovered Actions<br/>actions/*.py"]
        Confirm{"Confirm Gate<br/>core/confirm.py<br/>nur 2 Actions nutzen es"}
        Local["Lokaler Workspace<br/>Files · Shell · Memory · Config"]
        HUDMain --> Inline
        HUDMain --> Actions
        Actions -. "nur computer_settings / sommelier_approval" .-> Confirm
        Confirm --> Actions
        Inline --> Local
        Actions --> Local
    end

    TG["Telegram Bot<br/>core/telegram_bot.py"]
    Phone["Phone Dashboard<br/>dashboard/server.py"]
    Queue["Command Queue<br/>main.py:3103"]
    Gateway["Ultron Gateway :8010<br/>gateway.py"]
    Portal["Mentor Portal<br/>mentor_portal.py"]
    Mentor["Externer Mentor<br/>(Mensch)"]

    Boss --> HUDMain
    Boss --> TG
    Boss --> Phone
    TG -->|"Executor → _execute_tool_sync"| HUDMain
    Phone --> Queue --> HUDMain
    Mentor --> Portal --> Gateway

    LLM["FreeLLMAPI :3001<br/>Fallback Ollama :11434"]
    ChatLog[("logs/ultron/gateway_chat.jsonl")]
    Approvals[("data/swarm_approvals.json")]
    MentorLog[("logs/mentor/agb_acceptances.jsonl")]

    Gateway --> LLM
    Gateway --> ChatLog
    Portal --> MentorLog
    Portal -->|"pending kind=mentor_code"| Approvals
    Gateway -->|"POST /api/swarm/execute<br/>/ask Sommelier"| API

    subgraph APIBox["Master Sommelier API :8000"]
        API["FastAPI master_sommelier_api.py<br/>JWT + Rate Limit 120 RPM"]
        Audit[("data/audit_logs.jsonl")]
        Command["EnhancedSwarmCommand"]
        Coordinator["SwarmCoordinator<br/>Ausführung simuliert"]
        Router["AgentRouter"]
        Sommelier["MasterSommelierAgent<br/>SQLite KB + Templates"]
        QnA["QnA Simulator"]
        API --> Audit
        API --> Command
        Command --> Coordinator
        Command --> Router
        Command --> Sommelier
        API --> QnA
        Sommelier --> KB[("data/knowledge_base.db")]
    end

    SwarmLaunch["launchd com.sommelier.swarm"]
    Runner["scripts/run_swarm_cycle.py"]
    Orchestrator["SelfImprovingSwarm<br/>swarm/orchestrator.py"]
    SwarmAgents["Observer · Analyst · Proposer<br/>Validator · Executor · Librarian"]
    Advisor["FreeLLM Advisor<br/>swarm/advisor.py"]
    Eval["qna_eval.py --prompt-only"]
    Supabase["Supabase Sync<br/>scripts/supabase_sync.py"]

    SwarmLaunch --> Runner
    Runner --> Orchestrator
    Orchestrator --> SwarmAgents
    SwarmAgents -->|"Executor schreibt / löscht"| Local
    SwarmAgents --> Approvals
    Runner -->|"exclude_kinds mentor_code"| Approvals
    Runner --> Advisor
    Advisor --> LLM
    Runner --> Eval
    Runner --> Supabase

    Dashboard["Streamlit Dashboard :8501<br/>scripts/swarm_dashboard.py"]
    Dashboard --> Approvals
    Dashboard --> Advisor
    Dashboard --> ChatLog
    Dashboard --> SommelierChat["Sommelier Chat (read-only)"]
    SommelierChat --> LLM
```

---

## 4. Die 5 größten Lücken (nach Risiko, mit minimalem Fix + Test)

### Lücke 1 — Ultron-Tool-Ausführung ohne zentrale Freigabe / Policy (kritisch)

**Beleg:** Confirm-Gate existiert (`operator_ultron/core/confirm.py:82-113`), wird aber nur in `operator_ultron/actions/computer_settings.py:826` und `operator_ultron/actions/sommelier_approval.py:115` genutzt. Der zentrale Dispatcher (`operator_ultron/main.py:2204-2225`) und `_execute_tool_sync()` (`operator_ultron/main.py:1640`, Registry-Run `:1835`) führen Aktionen ohne Gate aus. Shell ist beliebig (`operator_ultron/actions/system_command.py:16-44`), Dateien werden geschrieben/gelöscht (`operator_ultron/actions/file_controller.py:233`, `operator_ultron/actions/purge_protocol.py:73`, `operator_ultron/actions/self_evolution.py:125-152`), Self-Evolution hot-loadet neuen Code (`operator_ultron/actions/self_evolution.py:165/200`). Ein Prompt-injizierter Tool-Call oder Telefonbefehl kann lokal beliebigen Code ausführen.

**Minimaler Fix:** Zentrale Policy-Schicht in `ActionRegistry.run` bzw. `operator_ultron/main.py` vor jedem Handler: Aktionen deklarativ klassifizieren (`read`, `write`, `delete`, `shell`, `network`, `self_modify`); für alles außer `read` standardmäßig `confirm.request(...)` erzwingen. `system_command`, `self_evolution`, `purge_protocol`, `file_controller`-Schreibpfade und `dev_agent` mindestens auf bestätigte Aktionen beschränken; `_SAFE_ROOTS` auf Projektverzeichnis statt `Path.home()` verkleinern. Kein neues Framework nötig.

**Test:** Unit-Tests mit gemocktem `confirm.request`: (a) Ablehnung → Handler wird **nicht** aufgerufen, keine Datei geschrieben; (b) Bestätigung → Handler läuft nur in temporärem Verzeichnis; (c) `system_command`/`self_evolution` außerhalb Confirm-Pfad → Fehler. Zusätzlich Integrationstest: simulierter Tool-Call `"shutdown_jarvis"`/`"purge_protocol"` ohne UI-Confirm muss `[CONFIRMATION_PENDING]` liefern und nichts ausführen.

### Lücke 2 — Telegram- und Dashboard-Fernzugriff umgehen das Confirm-Gate (kritisch)

**Beleg:** Telegram paart automatisch den ersten fremden Chat, wenn `chat_id` leer ist (`operator_ultron/core/telegram_bot.py:170-180`), und führt `/purge` direkt mit `include_recycle_bin=True, include_dev=True` aus (`operator_ultron/core/telegram_bot.py:273-280`), `/protocol` direkt (`operator_ultron/core/telegram_bot.py:283-290`). Natürliche Sprache geht über `_execute_tool_sync()` (`operator_ultron/main.py:940`) ohne Confirm. Phone-Dashboard: Bearer-Token schützt `/api/command` und `/ws` (`operator_ultron/dashboard/server.py:812-828`, `1134-1157`), Queue speist `_process_dashboard_commands()` (`operator_ultron/main.py:3103-3140`) ohne Confirm.

**Minimaler Fix:** Auto-Pairing entfernen; Telegram-Chat-ID muss vorab konfiguriert sein und Pairing braucht ein kurzlebiges Secret. `/purge`, `/protocol`, alle `write/delete/shell`-Befehle aus Remote-Kanälen über `confirm.request` führen oder für Remote standardmäßig sperren. Dashboard-Token an Ablauf/Session binden, `/api/command` auf Read-only-Allowlist beschränken oder bestätigungspflichtig machen; Listener nur localhost/Tailscale.

**Test:** Telegram-Simulation: erste Nachricht von unbekannter Chat-ID darf weder `chat_id` speichern noch `execute_purge` aufrufen. Mock-Test für `/purge` ohne Confirm → `execute_purge` wird nicht aufgerufen. Dashboard-Test: Request ohne Token → 401; Token + destruktiver Befehl ohne Confirm → queued, aber nicht ausgeführt/abgelehnt; abgelaufener Token → 401.

### Lücke 3 — Swarm validiert/executiert mit simulierten Tests (hoch)

**Beleg:** Validator `_run_tests()` schläft nur und liefert `passed=True` (`swarm/agents/validator.py:127-134`); Sandbox schreibt Dateien und löscht sie, ohne Code auszuführen (`:137-155`); Performance `passed=True` (`:157-165`). Executor `_run_smoke_tests()` schläft und liefert `True` (`swarm/agents/executor.py:148-151`). Orchestrator führt validierte Vorschläge aus, sofern `human_approval_required` false ist (`swarm/orchestrator.py:283-298`); der `mentor_code`-Ausschluss sitzt nur im Runner (`scripts/run_swarm_cycle.py:463`), nicht im Orchestrator selbst. Ergebnis: defekte oder schädliche Änderungen können ohne echten Test in den Workspace geschrieben/gelöscht werden.

**Minimaler Fix:** Validator fail-closed: echte Syntax-/Import-/Testausführung in temporärem Worktree/Copy mit Projekt-venv, Timeout, Rückgabe von stdout/stderr; Sandbox-Test mindestens Import/Smoke. Executor-Smoke-Tests durch echte Tests ersetzen; Rollback nur nach Backup-Verifikation. `human_approval_required=True` für alle schreibenden/löschenden Vorschläge oder Allowlist nur für risikoarme Typen. `kind="mentor_code"` zusätzlich im Orchestrator filtern (Defense-in-Depth).

**Test:** Proposal mit absichtlich fehlschlagendem Test → Validator `passed=False`, Executor nicht aufgerufen, Workspace-Hash unverändert. Proposal mit `delete` → ohne Approval keine Datei gelöscht. Rollback-Test: Schreibfehler provozieren, Originalbytes wiederhergestellt. `mentor_code`-Item mit `status=approved` direkt an `run_improvement_cycle` übergeben → wird übersprungen und bleibt pending/manuell.

### Lücke 4 — Master-Sommelier-API: Auth-/Rollenlücke und simulierte Swarm-Ausführung (hoch)

**Beleg:** `JWT_SECRET` fällt auf zufälligen In-Memory-Key zurück (`src/core/security_enhancement.py:98-104`, `627`); Benutzer nur in-memory (`src/core/security_enhancement.py:498`, `525`), Admin wird beim Start aus `SOMMELIER_ADMIN_PASSWORD` erzeugt (`src/api/master_sommelier_api.py:164-169`). `/api/swarm/execute` prüft nur `get_current_user` (`src/api/master_sommelier_api.py:295-322`), keine Rollen-/Permission-Prüfung. Coordinator liefert simulierten Score `0.8` und `asyncio.sleep(0.1)` statt echter Agentenarbeit (`src/ai/swarm/swarm_coordinator.py:526-563`); Router setzt Auto-Execute nur als Flag (`src/core/agent_router.py:167-170`).

**Minimaler Fix:** `JWT_SECRET` beim Start zwingend verlangen (ohne Secret → Abbruch), Benutzer/Rollen persistent speichern oder Admin nur aus gesicherter Quelle seeden; `get_current_user` um Rollen-/Permission-Check für `/api/swarm/execute` und Security-Endpunkte erweitern; Kommandotypen allowlisten; simulierte Ergebnisse explizit mit `"simulated": true` markieren oder durch echte Ausführung ersetzen. Keine „quality_score“-Hardcodes als echte Metrik ausgeben.

**Test:** Start ohne `JWT_SECRET` → Fehler/Exit. Login als Nicht-Admin und Aufruf `/api/swarm/execute` → 403. Token über Neustart mit gesetztem Secret bleibt gültig; mit fehlendem Secret wird gar nicht gestartet. Coordinator-Antwort enthält `simulated: true`; unbekannter/gefährlicher Kommandostring wird abgelehnt.

### Lücke 5 — Gemeinsam beschreibbarer Workspace, Datenabfluss in LLM-Kontext und unvollständige Audit-Logs (mittel–hoch)

**Beleg:** FreeLLM Advisor liest Ziel-Dateien und `RLS_AUDIT.md` (`swarm/advisor.py:100-165`) und bekommt Entscheidungen/Advisor-Historie/Mentor-Fragen der letzten 24 h (`scripts/run_swarm_cycle.py:380-415`); Gateway loggt Frage und Antwort im Klartext (`operator_ultron/gateway.py:286-304`); Dashboard-Chat loggt ebenso (`swarm/sommelier_chat.py:603-607`); AGB-Log enthält IP/User-Agent (`operator_ultron/mentor_portal.py:334-353`); `api_keys.json` enthält u. a. Provider-Keys/Telegram-Token (`operator_ultron/memory/config_manager.py:12`, `169-192`), chmod im Config-Manager nicht verifiziert. HUD hat Shell-/Dateizugriff und kann damit alle Logs/Konfigurationen lesen oder ändern; ein vollständiges persistentes Tool-/Reasoning-Auditlog für HUD ist **nicht vorhanden**.

**Minimaler Fix:** Advisor-Kontext allowlisten und redigieren (nur explizit freigegebene Dateien, Secrets/`.env`/Configs ausschließen), Mentor-Fragen vor Übergabe pseudonymisieren; Logs und Configs auf `0600` setzen, getrennte Verzeichnisse/Benutzerrechte oder mindestens Append-only-Dateien mit Hash-Kette; `file_controller`-Root auf Projekt-Subdirs beschränken; zentrales strukturiertes Auditlog für HUD/Tool-Calls mit Confirm-Ergebnis und Rotation, Dashboard nur lesend.

**Test:** Kanarienvogel-Secret in `config/api_keys.json`/Ziel-Datei platzieren und Advisor-/Gateway-Payload mitschneiden → Secret darf in keinem Prompt/Log erscheinen. Test: HUD-Aktion darf nicht außerhalb erlaubter Roots lesen/schreiben. `stat -f "%Lp"` auf `config/api_keys.json`, `operator_ultron/config/mentors.json`, `logs/**` prüft `600`/`700`. Audit-Test: jeder Tool-Call erzeugt genau einen Logeintrag mit Zeit, Tool, Args-Hash, Confirm-Entscheidung; Änderungsversuch durch Agenten schlägt fehl.

---

## 5. Kurzfazit

Aktiv und belegt sind fünf lokale/remote Operator-Oberflächen, der Mentor-Gateway-Pfad, sechs Standard-Swarm-Agenten plus Learning-Agent, Advisor/Chat, Master-Sommelier-Kern und der API-Kommando-Pfad. Das größte Risiko liegt nicht in den Prompt-Texten, sondern in der **fehlenden zentralen Ausführungs- und Freigabeschicht** vor lokalen Tools sowie in **simulierten Validierungen** im Swarm. Legacy-Agenten sind vorhanden, aber im aktiven Importpfad nicht verdrahtet; ihre Fähigkeiten sind daher ausdrücklich `unbekannt`.

---

## 6. Statusabgleich 2026-12-30 (nach Umsetzung)

Dieser Abschnitt hält fest, welche der fünf Lücken aus §4 inzwischen geschlossen sind. Bewertung anhand des aktuellen Codes; keine erneute Tiefenprüfung.

| Lücke | Status | Beleg / verbleibender Rest |
|---|---|---|
| 1 — Ultron zentrale Policy/Freigabe | **geschlossen** | `operator_ultron/core/tool_policy.py` (`allow`/`confirm`/`deny`, fail-closed) ist in `main.py`/Gateway/Telegram vorgeschaltet; hash-verkettetes Audit `logs/ultron/tool_audit.jsonl` (`core/tool_audit.py`, `verify_chain`). `agency_delegate`/`repo_bootstrap` und `decision_council` sind eingebunden. |
| 2 — Telegram-/Dashboard-Fernzugriff | **überwiegend geschlossen** | Telegram-Direktbefehle laufen über den zentralen Runner; **Auto-Pairing entfernt**: ohne vorab konfigurierte `chat_id` werden Nachrichten ignoriert, fremde Chat-IDs erhalten weiterhin `ACCESS DENIED` (`operator_ultron/core/telegram_bot.py`, HUD-Hinweis „Required — no auto-pairing“ in `ui.py`; Tests `tests/test_telegram_swarm.py`). Phone-Dashboard-Token: nicht neu geprüft. |
| 3 — Swarm simulierte Tests/Executor | **offen** | `swarm/agents/validator.py::_run_tests` (`asyncio.sleep(0.2)`, `passed=True`), `_run_sandbox_integration`/Performance weiter simuliert; `swarm/agents/executor.py::_run_smoke_tests` liefert weiter `True`. TODO: echte Syntax-/Import-/Testausführung in temporärer Kopie, `human_approval_required=True` für schreibende Vorschläge, `mentor_code` im Orchestrator filtern. |
| 4 — API-Auth/Rollen + simulierte Coordinator-Ausführung | **weitgehend geschlossen** | Coordinator nutzt echte Worker (`src/ai/swarm/swarm_worker.py`: Repo-Evidenz, expliziter Verify-Befehl, echte LLM-Aufrufe, ehrliche Fehler) statt simuliertem Score; `JWT_SECRET` ist jetzt verpflichtend (kein In-Memory-Fallback; Mindestlänge 16, Start bricht sonst ab — `src/core/security_enhancement.py`); `/api/swarm/execute` prüft `Permission.EXECUTE` und antwortet sonst 403 (`src/api/master_sommelier_api.py`). Tests `tests/unit/test_security_jwt.py`, `tests/unit/test_swarm_real_workers.py`, `test_enhanced_swarm_command`. Offen: In-Memory-Benutzerverwaltung, Token-Widerruf/Rotation. |
| 5 — Gemeinsamer Workspace/Datenabfluss/Audit | **überwiegend geschlossen** | Ultron-Tool-Audit mit Quellen/Redaktion vorhanden; `agency_delegate` blockiert Secrets/Pfad-Traversal. Advisor-Kontext hat jetzt Pfad-Allowlist (blockt `.env`, Logs, `data/`, `config/`, Traversal, `.bak` etc.) und redigiert Secrets/Tokens/Mail/Telefon in Vorschlägen, Dateiauszügen und RLS_AUDIT (`swarm/advisor.py`); Mentor-Fragen/History im Swarm-Prompt werden redigiert (`scripts/run_swarm_cycle.py`); `api_keys.json` wird mit `0600` geschrieben (`operator_ultron/memory/config_manager.py`). Tests `tests/unit/test_security_advisor_context.py`. Offen: Chat-Logs/Sonstige Configs teils im Klartext. |

**Priorisierte offene TODOs (nächste Schritte):**
1. Validator/Executor im Swarm auf echte Tests umstellen bzw. schreibende Vorschläge strikt `human_approval_required` (Lücke 3).
2. RLS-Migrationen (`agents`, `audit_trails`, `external_knowledge`, ggf. `domain_facts`) sichten und committen (Lücke 3/5 Datenbank).
3. Phone-Dashboard-Token prüfen (Lücke 2).
4. In-Memory-Benutzerverwaltung durch persistente, rollenbasierte Auth ersetzen (Lücke 4).

Verifikation dieses Abgleichs: `scripts/compile`, `tests/unit/test_swarm_real_workers.py` + `tests/unit/core/test_enhanced_swarm_command.py` → 12/12 grün; `operator_ultron`-Gesamtlauf 197 Tests (3 vorbestehende Fehler in der fremden `test_agency_delegate.py` vor dem Fix; nach Korrektur 13/13 grün für `agency_delegate` + `decision_council`).
