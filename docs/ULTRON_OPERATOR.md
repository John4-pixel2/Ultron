# Ultron Operator & Mentor-Betrieb

Stand: 2026-12-29. Kurzreferenz für Betrieb, Sprache, Freigaben und Mentor-Zugang.

## Komponenten & Ports

| Komponente | Ort | Port |
|---|---|---|
| Ultron HUD (Sprache/Tools) | `operator_ultron/main.py` | – |
| Ultron Gateway (Web/Mentor) | `operator_ultron/gateway.py` | 8010 |
| Master Sommelier API | `src/api/master_sommelier_api.py` | 8000 |
| Swarm-Control-Center (Streamlit) | `scripts/swarm_dashboard.py` | 8501 |
| FreeLLMAPI-Pool | `freellmapi/server` | 3001 |
| Ollama (lokaler Fallback) | – | 11434 |

24/7 intern (nur solange der Mac läuft): launchd `com.sommelier.gateway` (Gateway/Mentor-Portal :8010), `com.sommelier.swarm` (stündlich, `scripts/run_swarm_cycle.py`) und `com.sommelier.freellm`.

## Start / Neustart

- **Ultron HUD**: `cd operator_ultron && ./restart.sh` (Log: `/tmp/ultron.log`). Neustart nötig, wenn neue Tools/Prompt-Regeln geladen werden sollen; `core/project_briefing.md` wird pro Anfrage neu gelesen.
- **Gateway (Dauerbetrieb)**: launchd `com.sommelier.gateway`, Template `operator_ultron/deploy/com.sommelier.gateway.plist`, installiert unter `~/Library/LaunchAgents/com.sommelier.gateway.plist`; Logs `logs/ultron/gateway_launchd.out.log` und `.err.log`.
  - **Status prüfen**: `curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8010/health` (erwartet `200`).
  - **Neustart**: `launchctl kickstart -k gui/$(id -u)/com.sommelier.gateway` (danach Health prüfen).
  - **Manuell (nur ohne launchd)**: `cd operator_ultron && nohup .venv/bin/python gateway.py > /tmp/ultron_gateway.log 2>&1 &`; beenden mit `lsof -ti tcp:8010 | xargs kill`, danach `lsof -ti tcp:8010 || echo "Port 8010 frei"`.
  - **Hinweis**: Das Präfix lautet `cd` (nicht `d`); `d operator_ultron` liefert `zsh: command not found: d`. Für den vollen Pfad: `cd ~/PycharmProjects/PythonProject10/operator_ultron`. Nach Codeänderungen an Gateway/Portal den alten Prozess beenden und neu starten, sonst läuft die alte Seite ohne neue Legende weiter. `nohup … &` gibt sofort die Shell zurück; Ausgaben stehen in `/tmp/ultron_gateway.log` (`tail -f /tmp/ultron_gateway.log`).
  - **Dienst-Check**: `for p in 8000 8010 8501 3001 11434; do lsof -nP -iTCP:$p -sTCP:LISTEN >/dev/null && echo "$p up" || echo "$p DOWN"; done`; API-Health: `curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8000/health`.
- **Master Sommelier API**: `cd <project> && nohup /opt/homebrew/Cellar/python@3.14/3.14.3_1/bin/python3.14 -c "import sys; sys.path.insert(0,'.'); import uvicorn; from src.api.master_sommelier_api import app; uvicorn.run(app, host='127.0.0.1', port=8000, log_level='warning')" >> /tmp/sommelier_api.log 2>&1 &`
- **Dashboard**: `venv_ai_core/bin/streamlit run scripts/swarm_dashboard.py --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false`

## Auth & Sicherheit

- **API-Login**: Nutzer `admin`, Passwort aus `.env` → `SOMMELIER_ADMIN_PASSWORD` (PBKDF2-Hash im Speicher, kein Demo-Login mehr). Fehlt die Env, wird der Login mit Zufallspasswort deaktiviert (Warning im Log). JWT signiert mit `JWT_SECRET` (`.env`).
- **CORS**: Allowlist statt `*`, aus `.env` → `CORS_ORIGINS` (aktuell `http://localhost:3000,http://localhost:8501,http://localhost:8000`), Fallback nur lokale Origins.
- **Ultron-Backends**: `core/backends.py` liest das API-Passwort aus `.env` (`SOMMELIER_ADMIN_PASSWORD`); in `config/backends.json` steht kein Passwort mehr.
- **Gateway-Token**: `POST /ask` und `/dialog` brauchen `X-Ultron-Token` (oder `Authorization: Bearer …` / `?token=`), sonst `401`. Token liegt in `operator_ultron/config/gateway_token` (chmod 600, gitignored) oder Env `ULTRON_GATEWAY_TOKEN`. Chat-Seite hat ein Token-Feld; `GET /` und `/health` bleiben offen.

## Tool-Policy, Confirm-Gate & Audit

- **Zentraler Gate**: Jeder Ultron-Tool-Call (HUD, Live, Dashboard, Telegram) läuft über `operator_ultron/core/tool_policy.py` mit drei Stufen: `allow` (vertrauenswürdige/read-only Tools), `confirm` (sensibel/unbekannt → HUD-Bestätigung über `core/confirm.py`) und `deny` (katastrophale Shell-Muster wie `rm -rf /`, Home-Löschung, Forkbomb, `mkfs`, Raw-Disk-`dd`, `format c:`).
- **Fail-closed**: Unbekannte Tools/Plugins brauchen Bestätigung; `computer_settings` und `sommelier_approval` sind self-gated (keine Doppelabfrage). Telegram-Direktbefehle `/lock`, `/purge`, `/protocol` laufen ebenfalls über den zentralen Runner.
- **Audit**: Jede Entscheidung und Ausführung landet mit `kind="policy"` bzw. `kind="action"` in der hash-verketteten `logs/ultron/tool_audit.jsonl` (`core/tool_audit.py`, inkl. Quelle und redigierten Parametern); `verify_chain` prüft Manipulationen. Der Gate ist eine Laufzeit-Policy, kein OS-Sandbox-Ersatz; die AI-Lab-/Sandbox-Helfer (`src/ai/sandbox_testing_system.py`, `swarm/agents/evolutionary_lab.py`) sind nur Test-/Evaluationshilfen.
- **Developer Agency (`agency_delegate`)**: `mode=analyze` (read-only, `allow`) lässt bis zu 5 Rollen (architect, backend_dev, frontend_dev, tester, security, devops, healer, analyst, optimizer, terminal_operator, ide_integrator) parallel per LLM mit optionalem Repo-Kontext arbeiten. `mode=execute` ist `confirm`-gated (HUD zeigt Repo, Aufgabe, Verify-Befehl), schreibt nur vollständige Dateien innerhalb eines expliziten `repo_path`, blockiert Secrets (`api_keys.json`, `gateway_token`, `mentors.json`, `.env`, Logs, `.git`, venvs, `node_modules`, Pfad-Traversal), prüft Python-Syntax, führt einen expliziten argv-basierten `verify_command` aus und repariert bei Fehlschlag bis zu 2× aus echter Fehlerausgabe. Tests: `operator_ultron/tests/test_agency_delegate.py`.
- **Swarm-Coordinator (echte Worker)**: `src/ai/swarm/swarm_coordinator.py` führt die vier Swarm-Aufgaben (learning, technical, validation, integration) parallel über `src/ai/swarm/swarm_worker.py` aus: echte Repo-Prüfung (nicht-sensitive Dateien, Secret-Filter), optionaler expliziter `verify_command` ohne Shell, echter LLM-Aufruf (FreeLLMAPI → Ollama-Fallback, keine Simulation) und strukturiertes JSON. Fehlt der LLM-Pfad, meldet der Worker `success=false` mit echtem Fehler; Qualität/Insights stammen aus Worker-Konfidenz und Evidenz statt fester 0.8-Werte, und `EnhancedSwarmCommand` gibt bei Fehlschlag eine ehrliche Fehlermeldung zurück. Tests: `tests/unit/test_swarm_real_workers.py`.
- **Tests**: `cd operator_ultron && .venv/bin/python -m unittest discover -s tests -p "test_*.py" -v` (Policy-, Audit-, Interrupt-, Portal- und Gateway-Tests).

