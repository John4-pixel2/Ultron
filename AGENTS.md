# 🍷 Master Sommelier × Ultron — Arbeitsregeln & Orientierung

## Projekt-Kontext
Strategisches KI-Betriebssystem unter `/Users/johannesschreiber/PycharmProjects/PythonProject10`:
- **Master Sommelier**: Fakten-/Wissens-Gehirn (Projekt-KB, `/ask`, `/dialog`), FastAPI `src/api/master_sommelier_api.py` (Port 8000).
- **Swarm-Orchestrator**: beobachtet, schlägt Verbesserungen vor, führt sie erst nach menschlicher Freigabe aus (`data/swarm_approvals.json`, stündlich via launchd `com.sommelier.swarm`).
- **Ultron**: Operator & Stimme (`operator_ultron/`), HUD `main.py`, Gateway/Mentor-Portal `gateway.py` + `mentor_portal.py` (Port 8010).
- **Tool-Policy**: Jeder Ultron-Tool-Call (Sync/Async, Telegram) läuft über `operator_ultron/core/tool_policy.py` (`allow`/`confirm`/`deny`, fail-closed, HUD-Confirm via `core/confirm.py`) und wird hash-verkettet in `logs/ultron/tool_audit.jsonl` auditiert (`core/tool_audit.py`); Laufzeit-Policy, keine OS-Sandbox. Mentor-Portal `/#setup` verlinkt Ultron-Repo (öffentlich) und Projekt-Repo (privat) samt Setup-Befehl; kein `/CloneRepo`/Universal-Installer.
- **Dashboard**: Streamlit `scripts/swarm_dashboard.py` (Port 8501).
- **Daten**: PostgreSQL + Row Level Security; Supabase nur als Push-Backup-Spiegel (`scripts/supabase_sync.py`).

## Projektstruktur
- Root-Repo (`John4-pixel2/master-sommelier-hybrid`, Branch `ai-testing-experiment`): Master Sommelier, Swarm, Dashboard, Docs.
- `operator_ultron/` ist ein eigener Klon (Fork `John4-pixel2/Ultron`, Branch `main`) — kein Submodul; dort separat committen/pushen.
- Details zu Betrieb, Ports, Start/Neustart, Mentor-Portal und Störfällen: `docs/ULTRON_OPERATOR.md`.

## 🔧 Arbeitsregeln (verbindlich)
1. **Security-First**: Keine Secrets ausgeben, loggen oder committen — `.env`, `config/api_keys.json`, `config/gateway_token`, `config/mentors.json`, `config/mentor_invite.txt`, `freeapi.db`, Logs sind tabu für Ausgaben und Commits.
2. **Erst analysieren, dann ändern**: Betroffene Dateien lesen, Abhängigkeiten prüfen, erst dann patchen.
3. **Löschungen/Bestätigungen**: Destruktive Aktionen oder Löschvorschläge nur nach Prüfung und ausdrücklicher Bestätigung des Bosses; nur regenerierbare Caches automatisch aufräumen.
4. **Commit/Push**: Nur auf ausdrücklichen Boss-Befehl; gezielt Dateien stagen (nie `git add -A`), Secrets und `.bak`-Dateien fernhalten.
5. **Freigaben**: `sommelier_approval` approve/reject nur über das HUD-Confirm-Gate (`core/confirm.py`); niemals Freigaben ohne Bestätigung behandeln.
6. **Sprache**: Boss spricht Deutsch → knapp, direkt, ohne Floskeln; Antworten in der Sprache der letzten Boss-Nachricht.
7. **Tests**: Änderungen an Portal/Gateway verifizieren (Syntax, Smoke-Test, Temp-Accounts/Testlogs danach entfernen); UI-Änderungen im Browser prüfen.

