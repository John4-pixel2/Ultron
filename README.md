# 🍷 Master Sommelier × Ultron

Strategisches KI-Betriebssystem: **Master Sommelier** als Fakten- und Wissens-Gehirn, **Ultron** als Operator, Stimme und Mentor-Portal — mit Swarm-Orchestrator, Human-in-the-Loop-Freigaben und Security-First-Architektur.

## 👤 Autor & Kontakt

Dieses Projekt **Master Sommelier × Ultron** wurde von **Johannes Schreiber** erstellt und wird von ihm als private Test- und Entwicklungsinstanz betrieben.

- GitHub: [@John4-pixel2](https://github.com/John4-pixel2)
- LinkedIn: [Johannes Schreiber](https://www.linkedin.com/in/johannes-schreiber-23ba452bb/)
- Standort: Deutschland

Wenn du mit dem Live-System arbeiten, zum Projekt beitragen oder es nutzen möchtest, kontaktiere mich gern über GitHub oder LinkedIn.

## 🧩 Komponenten & Ports

| Komponente | Ort | Port |
|---|---|---|
| Ultron Gateway / Mentor-Portal | `operator_ultron/gateway.py` + `mentor_portal.py` | 8010 |
| Master Sommelier API (FastAPI) | `src/api/master_sommelier_api.py` | 8000 |
| Swarm-Control-Center (Streamlit) | `scripts/swarm_dashboard.py` | 8501 |
| FreeLLMAPI-Pool | `freellmapi/server` | 3001 |
| Ollama (lokaler Fallback) | – | 11434 |

`operator_ultron/` ist ein eigener Klon (Fork `John4-pixel2/Ultron`), kein Submodul — Änderungen dort separat committen/pushen.

## 🚀 Schnellstart

```bash
# Master Sommelier API
nohup /opt/homebrew/Cellar/python@3.14/3.14.3_1/bin/python3.14 -c "import sys; sys.path.insert(0,'.'); import uvicorn; from src.api.master_sommelier_api import app; uvicorn.run(app, host='127.0.0.1', port=8000, log_level='warning')" >> /tmp/sommelier_api.log 2>&1 &

# Swarm-Control-Center
venv_ai_core/bin/streamlit run scripts/swarm_dashboard.py --server.address 127.0.0.1 --server.port 8501 --server.headless true

# Ultron Gateway / Mentor-Portal
cd operator_ultron && nohup .venv/bin/python gateway.py > /tmp/ultron_gateway.log 2>&1 &

# Gateway-Status / Beenden
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8010/health   # erwartet 200
lsof -ti tcp:8010 | xargs kill                                          # Gateway beenden
lsof -ti tcp:8010 || echo "Port 8010 frei"                              # prüfen
```

- **Hinweis**: Präfix ist `cd` (nicht `d`); `d operator_ultron` ergibt `zsh: command not found: d`. Alternativ absolut: `cd ~/PycharmProjects/PythonProject10/operator_ultron`. Nach Änderungen an Gateway/Portal den alten Prozess beenden und neu starten.
- **Befehlslegende (Browser, `/chat`)**: Die Chatseite `/chat` (`http://127.0.0.1:8010/chat` bzw. `https://macbook-air-von-johannes.tailac9062.ts.net/chat`) zeigt rechts neben dem Chat eine aufklappbare Legende mit den Chat-/HUD-/Telegram-Befehlen, Workspace-Modi, Protokollen und einem Tool-Katalog (God-Tier, Cyber/Sentry, Automation/Shell, DevOps/Code/Test/QnA, Web/Research, Vision/Audio/Mobil) samt Beispielsätzen; auf schmalen Screens steht sie unter dem Chat. Sie ist **nicht** im HUD-Fenster (`main.py`) und nicht auf `/` (Mentor-Willkommen) oder `/mentor` (Mentor-Chat).

24/7 im Hintergrund (solange der Mac läuft): launchd `com.sommelier.swarm` (stündlicher Swarm-Lauf inkl. Supabase-Sync) und `com.sommelier.freellm`.

## 👔 Mentor-Portal (Gateway 8010)

- **Willkommensseite** `/` (DE/EN, Sprachumschalter, `?lang=de|en`), **Nutzungsbedingungen** `/agb` (`docs/MENTOR_NUTZUNGSBEDINGUNGEN.md`, EN: `docs/MENTOR_TERMS_EN.md`), **Login** mit persönlichem Account + Pflicht-Häkchen, **Mentor-Chat** `/mentor` (Session-Cookie, 12 h), alte Token-Chatseite `/chat`.
- Jede AGB-Zustimmung wird in `logs/mentor/agb_acceptances.jsonl` protokolliert (UTC-Zeit, Benutzer, Sprache, Version, SHA-256, Datei, IP, User-Agent).
- Mentor-Konten: `operator_ultron/config/mentors.json` (PBKDF2, chmod 600, gitignored). CLI:
  ```bash
  cd operator_ultron
  .venv/bin/python mentor_portal.py add <username> [--name "Anzeigename"]
  .venv/bin/python mentor_portal.py name <username> "Vor- und Nachname"
  .venv/bin/python mentor_portal.py passwd <username>
  .venv/bin/python mentor_portal.py list
  ```
- **Ansprache**: Mentor wird als „Master <Anzeigename>“ begrüßt und von Ultron so angesprochen (ohne Namen nur „Master“); Mentor-Sessions beantworten Fragen in der Mentorsprache (DE/EN).
- **Feedback-Transparenz**: `/feedback` (DE/EN) zeigt dem Mentor die Kette seines Feedbacks: protokolliert → Dashboard/Supabase → stündlicher Advisor-Kontext (letzte 24 h) → Freigabe-Gate & Messung (QnA-Eval, 24 h/7 d-Outcomes), inkl. eigenem Stand; keine automatische Codeänderung oder Modell-Trainierung durch Chat-Nachrichten.
- **Mentor-Codevorschläge**: `/mentor/code` (DE/EN) — einfaches Formular (Titel, Sprache, Datei, Beschreibung, Code, Testidee) landet als `pending` (`kind=mentor_code`) in der Freigabe-Queue des Dashboards, wird nie automatisch ausgeführt und nur nach Boss-OK manuell übernommen; der Mentor sieht Status und Feedback.
- **Projekt & Setup**: Block `#setup` auf der Willkommensseite verlinkt das öffentliche Ultron-Repo (`https://github.com/John4-pixel2/Ultron`) und das private Projekt-Repo (`https://github.com/John4-pixel2/master-sommelier-hybrid`, Zugang über Boss) samt Clone-/Setup-Befehl; `operator_ultron/` ist ein separater Klon, kein Submodul. Kein Universal-Installer / keine `/CloneRepo`-Route: `setup.py` installiert Abhängigkeiten, `core/installer.py` ergänzt fehlende Pakete beim Start.
- **Fernzugang (Tailscale, tailnet-only)**:
  - Portal: `https://macbook-air-von-johannes.tailac9062.ts.net/` → `127.0.0.1:8010`
  - Dashboard: `https://macbook-air-von-johannes.tailac9062.ts.net:8444/` → `127.0.0.1:8501`
  - Mentor braucht Tailscale-App + Login + Einladung ins Tailnet; Einladung liegt in `operator_ultron/config/mentor_invite.txt` (chmod 600, gitignored) — Passwort getrennt vom Link übergeben.

## 🛡️ Architektur & Sicherheit

- **Auth**: API-Login nur mit `SOMMELIER_ADMIN_PASSWORD` aus `.env`; JWT mit `JWT_SECRET`; CORS-Allowlist (`CORS_ORIGINS`); Gateway-Token (`operator_ultron/config/gateway_token`) für `/ask` und `/dialog` oder Mentor-Session-Cookie.
- **Daten**: PostgreSQL + Row Level Security; Supabase ist ausschließlich Backup-Spiegel per Push (`scripts/supabase_sync.py`, stündlich, service_role, deterministische UUIDs) — keine Rücklesung, kein Hosting.
- **Freigaben**: Swarm-Vorschläge bleiben `pending`, bis der Boss sie über das HUD-Confirm-Gate bestätigt (`sommelier_approval`); Ausführung im nächsten Swarm-Lauf.
- **Tool-Policy-Gate & Audit**: Jeder Ultron-Tool-Call (HUD, Live, Dashboard, Telegram) läuft durch `operator_ultron/core/tool_policy.py` (`allow`/`confirm`/`deny`, unbekannte Tools fail-closed, HUD-Bestätigung via `core/confirm.py`, katastrophale Shell-Befehle `deny`); Entscheidungen und Ausführungen stehen hash-verkettet in `logs/ultron/tool_audit.jsonl` (`core/tool_audit.py`). Laufzeit-Policy, kein OS-Sandbox-Ersatz.
- **LLM**: Token-freier Stack — FreeLLMAPI-Pool (`localhost:3001`) mit 45-s-Cooldown pro gedrosseltem Modell, Fallback auf lokales Ollama (`gemma3:1b`). STT: faster-whisper `base`, Sprache automatisch DE/RU/EN; TTS: EdgeTTS mit Sprach-Routing.
- **Kontext-Layering & Caching**: `operator_ultron/core/project_briefing.md` ist eine kompakte Projekt-Map (<1.500 Zeichen); Details liegen in `operator_ultron/core/context/*.md` (`mentor_portal`, `swarm_approvals`, `auth_supabase`, `llm_language`, `masterschool`). Das Gateway lädt die Map immer und passend zur Frage maximal zwei Themendateien nach; Dateien werden pro Prozess mtime-/size-basiert gecacht, stabiler Kontext steht vor dem volatilen Live-Stand (gut für Provider-Prefix-Caching). Das HUD lädt Map + alle Themen.
- **QnA-Eval**: Golden-Set `operator_ultron/tests/golden_qna.json` + Unit-Tests (`unittest`) + `operator_ultron/scripts/qna_eval.py` (`--prompt-only` deterministisch, `--live` manuell). Der stündliche Swarm-Lauf prüft die Prompt-Abdeckung, schreibt `logs/evals/qna_prompt_latest.json` und legt bei Lücken eine einfache OK-Freigabe (`kind=qna_coverage`) an; das Dashboard zeigt Prompt-/Live-Scores und Lücken.
- **Selbstlernend mit HITL**: Der Swarm beobachtet stündlich, filtert neue Vorschläge über **Decision Feedback** (abgelehnte Vorschläge unterdrücken/ dämpfen, Advisor berücksichtigt Entscheidungen und Historie), vergleicht QnA-Evals mit dem Vorlauf (Δ, Regression, Trend, optionaler LLM-Judge) und verfolgt Outcomes ausgeführter Vorschläge nach 24 h / 7 d (`data/swarm_outcomes.json`, Priors für neue Vorschläge); Code-/Verhaltensänderungen bleiben durch Freigabe-Gate und Tests abgesichert.
- **Secrets** (`.env`, `config/api_keys.json`, `config/gateway_token`, `config/mentors.json`, `config/mentor_invite.txt`, `freeapi.db`, Logs) sind gitignored und werden nie ausgegeben oder committet.

## 📚 Dokumentation

- [`docs/ULTRON_OPERATOR.md`](docs/ULTRON_OPERATOR.md) — Betrieb, Ports, Start/Neustart, Mentor-Portal, Tailscale, Störfälle
- [`AGENTS.md`](AGENTS.md) — Arbeitsregeln und Orientierung für Agenten
- [`docs/MENTOR_NUTZUNGSBEDINGUNGEN.md`](docs/MENTOR_NUTZUNGSBEDINGUNGEN.md) / [`docs/MENTOR_TERMS_EN.md`](docs/MENTOR_TERMS_EN.md) — Nutzungsbedingungen (Betreiber Johannes Schreiber, Stand 2026-12-20, keine Rechtsberatung)
- [`operator_ultron/README.md`](operator_ultron/README.md) — Ultron-Core (HUD, Sprache, Tools) + Operator-Integration

## 🧪 Hinweise

- Mentor-Portal-Routen: `GET /`, `/agb`, `/mentor`, `/chat`, `/health`; `POST /mentor/login`, `/mentor/logout`, `/ask`, `/dialog`.
- Gateway-Rate-Limit: 30 RPM/IP; Login-Rate-Limit: 8 Fehlversuche / 10 min.
- Betreiberdaten in beiden AGB-Fassungen: Johannes Schreiber, Deutschland, GitHub/LinkedIn (öffentliches GitHub-Profil). Für ein förmliches Impressum ggf. Postanschrift/E-Mail ergänzen und rechtlich prüfen lassen.

---

🍷 *Master Sommelier × Ultron — Operator, Wissensbasis und Mentor-Zusammenarbeit in einem System.*