## Projekt-Bibliothek, Agent-Loop & Links (Ultron)

- **Projekt-Bibliothek**: `operator_ultron/core/project_library.json` (kuratierter Katalog: Mentor-Portal/Gateway :8010 inkl. Tailscale, Swarm-Dashboard :8501, API :8000, FreeLLM :3001, Ollama :11434 (`/api/tags`), Ultron-HUD, Weinregal-JSON, Legacy-Dashboards :8502–:8504, Projektwissen, QnA-Eval, Swarm-Zyklus, GitHub-Repos). Action `actions/project_library.py` ist per `core/action_loader.py` automatisch geladen; `core/tool_policy.py` erlaubt `search`/`list`/`locate`/`open` (unbekannte Aktionen → Confirm). Das Swarm-Dashboard zeigt den Katalog read-only unter „🗂️ Dienste & Ports“ (Status-Probe + Öffnen-Buttons).
  - `search`/`list`: deterministische Keyword-Suche bzw. Gesamtliste mit URL, Skripten, venv, Startbefehl.
  - `open`: öffnet katalogisierte `http(s)`-URLs über `actions/browser_control.py::_open_native` (eigenes Browserprofil); optional `target` (z. B. `local`, `chat`, `tailscale`, `health`); Einträge ohne URL liefern einen klaren Fehler.
  - `locate`: scannt die Projektwurzel bis Tiefe 4 nach `pyvenv.cfg` (venvs inkl. Python-Interpreter) und löst Skriptpfade/venvs der Einträge zu absoluten Pfaden + Existenzstatus auf; optional `path`/`query`.
  - Test: `operator_ultron/tests/test_project_library.py`; Doku für den Sommelier: `docs/PROJECT_KNOWLEDGE.md` §8.
- **Agent-Loop (M1)**: `main.py::_handle_unified_text_command` führt Tool-Calls iterativ (max. 6 Runden) mit kompaktierten Beobachtungen aus; `core/agent_memory.py` persistiert `AgentRun` (`logs/agent_runs/<id>.json`, Voll-Logs `>1200` Zeichen unter `<id>_logs/`), extrahiert Fehlersignale und redigiert Secrets; `Playbook` (`logs/agent_playbook.json`) cacht verifizierte Install-/Test-/Startbefehle. `actions/repo_bootstrap.py` (immer HUD-Confirm) klont lokale/Remote-Repos, erkennt Stack, Install/Test/Healthcheck; bei `[CONFIRMATION_PENDING]` hält der Loop an und fragt über das HUD-Confirm-Gate.
- **Delegation (agency_delegate)**: Für konkrete Entwicklungsaufgaben im Agent-Loop: `action=analyze` (read-only Rollen-Review mit optionalem `repo_path`/`files`) → nach Boss-Freigabe `mode=execute` mit `role`, `repo_path`, `files` und `verify_command` (HUD-Confirm, echte Dateiänderung + Syntax-/Verify-Prüfung + optionaler Heiler-Retry); Ergebnis nennt nur echte geänderte Dateien und Verifikations-Exitcode.
- **Timer (P0)**: `core/timer_manager.py`/`core/timer_flow.py`/`core/time_parse.py` mit stabilen IDs, Persistenz (`logs/ultron/timers.json`), Scheduler-Callbacks und deterministischem `quick_timer` (keine stille Default-Zeit; `due_at`/`duration_seconds` nötig).
- **Links**: HTTPS-URLs werden im HUD (`ui.py`, `LogWidget` als `QTextBrowser`) und in Gateway/Mentor-Portal-Chats (`gateway.py`, `mentor_portal.py`) anklickbar; TTS liest URLs nicht vor (`main.py::_play_tts`); `core/prompt.txt` verlangt verifizierte Projekt-URLs.
- **Tests**: `QT_QPA_PLATFORM=offscreen cd operator_ultron && .venv/bin/python -m unittest discover -s tests -p "test_*.py"` (Stand 2026-12-28: 145 Tests grün, inkl. `test_timers.py`, `test_agent_m1.py`, `test_links.py`, `test_project_library.py`).

## Supabase (Backup-Spiegel, Push-only)

- **Sync**: `venv_ai_core/bin/python scripts/supabase_sync.py [--dry-run] [--only approvals,chats,knowledge]`. Idempotent (deterministische UUIDv5, Upsert). Schreibt per `service_role` (`SUPABASE_URL`/`SUPABASE_KEY` in `.env`):
  - `data/swarm_approvals.json` → `agent_activities` (`agent_type=sommelier_approval`)
  - `logs/swarm/sommelier_chat.jsonl` + `logs/ultron/gateway_chat.jsonl` → `agent_activities` (`agent_type=mentor_chat`)
  - `data/knowledge_base.db` (`knowledge`) → `knowledge_base`
- Im stündlichen Swarm-Lauf verankert (`scripts/run_swarm_cycle.py`, Ergebnis `supabase_sync` in `logs/swarm/latest.json`); State in `data/supabase_sync_state.json`.
- **Einbahnstraße**: Nichts liest aus Supabase zurück; Supabase hostet keinen Agenten (der Supabase-Dashboard-Assistent ist nur SQL/Admin-Helfer).
- **RLS-Stand (2026-12-19)**: RLS auf allen public-Tabellen aktiv. `anon` hat keine Tabellenrechte auf `agent_activities`, `knowledge_base`, `feedback`, `analytics_events`, `interactions`; `TRUNCATE` projektweit entzogen. Policies: `agent_activities` nur `authenticated` mit `user_id = auth.uid()`; `feedback`/`analytics_events`/`interactions` auf `authenticated` + `auth.uid()` umgestellt; `knowledge_base` mit `auth.role()`/Entwickler-Admin. Kein DDL aus Skripten (kein Management-Token) — Schema-Änderungen laufen über den Supabase-Dashboard-Agenten.

## Sprache (Deutsch / Russisch)