## 🚪 Mentor-Portal (Gateway 8010)
- Routen: `GET /` (Willkommensseite DE/EN), `/agb` (Bedingungen), `/feedback` (Feedback-Transparenz DE/EN), `/mentor` (Chat, Session-Cookie), `/mentor/code` (Codevorschlag-Formular + Status, Session-Cookie), `/chat` (Token-Chatseite), `/health`; `POST /mentor/login`, `/mentor/logout`, `/mentor/code`, `/ask`, `/dialog`. Mentor-Code landet als `pending` `kind=mentor_code` in `data/swarm_approvals.json`, nie automatisch ausgeführt, nur manuelle Übernahme nach Boss-OK.
- Mentor-Feedback fließt: `client=mentor:<name>` in `gateway_chat.jsonl`/`sommelier_chat.jsonl` → Dashboard/Supabase → stündlicher Swarm-Lauf (`collect_mentor_feedback`, letzte 24 h) als Advisor-Kontext + `logs/swarm/mentor_feedback_latest.json` → Änderungen nur nach Freigabe, gemessen per Eval/Outcomes.
- Konten in `operator_ultron/config/mentors.json` (PBKDF2, chmod 600, gitignored). CLI:
  ```bash
  cd operator_ultron
  .venv/bin/python mentor_portal.py add <username> [--name "Anzeigename"]
  .venv/bin/python mentor_portal.py name <username> "Vor- und Nachname"
  .venv/bin/python mentor_portal.py passwd <username>
  .venv/bin/python mentor_portal.py list
  ```
- AGB-Zustimmung wird in `logs/mentor/agb_acceptances.jsonl` protokolliert (UTC, Benutzer, Sprache, Version, SHA-256, Datei, IP, User-Agent).
- Mentor wird als „Master <Anzeigename>“ begrüßt/angesprochen; Mentor-Sessions beantworten Fragen in der Mentorsprache (DE/EN). Ohne Anzeigename nur „Master“.
- Fernzugang via Tailscale Serve (tailnet-only): Portal `https://macbook-air-von-johannes.tailac9062.ts.net/` → 8010; Dashboard `:8444` → 8501. Mentor braucht Tailscale-App + Login + Tailnet-Einladung.
- AGB: Betreiber & Urheber Johannes Schreiber (GitHub `John4-pixel2`, LinkedIn, Deutschland); Stand v1.1/2026-12-20; Entwurf/kein Rechtsrat, für förmliches Impressum ggf. Postanschrift/E-Mail ergänzen und anwaltlich prüfen.

## 🧠 LLM & Sprache
- Token-freier Stack: FreeLLMAPI-Pool (`localhost:3001`, 45-s-Cooldown pro gedrosseltem Modell) → Fallback Ollama (`gemma3:1b`, Port 11434).
- STT: faster-whisper `base` (CPU int8), Sprache automatisch DE/RU/EN; TTS: EdgeTTS mit Sprach-Routing (`operator_ultron/core/tts.py`).
- Gateway-Prompt: `operator_ultron/core/project_briefing.md` (kompakte Projekt-Map) + passende Themendateien aus `operator_ultron/core/context/*.md` (max. 2 je Frage, Keyword-Scoring, mtime-/size-Cache) + Live-Stand (offene Freigaben, letzter Swarm-Lauf); Token-/Operator-Aufrufe auf Deutsch. Das HUD lädt Map + alle Themen.
- Lernschleife: `swarm/decision_feedback.py` (Freigaben/Ablehnungen filtern/ dämpfen Vorschläge), `swarm/outcomes.py` (24h/7d-Outcome-Checks in `data/swarm_outcomes.json`, Priors), QnA-Eval mit Vorlauf-Vergleich/Trend/Regression und optionalem `--judge`.

## 🧪 Wichtige Befehle
```bash
# Ultron HUD
cd operator_ultron && ./restart.sh            # Log: /tmp/ultron.log

# Gateway / Mentor-Portal
cd operator_ultron && nohup .venv/bin/python gateway.py > /tmp/ultron_gateway.log 2>&1 &

# Swarm-Zyklus
venv_ai_core/bin/python scripts/run_swarm_cycle.py

# QnA-Eval & Tests
cd operator_ultron && .venv/bin/python -m unittest discover -s tests -p "test_*.py" -v
cd operator_ultron && .venv/bin/python scripts/qna_eval.py --prompt-only
cd operator_ultron && .venv/bin/python scripts/qna_eval.py --live --cleanup-logs

# Supabase-Backup-Sync
venv_ai_core/bin/python scripts/supabase_sync.py [--dry-run] [--only approvals,chats,knowledge]
```

## 📚 Doku
- `README.md` — Überblick, Ports, Mentor-Portal, Sicherheit
- `docs/ULTRON_OPERATOR.md` — Betriebshandbuch
- `docs/MENTOR_NUTZUNGSBEDINGUNGEN.md` / `docs/MENTOR_TERMS_EN.md` — Nutzungsbedingungen
- `operator_ultron/README.md` — Ultron-Core + Operator-Integration