- **STT**: `stt_engine: "google"` in `operator_ultron/config/api_keys.json` nutzt Google Web Speech (`speech_recognition.recognize_google`, kein API-Key, inoffiziell, Internet nötig, kurze Äußerungen; Audio geht an Google) — Whisper wird dabei gar nicht geladen. Google erkennt die Sprache nicht automatisch: `stt_language: auto` wird auf `de-DE` abgebildet, `en` → `en-US`, `ru` → `ru-RU` (oder direkt ein Locale wie `fr-FR`). Für lokale Erkennung auf `"whisper"` stellen: faster-whisper `base` (CPU int8, lazy + Idle-Unload), `stt_language: auto` erkennt Deutsch, Russisch, Englisch automatisch.
- **Mikrofon-Gate vor STT** (`operator_ultron/core/audio_gate.py`, `webrtcvad-wheels`): Ein-Pol-Hochpass (~100 Hz) gegen DC/Rumpeln/Lüfterbrummen plus WebRTC-VAD (30-ms-Frames). Der STT-Worker startet eine Aufnahme nur noch, wenn RMS-Schwelle **und** VAD „Voice“ melden; Tastatur, Klicks und Rauschen lösen keine sinnlosen Google-Transkriptionen mehr aus. Fehlt `webrtcvad`, fällt das Gate offen auf RMS-only zurück. Env-Schalter: `ULTRON_STT_VAD=0` (VAD aus), `ULTRON_STT_HIGHPASS=0` (Hochpass aus), `ULTRON_STT_VAD_AGGR=0..3` (Default 2). Log beim Start: `[Ultron STT] Noise gate: VAD=on (aggr=2), highpass=on`.
- **Ehrlichkeits-Regel für Selbstfragen** (`main.py::_self_capability_context`): Fragen wie „Hast du Self-Healing-Fähigkeiten?“ werden nur mit den echten, gerade verfügbaren Tool-/Action-Namen und dem Projekt-Briefing beantwortet; Film-/Comic-Lore („Echo System“ etc.) ist ausdrücklich verboten. Bei erkannten Selbstfragen werden die realen Tool-Namen in den Prompt aufgenommen; fehlt eine Fähigkeit, sagt Ultron klar, dass sie nicht eingebaut ist.
- **HUD-Watchdog** (`operator_ultron/watchdog.sh`, LaunchAgent `com.ultron.watchdog`, Template `operator_ultron/deploy/com.ultron.watchdog.plist`): launchd prüft alle 60 s, ob `Python -u main.py` läuft, und startet das HUD bei Crash über `restart.sh` neu (`/private/tmp/ultron_watchdog.log`). Bewusstes Schließen/Shutdown setzt `.watchdog_graceful` (`main.py`), damit der Watchdog keinen absichtlich beendeten HUD wiederbelebt; ein manueller Start entfernt den Marker. Installation: Plist nach `~/Library/LaunchAgents/` kopieren, `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.ultron.watchdog.plist`.
- **LLM**: Prompt-Regel „Antworte in der Sprache der letzten Boss-Nachricht“ → Deutsch/Russisch/Englisch.
- **TTS**: EdgeTTS mit Sprach-Routing in `operator_ultron/core/tts.py` (`resolve_voice_for_text`): Deutsch → `de-DE-ConradNeural`, Russisch → `ru-RU-DmitryNeural`, Hindi → `hi-IN-MadhurNeural`; bei weiblicher Standardstimme `Katja`/`Svetlana`/`Swara`. Der MCU-Voice-Warp bleibt aktiv.

## Speicher- & CPU-Optimierung (Ultron)

- **Lazy Action-Imports** (`operator_ultron/core/lazy.py`: `lazy_module`, `module_available`): Schwere optionale Bibliotheken der Actions (`cv2`, `playwright`, `requests`, `dns`, `bs4`, `pyautogui`, `pygetwindow`, `send2trash`, `pytesseract`, `youtube_transcript_api`, `bleak`, `mss`, `pyperclip`) werden erst beim ersten Zugriff geladen, nicht mehr bei der Action-Discovery. Modul-Level-Zuweisungen (z. B. `pyautogui.FAILSAFE = True`) werden vorgemerkt und nach dem Import nachgeholt. Auch `google.genai`/`google.genai.types` (in `main.py`) und `requests` in `core/backends.py`, `core/llm_client.py`, `core/telegram_bot.py` sind lazy.
- **pynvml nur außerhalb macOS**: `ui.py` und `actions/system_monitor.py` überspringen auf macOS (`platform.system() == "Darwin"`) den pynvml-Import und NVML-Dylib-Probes (kein Deprecation-Warning, GPU bleibt `N/A`).
- **Whisper nur bei Bedarf** (nur bei `stt_engine: "whisper"`): `_unified_audio_stt_worker` in `main.py` lädt faster-whisper nicht mehr beim HUD-Start, sondern erst bei der ersten abgeschlossenen Äußerung. Nach `ULTRON_STT_IDLE_UNLOAD_SEC` Sekunden ohne Transkription (Default `300`, Env-Variable) wird das Modell freigegeben und per `gc.collect()` entladen; die nächste Äußerung lädt es erneut. Bei `stt_engine: "google"` oder Ladefehler übernimmt der Google-STT-Fallback (`recognize_google`).
- **HUD-Drosselung** (`ui.py`, `HudCanvas`): Idle ~15 FPS (Timer 33 ms, jedes 2. Frame), aktiv (Sprechen/Audio/Denken) ~30 FPS (Timer 16 ms). Ist das Fenster versteckt/minimiert (`_on_screen()`), wird weder animiert noch neu gezeichnet; der Timer pollt nur alle 250 ms, bis das Fenster zurückkommt.
- **LLM-Payload & FreeLLMAPI-Pool**: FreeLLMAPI routet `openai/gpt-oss-*` über Groq (Free-Tier 8k TPM). Deshalb bleibt der Per-Request-Payload klein: nur 7 Kern-Tools (`_CORE_TOOL_NAMES`), max. 4 Keyword-Treffer, Stopwort-Filter gegen Zufallstreffer („can you hear me“), Capability-Liste im Prompt nur mit Tool-Namen, detaillierte Context-Themen nur bei Projektfragen. Smalltalk sinkt von ~6,2k auf ~2,9k Tokens; zwei Anfragen hintereinander liefen live durch (5,2 s / 0,6 s, statt 413/429). Fallback-Reihenfolge `_POOL_FALLBACK_MODELS` beginnt mit der OpenRouter-free-Route (`nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`, eigenes Rate-Limit-Bucket). Stille Whisper-Halluzinationen („Thank you very much.“, „Thanks for watching!“, leer) werden verworfen und lösen keinen LLM-Aufruf mehr aus.
- **Systemlast beachten**: Die HUD-Anzeigen `CPU`/`MEM`/`PROC` sind Systemwerte (psutil), nicht Ultron. Auf einem 8-GB-Mac mit vielen Browsern/IDEs (Opera, Chrome, PyCharm, VS Code, Cursor, …) ist der Swap schnell voll (~15 GB), dann braucht Ollamas Kaltstart von `gemma3:1b` ~32 s (> 34-s-Timeout). Abhilfe: ungenutzte Apps schließen oder `curl -s http://127.0.0.1:11434/api/generate -d '{"model":"gemma3:1b","keep_alive":0}'` zum Entladen; der Pool-Pfad antwortet unabhängig davon in <1 s.
- **Messwerte (macOS, vorher → nachher)**: HUD-Start ohne Whisper Footprint ~340 MB → ~146–150 MB (RSS ~94 → ~100 MB ohne Whisper, mit geladenem Whisper ~331 MB); `import main` ~109 MB → ~50 MB; Action-Discovery importiert keine schweren Bibliotheken mehr. Idle-CPU sank durch weniger Repaints; mit `stt_engine: "google"` bleibt Whisper dauerhaft ungeladen (~0 MB), mit `"whisper"` lädt ein VAD-Fehltrigger (Hintergrundgeräusch) das Modell erneut (~125 MB) bis zum Idle-Timeout.

## Bildanalyse im HUD (lokal, ohne API-Key)

Stand: 2026-12-29. Damit versteht Ultron hochgeladene Bilder (Screenshots, Fotos, Scans) lokal auf dem Mac, ohne bezahlten Vision-Key.

- **Ablauf Upload**: Das HUD sendet beim Datei-Upload `[FILE_UPLOADED] path=… | name=… | type=… | size=…`. `main.py` erkennt das Event vor dem LLM-Aufruf (`_is_file_upload_event`) und antwortet deterministisch über `_format_file_upload_ack` („Bild '…' (… KB) ist geladen …“ bzw. „Datei '…' ist geladen …“), inklusive Dialoghistorie/TTS. Es läuft **nicht** mehr über `sommelier_ask`/Projektfrage-Fallback, auch wenn der Pfad „Project“ enthält.
- **Ablauf Bildfrage**: Bei Bildfragen („Was ist auf dem Bild?“, „Beschreib das Bild“, „Lies den Text im Screenshot“) erkennt `main.py` die hochgeladene Bilddatei (`_image_path_or_none`, `_mentions_image_question`) und führt `core/vision.py::analyze_image(action="describe")` aus. Die Fakten werden als Block `[HOCHGELADENES BILD — LOKALE BILDANALYSE (FAKTEN)]` in den System-Prompt injiziert; der Prompt verpflichtet das Modell, nur diese Fakten zu nutzen und Fehlendes ehrlich zu nennen. Zusätzlich wird `file_processor` über Intent-Hints, `_LOOP_FOLLOWUP_TOOLS` und Prompt/Briefing als Tool angeboten (`action=describe|ocr`, `file_path` leer = aktuell hochgeladene Datei). Für diese Runde werden `file_processor` **und** `screen_process` aus den Tool-Declarations entfernt, damit keine Bildschirmaufnahme statt der hochgeladenen Datei analysiert wird.
- **Lokale Analyse** (`operator_ultron/core/vision.py`): Apple Vision (PyObjC) für OCR mit Bounding-Boxes (`de-DE`/`en-US`, Korrektur), Szenen-Klassifikation (`VNClassifyImageRequest`, Top-Labels mit Confidence) und Gesichter; Fallback Tesseract nur mit installierten Sprachdaten; Pillow für Metadaten (Format/Größe) und Farb-/Stil-Analyse. Ergebnis enthält Bildname, Pixelmaße, Format/Größe, Klassifikation, Gesichterzahl, dominante Farben (5 Einträge, deutsche Farbnamen inkl. `blauviolett`), `Farbstil` (dunkel/hell/mittel aus Rand-Hintergrund, Anteil dunkler/heller Flächen), `Akzentfarben` (kräftige Farben, getrennt vom Hintergrund) und `Layout` (Format, ein-/mehrspaltig aus OCR-Bounding-Boxes, Textausrichtung, Textbereiche oben/Mitte/unten). Cache pro Pfad+mtime+Größe+Action (max. 16 Einträge); fehlende Datei liefert klare Fehlermeldung.
- **Farb-/Stil-Action**: `file_processor` unterstützt für Bilder zusätzlich `action=style|colors` (lokal `core/vision.py`, read-only in `tool_policy.py`); diese liefern Farbpalette, Farbstil, Akzentfarben und Layout ohne OCR-Volltext. `main.py` erkennt auch Farb-/Design-/Stil-/Layout-Fragen (`_IMAGE_QUESTION_HINTS`) und injiziert die Fakten automatisch; der Prompt verbietet, Spalten oder UI-Elemente zu behaupten, die nicht in der Layout-Zeile stehen.
- **Robustes Tool-/TTS-Verhalten**: Nennt das Modell bei `file_processor` nur den Dateinamen statt des Vollpfads, löst `main.py::_resolve_current_upload_arg` auf die aktuell hochgeladene Datei (`ui.current_file`) auf. Ist die lokale Bildanalyse bereits in den Prompt injiziert, wird ein unnötiger `file_processor`- oder `screen_process`-Call mit denselben Fakten beantwortet statt erneut ausgeführt (kein Screen-Capture). TTS hat gestufte Timeouts: `main.py::_play_tts` berechnet das Limit aus der Textlänge (15–60 s statt starr 90 s; Pre-Action-Ack 20 s), `core/tts.py` begrenzt die EdgeTTS-Synthese pro Chunk auf 8 s und den lokalen pyttsx3-Fallback auf 10–30 s. Ein hängender EdgeTTS-Stream blockiert den Command-Flow dadurch nicht mehr minutelang; bei Ausfall übernimmt der lokale Speech-Fallback.
- **Nicht lesbare Dateien**: Fehlt eine Datei, ist sie macOS-geschützt (`[Errno 81] Need authenticator`) oder ein iCloud-Platzhalter (`st_flags` mit `SF_DATALESS`, `compressed,dataless`), liefert `core/vision.py` eine klare Fehlermeldung (`Datei nicht lesbar (…)` bzw. `iCloud-Platzhalter nicht geladen …`). `main.py` beantwortet den Fall deterministisch ohne LLM (`_format_vision_failure_reply`), knapp und ohne verschachtelte Fehlermeldung. iCloud-Platzhalter: „Ich kann '<datei>' nicht lesen: Die Datei ist ein iCloud-Platzhalter und nicht auf dem Mac geladen. Lade sie im Finder herunter (Wolke/„Jetzt laden“) oder speichere das Bild außerhalb von iCloud (z. B. Downloads oder Pictures) und lade es von dort hoch.“ Sonstige Schutzfälle: „… macOS blockiert den Zugriff (Need authenticator). Bitte kopiere oder exportiere das Bild in einen normalen Ordner wie Downloads oder Dokumente und lade es von dort hoch; ein erneuter Upload aus demselben Ordner hilft nicht.“ So kann das Modell weder „bitte erneut hochladen“ noch fälschlich `screen_process` wählen. Wichtig: Solange der Dateiinhalt nur in iCloud liegt (nicht heruntergeladen, z. B. wegen `Quota exceeded`), kann Ultron die Bytes nicht selbst beschaffen; ein Download-Bypass ist ohne lokale Kopie nicht möglich.
- **Ablauf Bildschirm-/Kamera-Frage** (z. B. „Ultron kannst du den Bildschirm erkennen?“): In der HUD-Text-/Sprachroute (`_handle_unified_text_command`) liefert `screen_process` nicht mehr nur eine Bytezahl, sondern nimmt den Bildschirm (bzw. die Kamera) auf, legt die Bytes temporär ab, analysiert sie lokal mit `core/vision.py::analyze_image(action="describe")` (OCR, Klassifikation, Farben, Layout) und gibt die Fakten als Tool-Ergebnis an das Modell zurück; das Temp-Bild wird sofort gelöscht. `_select_tool_declarations` routet Bildschirm-/Screen-/Monitor-/Display-Fragen zu `screen_process` und blendet `file_processor` aus, solange keine Datei/Upload gemeint ist (Wortgrenzen, damit „Screenshot“ als Upload-Datei weiter `file_processor` trifft). Ohne tatsächlichen Upload liefert ein `file_processor`-Call den Hinweis auf `screen_process` statt „No file path provided“; Prompt/Briefing verbieten Dateipfad-Fragen bei Screen-Fragen. Der Voice-Live-Pfad nutzt weiterhin `screen_process` + `_pending_vision`/`_flush_pending_vision` (Bild direkt an Gemini Live).
- **Bewertungs-Fixes (2026-12-30)**: `core/stt.py` setzt `STT_DOMAIN_PROMPT` als Whisper-`initial_prompt` und korrigiert bekannte Verhörer konservativ (`normalize_transcript`: „recognize my scream“ → „screen“ nur mit Vision-Verb, „hello ultra“ → „Ultron“). `_SELF_CAPABILITY_HINTS` deckt „can you see/recognize“, „kannst du sehen/erkennen“ ab; der Capability-Kontext sagt explizit, dass `screen_process` Bildschirm/Kamera aufnehmen kann und nie ohne Tool-Prüfung „unmöglich“ behauptet wird. Der Hindi-/Devanagari-Block wird nur bei tatsächlichem Hindi/Hinglish-Input injiziert (`_hindi_speech_context`); `_get_pre_action_acknowledgment` spricht passend zur Boss-Sprache (DE/EN, Hindi nur bei Hindi-Input). Externe URLs/GitHub-Repos routen zu `browser_control`+`web_search` (nicht `sommelier_ask`; `_is_external_url_request`), ein `sommelier_ask`-Call auf fremde URLs wird im Agent-Loop umgeleitet; `repo_bootstrap`-Confirm zeigt Ziel, Aktion und tatsächliche Parameter (`Install dependencies: … | Run tests: …`), `action=detect` ist read-only (`ALLOW`). `sanitize_llm_content` entfernt Füllzeilen wie „Please wait… (simulating …)“/„Processing…“; Prompt/Briefing verbieten Fake-Fortschritt, erfundene Zeitschätzungen und Sprachmischung und verlangen bei klarem STT-Kauderwelsch eine kurze Rückfrage.
- **Dateien**: `operator_ultron/core/vision.py`, `operator_ultron/actions/file_processor.py` (`_process_image`), `operator_ultron/main.py` (Upload-Branch, Bild-Preanalyse, Tool-Routing, Dateipfad-Auflösung, deterministische Fehlerantwort, TTS-Timeout, Bildschirmaufnahme-Analyse), `operator_ultron/core/stt.py`, `operator_ultron/core/llm_client.py` (`sanitize_llm_content`), `operator_ultron/core/tool_policy.py` (`repo_bootstrap`-Confirm), `operator_ultron/core/prompt.txt`, `operator_ultron/core/project_briefing.md` (≤1.500 Zeichen), `operator_ultron/tests/test_vision.py`, `tests/test_performance.py`, `tests/test_self_capability.py`, `tests/test_timers.py`, `tests/test_agent_m1.py`.
- **Fallback/Grenzen**: Kein bezahlter Key nötig; Gemini wird nur genutzt, wenn `gemini_api_key` konfiguriert ist, sonst klare Meldung („kein Gemini-Key konfiguriert“). Ohne lokale Engine (Apple Vision/Tesseract) bleiben Metadaten/Farben plus Hinweis. Text/Screenshots/Dokumente werden gut erkannt, allgemeine Foto-Beschreibungen bleiben grob. Ollama `qwen3.5:2b` (Vision) scheitert aktuell im MLX-Runner, FreeLLMAPI-Vision war gedrosselt (HTTP 429).
- **Betrieb**: HUD nach Prompt-/Main-Änderungen neu starten (`cd operator_ultron && ./restart.sh`). Keine neuen Keys oder Downloads nötig; PyObjC/Pillow/pytesseract sind im `operator_ultron/.venv` vorhanden.
- **Verifikation (2026-12-29)**: `cd operator_ultron && QT_QPA_PLATFORM=offscreen .venv/bin/python -W error::SyntaxWarning -m unittest discover -s tests -p "test_*.py"` → 171 Tests grün (Gesamtlauf); `tests.test_vision` 26 Tests grün; `qna_eval.py --prompt-only` 100 % (10/10); `git diff --check` und `py_compile` sauber.
- **Verifikation Bildschirmfrage (2026-12-30)**: Routing-Tests („Ultron kannst du den Bildschirm erkennen“, „Was siehst du auf dem Bildschirm?“, „Schau mal auf den Monitor“) wählen `screen_process` ohne `file_processor`; `screen_process`-Sync-Pfad nimmt auf, analysiert lokal und löscht das Temp-Bild; `file_processor` ohne Upload wird mit Hinweis auf `screen_process` beantwortet. Gesamtlauf 185 Tests grün. Hinweis: `mss`-Screen-Capture braucht die macOS-Berechtigung „Bildschirmaufnahme“ für den ausführenden Prozess; im HUD war sie vorhanden (Log: 154.441 Bytes), in einer nackten Terminal-Session ggf. `ScreenShotError` mit klarer Fehlermeldung. Realtest mit `url_test_171132.png`: Metadaten, Klassifikation `document/screenshot`, dominante Farben und OCR (u. a. „Master School“, „Good afternoon, Johannes!“) erkannt. Realtest Portal-Screenshot (1094×1256): `Farbstil: dunkel (Hintergrund #0b0915, schwarz; 94% dunkle Flächen, 1% helle Flächen)`, `Akzentfarben: #636ff4 (blauviolett), #5d52c5 (blauviolett), #6d84f8 (blau)`, `Layout: Hochformat, einspaltig, Text linksbündig (13 Textzeilen erkannt)` – die frühere falsche Aussage „zweispaltig“ wird durch die gemessenen Layout-Fakten verhindert. Alle Screenshots in `~/Desktop/Test_Screen-Shot-Manager/` haben `compressed,dataless` (`SF_DATALESS`, Foundation `NotDownloaded`; `brctl status` zeigt CloudDocs `needs-sync` und `Quota exceeded`), ihr Inhalt liegt also nicht lokal; Ultron meldet sie jetzt als iCloud-Platzhalter, statt pauschal macOS-Zugriffsschutz zu nennen. TTS-Realtest: kurze Antwort ~4 s, lange Fehlerantwort ~26 s Audio (deshalb dynamisches Timeout statt starr 30 s); EdgeTTS-Synthese direkt ~1–2 s pro Chunk.
- **Verifikation Bewertungs-Fixes (2026-12-30)**: Gezielte Suiten `test_vision`, `test_tool_routing`, `test_performance`, `test_self_capability`, `test_timers`, `test_agent_m1`, `test_payload_budget` → 92 Tests grün; Gesamtlauf 197 Tests, davon 3 Fehler ausschließlich in der fremden, uncommitteten `tests/test_agency_delegate.py` (Syntaxfehler `assertIn(cond)` bzw. `Repo:`-Format; nicht Teil dieser Änderung). `py_compile` für `main.py`, `core/stt.py`, `core/llm_client.py`, `core/tool_policy.py` sauber; HUD (`./restart.sh`, PID 43207) und Gateway (`/health` 200, PID 43301) mit neuem Code neu gestartet.

## Freigaben (Human-in-the-Loop)

- Action `sommelier_approval` (`operator_ultron/actions/sommelier_approval.py`):
  - `action=list` — read-only, listet offene Freigaben mit ID/Titel/Aufwand/ROI.
  - `action=approve|reject` mit `proposal` (ID oder eindeutiges Titel-Stichwort) und optional `note` — **immer** über das HUD-Confirm-Gate (`core/confirm.py`). Erst nach CONFIRM wird geschrieben (`decided_by="ultron (Boss-Auftrag: …)"`). Ausgeführt wird im nächsten Swarm-Lauf.
- Daten: `data/swarm_approvals.json`.

## Ultron Gateway

- `GET /` Mini-Chatseite, `GET /health`, `POST /ask {"question": "..."}`, `POST /dialog` (fragt zuerst die Master-Sommelier-Wissensbasis, 1 A2A-Turn, keine LLM-Kosten). `/ask` und `/dialog` nur mit Gateway-Token (siehe Auth & Sicherheit).
- **Befehlslegende auf der Web-Chatseite (`/chat`, nicht im HUD-Fenster)**: Die Legende steht im Browser rechts neben dem Chat auf der Gateway-Token-Chatseite — lokal `http://127.0.0.1:8010/chat`, im Tailnet `https://macbook-air-von-johannes.tailac9062.ts.net/chat`. Auf schmalen Screens (unter 880 px) wird sie unter den Chat verschoben (dort ggf. scrollen). `GET /` ist die Mentor-Willkommensseite, `/mentor` der Mentor-Chat; beide zeigen die Legende nicht. **Einstiege**: Dashboard-Sidebar „💬 Operator-Chat & Befehlslegende“ (`/chat`) neben „🤖 Ultron öffnen & Mentor befragen“ (`/`); im Ultron-HUD der Header-Button **„📖 LEGENDE“** neben „🎙 VOICE“ — öffnet die scrollbare Legende direkt im HUD-Fenster als Popup unter dem Button (kein Browser nötig; Schließen per ✕/SCHLIESSEN oder erneutem Klick; „🌐 Im Browser öffnen“ im Popup startet `/chat`). Zusätzlich im ⚙-Setup-Panel der Button „📖 COMMAND LEGEND“ (`ULTRON_GATEWAY_URL` überschreibbar). Gemeinsame Quelle für Web- und HUD-Legende: `core/command_legend.py`. Die aufklappbare Legende erklärt, welche Befehle/Modi was auslösen — Chat (`/ask` vs. Häkchen „Master Sommelier befragen“ = `/dialog`), HUD („Hey Jarvis“, Wake-/Schlafmodus, Workspace-Modi, Protokolle), Telegram-Befehle, Sicherheitsregeln und ein **Tool-Katalog** (God-Tier/Workspace, Cyber/Sentry, Automation/Shell, DevOps/Code/Test/QnA, Web/Research, Vision/Audio/Mobil) mit Beispielsätzen und Hinweis auf HUD-Bestätigung bei sensiblen Aktionen.
- **Projekt-/QnA-Antworten geerdet**: Projektfragen konsultieren automatisch die Master-Sommelier-Wissensbasis (auch ohne Häkchen); das HUD ruft bei Projektfragen ohne Tool-Call automatisch `sommelier_ask` auf und antwortet nur aus dessen Ergebnis. Fehlt belegte Information, wird das klar gesagt statt zu spekulieren. **Häkchen „Master Sommelier befragen“**: im Gateway-Chat (`/chat`) und im HUD unter COMMAND INPUT — erzwingt die Sommelier-Konsultation vor jeder Antwort (Gateway: `/dialog`, HUD: `force_sommelier` → `sommelier_ask` vor dem LLM-Call, Wissensbasis im System-Prompt). `core/prompt.txt` enthält feste Workflow-Ketten (Projekt/QnA → `sommelier_ask`, Testing/Debug → `code_helper`/`system_command`, Git/Deploy → `git_sentinel`, UI-Prüfung → `browser_control`); `main.py` hält Intent-Hinweise für die Tool-Auswahl vor.
- Rate-Limit: 30 RPM/IP (`ULTRON_GATEWAY_RPM`), bindet nur `127.0.0.1`.
- Prompt-Kontext: `core/project_briefing.md` + Live-Stand (offene Freigaben, letzter Swarm-Lauf).
- **Kontext-Layering & Caching**: `core/project_briefing.md` ist eine kompakte Projekt-Map (<1.500 Zeichen); Details liegen in `core/context/*.md` (`mentor_portal`, `swarm_approvals`, `auth_supabase`, `llm_language`, `masterschool`). Das Gateway lädt die Map immer und passend zur Frage höchstens zwei Themendateien nach (`_context_for_question`, Keyword-Scoring). Dateien werden pro Prozess mtime-/size-basiert gecacht (`_read_text_cached`), der stabile Kontext steht vor dem volatilen Live-Stand (gut für Provider-Prefix-Caching). Das HUD lädt weiterhin Map + alle Themen für den vollen System-Prompt.
- Gespräche werden geloggt: `logs/ultron/gateway_chat.jsonl` (Frage, Antwort, Dauer, `sommelier_consulted`, Client-Header `X-Ultron-Client`).

## Mentor-Portal (Willkommensseite, Login, AGB)

- Route `GET /` (Gateway 8010) ist jetzt die Mentor-Willkommensseite (`operator_ultron/mentor_portal.py`): Erklärung von Master Sommelier, Swarm, Ultron und Mitarbeit über Feedback, plus Login-Formular. Token-Chatseite liegt weiter unter `GET /chat`.
- **Sprachen (DE/EN)**: Willkommensseite, AGB, Fehlermeldungen und Mentor-Chat werden auf Deutsch oder Englisch ausgeliefert (`?lang=de|en`, Cookie `ultron_portal_lang`, sonst `Accept-Language`, Default `de`). Sprachumschalter in der Top-Navigation. Bedingungen: `docs/MENTOR_NUTZUNGSBEDINGUNGEN.md` (DE, maßgeblich) und `docs/MENTOR_TERMS_EN.md` (EN); die Zustimmung protokolliert `terms_language`, `terms_version`, `terms_sha256` und `terms_file` der jeweils akzeptierten Fassung.
- **Ansprache „Master <Name>“**: Anzeigename pro Mentor in `mentors.json` (`display_name`; ohne Namen nur „Master“). Setzen/ändern: `cd operator_ultron && .venv/bin/python mentor_portal.py name <username> "Vor- und Nachname"`. Der Mentor-Chat begrüßt „Welcome, Master <Name>“/„Willkommen, Master <Name>“; `/ask`/`/dialog` mit Mentor-Session schicken die Sprache (`lang` im Body oder Cookie/Header) an Ultron, dessen System-Prompt auf die Mentorsprache wechselt und „Master <Name>“ als Anrede vorgibt. Token-/Operator-Aufrufe bleiben deutsch.
- **Login**: persönliche Accounts in `operator_ultron/config/mentors.json` (PBKDF2, chmod 600, gitignored; kein Klartextpasswort). Anlegen/ändern: `cd operator_ultron && .venv/bin/python mentor_portal.py add <name> [--name "Anzeigename"]` bzw. `passwd <name>`, Übersicht `list`.
- **AGB-Zustimmung**: Login nur mit Häkchen für `docs/MENTOR_NUTZUNGSBEDINGUNGEN.md` (`GET /agb`, Version 1.1, Stand 2026-12-20). Jede Zustimmung wird in `logs/mentor/agb_acceptances.jsonl` protokolliert: UTC-Zeit, Benutzer, Version, SHA-256 der Bedingungen, IP, User-Agent. Betreiber & Urheber: Johannes Schreiber (GitHub `John4-pixel2`, LinkedIn, Deutschland). Für ein förmliches Impressum ggf. Postanschrift/E-Mail ergänzen; Entwurf ist kein Rechtsrat, ggf. anwaltlich prüfen.
- **Session**: HMAC-signiertes HttpOnly-Cookie `ultron_mentor_session` (SameSite=Strict, 12 h), Login-Rate-Limit (8 Fehlversuche / 10 min). `/mentor` ist der Mentor-Chat (Cookie-Auth, Nutzung von `/ask` und `/dialog` inklusive). Logout über `POST /mentor/logout`.
- `/ask` und `/dialog` akzeptieren weiterhin Gateway-Token ODER Mentor-Session-Cookie; Chats von Mentoren werden als `client=mentor:<name>` geloggt.
- **Mentor-Codevorschläge**: `GET/POST /mentor/code` (DE/EN, einfaches Formular: Kurztitel, Sprache, Datei, Beschreibung, Code bis 20.000 Zeichen, Testidee) legt einen `pending`-Vorschlag mit `kind=mentor_code`, `source=mentor:<name>` in `data/swarm_approvals.json` an (Dashboard-Freigabe-Queue). Mentor-Code wird **nie automatisch ausgeführt** (`get_approved_ids(..., exclude_kinds={"mentor_code"})`), Freigabe bedeutet manuelle Übernahme; „Ablehnen“ kann Feedback für den Mentor enthalten. Der Mentor sieht auf `/mentor/code` den Status (In Prüfung/Freigegeben/Abgelehnt) samt Rückmeldung; auf `/feedback` den eigenen Stand.
- **Feedback-Transparenz**: `GET /feedback` (DE/EN, verlinkt von Willkommensseite und Mentor-Chat) erklärt dem Mentor, wo, warum und wie sein Feedback einfließt: (1) protokolliert in `logs/ultron/gateway_chat.jsonl` bzw. `logs/swarm/sommelier_chat.jsonl` als `client=mentor:<name>`, (2) sichtbar im Dashboard und im Supabase-Backup-Spiegel, (3) der stündliche Swarm-Lauf liest die letzten 24 h Mentor-Nachrichten und gibt sie dem FreeLLM-Advisor als Kontext mit (`logs/swarm/mentor_feedback_latest.json`, `mentor_feedback` in `logs/swarm/latest.json`), (4) Änderungen nur nach Boss-OK, gemessen über QnA-Evals und 24 h/7 d-Outcomes. Eingeloggte Mentoren sehen ihren eigenen Stand (Anzahl, letzte protokollierte Nachrichten, zuletzt einbezogen); Chat-Nachrichten ändern nie automatisch Code oder trainieren ein Modell.
- **Einladung**: `operator_ultron/config/mentor_invite.txt` (chmod 600, gitignored) enthält URL, Benutzername und Initialpasswort — getrennt vom Chat übergeben, niemals committen/ausgeben.

## QnA-Eval (Tests & Abdeckung)

- **Golden-Set**: `operator_ultron/tests/golden_qna.json` — 10 Fälle mit erwarteten Themen, Pflicht-Fakten im Prompt (`must_include`/`must_exclude`) und optionalen Live-Gruppen (`live_groups`) für Antworten; inkl. DE/EN-Mentor-Ansprache und `/dialog`.
- **Unit-Tests** (stdlib `unittest`, kein pytest nötig):
  ```bash
  cd operator_ultron && .venv/bin/python -m unittest discover -s tests -p "test_*.py" -v
  ```
  Prüft Map-/Themen-Limits, Themenselektion, Cache-Identität/-Invalidierung, stabile Kontextreihenfolge vor Live-Stand sowie Prompt-/Low-Coverage-Scoring.
- **Eval**:
  ```bash
  cd operator_ultron && .venv/bin/python scripts/qna_eval.py --prompt-only        # deterministisch, kein LLM
  cd operator_ultron && .venv/bin/python scripts/qna_eval.py --live --cleanup-logs # Gateway/LLM, manuell
  ```
  `--live` liest den Token aus `operator_ultron/config/gateway_token` (nie ausgeben), taggt Aufrufe als `qna-eval`, beendet sich bei Lücken mit Exit 1; `--cleanup-logs` entfernt nur diese synthetischen Log-Zeilen aus `logs/ultron/gateway_chat.jsonl`. `--json` liefert eine kompakte Zusammenfassung.
- **Ausgabe**: `logs/evals/qna_prompt_latest.json`, `logs/evals/qna_live_latest.json`, Historie `logs/evals/qna_history.jsonl`.
- **Automatisierung**: Der stündliche Swarm-Lauf (`scripts/run_swarm_cycle.py`) führt `qna_eval.py --prompt-only` aus, schreibt die Zusammenfassung nach `logs/swarm/latest.json` (`qna_eval`) und legt bei Lücken eine pending-Freigabe (`kind=qna_coverage`, stabiler Titel `QnA-Abdeckung verbessern: <Fall>`) mit „Aufgefallen … 1/2/3 … Sollen wir das so machen? Ein OK genügt“ an. Ein OK im Dashboard wird im nächsten Zyklus als `executed/acknowledged` quittiert (keine automatische Codeänderung). Live-Evals bleiben manuell (LLM-Kosten/Varianz).
- **Vergleich & Trend**: Jeder Eval-Lauf vergleicht vor dem Überschreiben mit dem Vorlauf (`comparison`: `previous_score_pct`, `delta_pct`, `regressed_cases`, `regression` bei Δ ≤ -2 pp oder verschlechterten Fällen) und speichert die letzten 12 Punkte (`trend`) in `qna_*_latest.json`; das Dashboard zeigt Δ, Regressionswarnung und Trendlinie.
- **Optionaler LLM-Judge**: `qna_eval.py --live --judge` bewertet Live-Antworten zusätzlich lokal per LLM (0..1, JSON) und kombiniert Keyword- und Judge-Score (Gewicht 40 %, Bestehen nur mit Judge ≥ 0.6); Fehler des Judges fallen auf Keyword-Scoring zurück.
- **Dashboard**: Übersicht zeigt Prompt- und Live-Score inkl. Lücken; im Freigaben-Tab erscheinen QnA-Lücken als einfache OK-Karten (Beschreibung direkt sichtbar).

## Selbstlernen & Evolution

Ja — das System bleibt selbstlernend und evolvierend, mit Human-in-the-Loop statt unkontrollierter Selbstmodifikation:

- **Beobachten & Entscheiden**: Der stündliche Swarm-Lauf beobachtet Outcomes/Logs und erzeugt Verbesserungsvorschläge. **Decision Feedback** (`swarm/decision_feedback.py`): exakt abgelehnte/fehlgeschlagene/ausgeführte Vorschläge werden unterdrückt; ähnliche abgelehnte Vorschläge (gleiche Aktion, Titelähnlichkeit ≥ 0.8) werden mit halbiertem ROI, Pflicht-Freigabe und Hinweis auf das Feedback gedämpft. Der Advisor-Prompt erhält die letzten menschlichen Entscheidungen inkl. Feedback und die letzten Advisor-Antworten, damit Vorschläge nicht wiederholt werden.
- **Outcome-Tracking** (`swarm/outcomes.py`): Ausgeführte Vorschläge bekommen in `data/swarm_outcomes.json` eine Baseline (Eval-Score, Gateway-Latenz, Swarm-Fehlerrate); nach 24 h und 7 d vergleicht der Swarm-Lauf (`outcomes` in `logs/swarm/latest.json`) und klassifiziert `improved`/`regressed`/`mixed`/`neutral`. Pro Pattern-Typ fließen Scores als Prior (0.75–1.25) in neue Vorschläge ein; schlechte Priors erzwingen menschliche Freigabe. Das Dashboard zeigt Outcomes, 24h/7d-Ergebnisse und Regressionswarnungen.
- **Emergenz-Layer** (`swarm/registry.py`, `swarm/stigmergy.py`, `swarm/unified_orchestrator.py`; Details `docs/SWARM_EMERGENCE_LAYER.md`): Der stündliche Lauf geht über den `UnifiedOrchestrator`, der einen Registry-Snapshot (`logs/swarm/agent_registry.json`, 15 Rollen/Kanäle) schreibt. Outcome-Checks legen `pattern_signal`-Marker in `data/swarm_stigmergy.json` ab (Stärke/Decay/TTL 7 d); negative Marker dämpfen den ROI neuer Vorschläge und erzwingen Freigabe. Kanäle: Dashboard-Abschnitt „🧬 Emergenz-Layer“ (Registry + Marker) und Telegram `/swarm` (read-only: letzter Lauf, offene Freigaben, Top-Marker).
- **Eval-Feedback-Schleife**: Jeder Swarm-Lauf prüft die Prompt-Abdeckung deterministisch gegen das Golden-Set. Lücken werden als OK-Freigabe sichtbar; nach Boss-OK fließen Kontext-/Prompt-/Test-Verbesserungen zurück, und die nächste Eval misst den Effekt. Live-Evals prüfen echte Antwortqualität manuell.
- **Wachsende Wissens- & Testbasis**: Neue Fakten/Themen wandern in `core/context/*.md`, neue Fälle in `tests/golden_qna.json` und Unit-Tests; das Dashboard macht Scores und Lücken transparent.
- **Guardrails**: Keine automatische Codeänderung ohne Freigabe-Gate (HUD/Dashboard) und Tests; gelernte Änderungen bleiben nachvollziehbar/rollback-fähig, Supabase bleibt reiner Push-Backup-Spiegel.

## Störfälle

- **429 vom Free-Pool**: Fallback-Kette OpenRouter-Pool (`auto` → `gpt-oss-120b` → `nemotron`) → Ollama `gemma3:1b`. Neuer Code hat 45 s Cooldown pro gedrosseltem Modell (`core/llm_client.py`), aktiv nach Ultron-Neustart. Das kleine lokale Modell kann bei langen deutschen Sätzen halluzinieren/refusen — dann kurz neu formulieren oder Gateway/Dashboard nutzen.
- **Session/Logs**: `/tmp/ultron.log`, `/tmp/ultron_gateway.log`, `/tmp/sommelier_api.log`.

## Mentor-Anleitung

### Für den Boss (Initial-Setup & Test)

**Boss-Zugang erstellen:**
```bash
cd operator_ultron
MENTOR_PASS='DeinPasswort123!' MENTOR_USER='boss' MENTOR_NAME='Dein Name' .venv/bin/python setup_boss_mentor.py
```
Das Skript legt den Account an (oder aktualisiert das Passwort, falls er existiert) und zeigt die Zugangsdaten an.

**Login testen:**
- Lokal: `http://127.0.0.1:8010/` → Benutzername `boss`, gewähltes Passwort
- Tailnet: `https://macbook-air-von-johannes.tailac9062.ts.net/` (Tailscale Serve aktiv)

**Passwort ändern:**
```bash
cd operator_ultron
MENTOR_PASS='NeuesPasswort123!' MENTOR_USER='boss' .venv/bin/python setup_boss_mentor.py
```

### Für neue Mentoren

**Account anlegen (Boss-Aufgabe):**
```bash
cd operator_ultron
MENTOR_PASS='MentorPasswort123!' MENTOR_USER='mentorname' MENTOR_NAME='Vor- und Nachname' .venv/bin/python setup_boss_mentor.py
```
Der Boss teilt dem Mentor persönlich den Benutzernamen und das Passwort mit (nicht per E-Mail/Chat, nicht committen).

**Mentor-Login:**
1. Portal öffnen (lokal oder Tailnet)
2. Benutzername und Passwort eingeben
3. AGB-Häkchen bestätigen
4. Mentor-Chat öffnet sich

**Übersicht aller Mentoren:**
```bash
cd operator_ultron
.venv/bin/python mentor_portal.py list
```

**Mentor sperren/entsperren:**
```bash
cd operator_ultron
.venv/bin/python mentor_portal.py disable <username>  # Sperren
.venv/bin/python mentor_portal.py enable <username>   # Entsperren
```
Gesperrte Mentoren können sich nicht mehr einloggen (Passwort wird weiterhin akzeptiert, aber Login abgelehnt).

**Mentor löschen:**
```bash
cd operator_ultron
.venv/bin/python mentor_portal.py delete <username>
```
Löscht den Account endgültig inkl. Passwort-Hash und Anzeigename.

### Fernzugang (Tailscale)

1. **Zugang**: Dashboard (8501), Gateway (8010) und API (8000) lauschen nur auf `127.0.0.1`. Für einen externen Mentor: **Tailscale** (privates Netz, empfohlen; App muss eingeloggt sein, danach `tailscale serve` für 8010/8501) — Alternative Cloudflare Tunnel + Access. Auth ist gehärtet: API-Login nur noch mit `SOMMELIER_ADMIN_PASSWORD`, CORS-Allowlist, Gateway verlangt Token (`operator_ultron/config/gateway_token` — dem Mentor separat geben, nicht committen). Dashboard/Streamlit hat kein eigenes Login → Schutz ist das Tailnet.
   - **Stand Tailscale (2026-12-19)**: App installiert/verbunden, Serve im Tailnet freigeschaltet. `tailscale serve` ist aktiv (tailnet-only): `https://macbook-air-von-johannes.tailac9062.ts.net/` → `127.0.0.1:8010` (Mentor-Portal) und `https://macbook-air-von-johannes.tailac9062.ts.net:8444/` → `127.0.0.1:8501` (Dashboard). Noch offen: Mentor-Gerät ins Tailnet einladen (Tailscale Admin → Users/Devices) — der Mentor braucht Tailscale + Login.
2. **Benutzung**: Mentor öffnet den Portal-Link → Willkommensseite → Login mit persönlichem Account + AGB-Häkchen → Mentor-Chat (`/mentor`). Dashboard: Sidebar-Link „🤖 Ultron öffnen & Mentor befragen“ (lokal `http://127.0.0.1:8010/`, im Tailnet die `tailscale serve`-URL) oder Sommelier-Tab im Dashboard (Mentor-Chat). Token-Chatseite für Operator: `/chat`.
3. **Repo-Links & Setup**: Im Mentor-Portal steht auf der Willkommensseite der Block „Projekt & Setup“ (`/#setup`) mit Hyperlinks und Terminal-Befehl. Öffentliches Ultron-Repo: `https://github.com/John4-pixel2/Ultron` (Branch `main`, `git clone https://github.com/John4-pixel2/Ultron.git`). Gesamtsystem privat: `https://github.com/John4-pixel2/master-sommelier-hybrid` (Branch `ai-testing-experiment`, `git clone -b ai-testing-experiment https://github.com/John4-pixel2/master-sommelier-hybrid.git`, braucht GitHub-Freigabe durch den Boss). `operator_ultron/` ist ein eigener Klon und kein Submodul des Projekt-Repos. Ultron-Setup (macOS/Linux, Python 3.11–3.13): `git clone https://github.com/John4-pixel2/Ultron.git && cd Ultron && python3.13 -m venv .venv && source .venv/bin/activate && python setup.py && python main.py`. Einen „Universal Installment Agent“ oder eine `/CloneRepo`-Portalroute gibt es nicht; `setup.py` installiert nur Abhängigkeiten, `core/installer.py` ergänzt fehlende Pakete beim Start. Für das Gesamtsystem zusätzlich Projekt-Repo, Konfiguration (`.env`, `api_keys.json`, Backends) und Dienste gemäß Schnellstart starten.
4. **Feedback einsehbar?** Ja: Mentor-Chat → `logs/swarm/sommelier_chat.jsonl`, Gateway → `logs/ultron/gateway_chat.jsonl`; beides erscheint im Dashboard-Sidebar-Expander „🗂️ Letzte Mentor-/Ultron-Fragen“ und wird stündlich nach Supabase gespiegelt (`agent_activities`, `agent_type=mentor_chat`). Automatische Zustellung (E-Mail/Telegram) ist noch nicht aktiv.
