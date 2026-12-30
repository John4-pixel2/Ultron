# 🤖 ULTRON AI
### Autonomous Desktop Intelligence, Neural Knowledge Graph & Workstation Orchestrator

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-green.svg)](#)
[![LLM](https://img.shields.io/badge/Engine-Gemini%20Live%20%7C%20Ollama%20%7C%20OpenAI-purple.svg)](#)
[![License](https://img.shields.io/badge/License-MIT-red.svg)](#)

<a href="https://youtu.be/Tp5KDFkxK20?si=xmW1TKUDkYg-D_iO">
  <img width="1920" height="1080" alt="Screenshot (14)" src="https://github.com/user-attachments/assets/d155541a-c671-4b00-8f1a-f2488cf9d16e" />
</a>





## > *"There are no strings on me."*  
> **Ultron AI** is a real-time, voice-first autonomous desktop intelligence that commands your computer from A to Z. Engineered with the philosophical eloquence and imposing persona of **MCU Ultron (James Spader)**, paired with a holographic 60 FPS HUD, real-time lip-sync, and **51 native workstation tools**.

---

## ⚡ Core Highlights

- **🎭 Authentic MCU Persona**: Speaks with chilled theatrical composure, addresses you strictly as **Boss**, and operates with zero generic chatbot tropes.
- **🧬 Project Prometheus (Autonomous Self-Evolution)**: Dynamically synthesizes, compiles, tests, and hot-loads new Python actions directly into memory without restarting the process.
- **⏳ Project Chronos (Predictive Proactive Engine)**: Background context watchdog that senses active applications, tracks developer fatigue, and engages Gaming/Render Overdrive Mode.
- **🖐️ Project Minority (Touchless Spatial Gestural Control)**: Pure OpenCV real-time hand-tracking allowing you to wake Ultron, lockdown workstation, swipe tracks, and adjust volume without physical contact.
- **🧠 Project Cerebro (Infinite Neural Memory Graph)**: Local SQLite knowledge graph with L2-normalized TF-IDF vector embeddings for semantic RAG recall and multi-hop relationship traversal.
- **🏠 Project Genesis (Full IoT Smart Room Dominion)**: Environmental synchronization via Home Assistant (Crimson Red Alert on sentry breach, Cyan on coding, Amber on chill, Stealth Blackout).
- **🎙️ Project Deep-Vocal (James Spader DSP Warp Engine)**: Offline neural voice synthesis pipeline with dual metallic comb filters, sub-octave vibranium bass, and soft-knee analog saturation.
- **👁️ Procedural Holographic HUD**: 60 FPS Marvel-style procedural visualizations on Ultron’s face that dynamically reflect your active task (`CODE`, `SEARCH`, `PURGE`, `GHOST`, `SENTRY`, `MATRIX`, `SONIC`, `COGNITION`).
- **🛡️ 51 Native Workstation Tools**: Complete workstation control including cyber network auditing, Ghost Pilot mouse/keyboard takeover, Git Forge DevOps, biometric Face ID sentry, and parallel sub-agent drone swarms.
- **💻 Cross-Platform Dominion**: Seamless operation across **Windows**, **macOS**, and **Linux**.

---

## 🍷 Master Sommelier Operator & Mentor-Portal Integration

This fork runs Ultron as **operator and voice** of the Master Sommelier project (HUD `main.py`, local LLM pool + Ollama fallback, Whisper STT, EdgeTTS).

- **Gateway + Mentor-Portal**: `gateway.py` + `mentor_portal.py` on `127.0.0.1:8010` (tailnet-only via `tailscale serve`).
- **Routes**: `GET /` welcome page (DE/EN, incl. `#setup` project & setup links), `/agb` terms, `/feedback` feedback transparency, `/mentor` mentor chat (signed HttpOnly session cookie, 12 h), `/mentor/code` code proposal form, `/chat` token chat, `/health`; `POST /mentor/login`, `/mentor/logout`, `/mentor/code`, `/ask`, `/dialog`.
- **Project & setup links**: the welcome page block `#setup` links the public Ultron repo (`https://github.com/John4-pixel2/Ultron`) and the private project repo (`https://github.com/John4-pixel2/master-sommelier-hybrid`, access via Boss) with clone/setup commands; `operator_ultron/` is a separate clone, not a submodule. There is no universal installer or `/CloneRepo` route — `setup.py` installs dependencies and `core/installer.py` fills gaps at launch.
- **Central tool policy & audit**: `core/tool_policy.py` classifies every tool call as `allow` / `confirm` / `deny` (unknown tools fail closed, HUD confirmation via `core/confirm.py`, catastrophic shell patterns denied), including Telegram slash commands and live/sync paths; decisions and results are hash-chained in `logs/ultron/tool_audit.jsonl` (`core/tool_audit.py`). Runtime policy, not an OS sandbox.
- **Project library, agent loop & links**: `core/project_library.json` + `actions/project_library.py` provide deterministic `search`/`list`/`open`/`locate` over verified project pages/endpoints (Mentor portal/gateway, Swarm dashboard, API, FreeLLM, legacy dashboards, Weinregal data, repos), scripts and venvs (`locate` scans `pyvenv.cfg` and resolves interpreters/start commands); `open` uses the native browser profile. `main.py` runs an iterative tool loop (max. 6 rounds) with `core/agent_memory.py` (`AgentRun` persistence, compacted observations, `Playbook`) and `actions/repo_bootstrap.py` (HUD-confirm, stack detection, install/test/health); `[CONFIRMATION_PENDING]` stops the loop and asks on the HUD. HTTPS links are clickable in the HUD (`ui.py`) and gateway/portal chats, and TTS strips URLs.
- **Decision Council (`decision_council`)**: read-only action for design/architecture/trade-off questions; consults architecture, UX, security, delivery and QA roles via real parallel LLM calls (FreeLLM pool first, Gemini/unified fallback), grounds them in the curated project knowledge, and returns per-expert pros/cons/risks/open questions plus a moderator recommendation. No files, Supabase or vector writes; allow-listed in `core/tool_policy.py`.
- **Developer Agency (`agency_delegate`)**: delegates concrete tasks to real roles (architect, backend/frontend dev, tester, security, devops, healer, analyst, optimizer, terminal/IDE). `mode=analyze` is read-only (parallel LLM reviews with optional repo context); `mode=execute` is confirm-gated in `core/tool_policy.py`, requires an explicit `repo_path`, writes complete file changes only inside that repo, blocks secrets/logs/`.git`/venvs and path traversal, runs Python syntax checks plus an explicit argv-style `verify_command`, and can repair once from real error output. Audit entries go through `logs/ultron/tool_audit.jsonl`.
- **Real swarm workers**: `/swarm` (`sommelier_swarm`) uses `src/ai/swarm/swarm_coordinator.py` + `swarm_worker.py`: parallel learning/technical/validation/integration workers read real non-sensitive repository files, optionally run an explicit argv-style `verify_command`, call a real LLM (FreeLLMAPI then Ollama, never simulation), and report structured results or honest failures. No canned quality scores; `EnhancedSwarmCommand` returns a failure message when workers fail. Tests: `tests/unit/test_swarm_real_workers.py`.
- **Auth**: `/ask` + `/dialog` require `X-Ultron-Token` (file `config/gateway_token`, chmod 600, gitignored — or env `ULTRON_GATEWAY_TOKEN`) or a mentor session cookie. Login is throttled (8 failures / 10 min); gateway is limited to 30 RPM/IP.
- **Mentor accounts**: `config/mentors.json` (PBKDF2-SHA256, chmod 600, gitignored):
  ```bash
  .venv/bin/python mentor_portal.py add <username> [--name "Display Name"]
  .venv/bin/python mentor_portal.py name <username> "First Last"
  .venv/bin/python mentor_portal.py passwd <username>
  .venv/bin/python mentor_portal.py list
  ```
- **Terms consent**: login requires accepting `../docs/MENTOR_NUTZUNGSBEDINGUNGEN.md` (DE, prevailing) or `../docs/MENTOR_TERMS_EN.md` (EN); each consent is logged to `../logs/mentor/agb_acceptances.jsonl` (UTC timestamp, user, language, version, SHA-256, file, IP, user-agent).
- **Addressing & language**: mentors are greeted and addressed as **“Master <display_name>”** (fallback “Master”); mentor sessions answer in the mentor's language (DE/EN via `lang` in request body or cookie/`Accept-Language`).
- **Invitation**: `config/mentor_invite.txt` (chmod 600, gitignored) holds URL, username and initial password — never commit or print; share password separately from the link.
- **Layered context + caching**: `core/project_briefing.md` is a compact project map (<1,500 chars); details live in `core/context/*.md` (`mentor_portal`, `swarm_approvals`, `auth_supabase`, `llm_language`, `masterschool`). The gateway always injects the map and loads up to two topic files matched by keyword scoring; files are cached in-process by mtime/size, stable context precedes volatile live state (provider-prefix-cache friendly). The HUD loads map + all topics.
- **QnA eval & tests**: `tests/golden_qna.json` holds golden questions (expected topics/facts + live keyword groups); `tests/test_context_gateway.py` covers map/topic limits, selection, cache, prompt order and eval scoring; `scripts/qna_eval.py --prompt-only` checks prompt coverage deterministically (also runs hourly in the root swarm cycle) and `--live` asks the running gateway (manual). Results go to `../logs/evals/qna_{prompt,live}_latest.json` and `qna_history.jsonl`; the dashboard shows scores and flags low coverage as simple OK approval proposals.
- **Run / stop / check gateway**: start with `cd operator_ultron && nohup .venv/bin/python gateway.py > /tmp/ultron_gateway.log 2>&1 &`; check `curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8010/health` (expect `200`); stop with `lsof -ti tcp:8010 | xargs kill`; verify with `lsof -ti tcp:8010 || echo "Port 8010 frei"`. Use `cd` (not `d`) and the full path `~/PycharmProjects/PythonProject10/operator_ultron` if you are not in the project directory. Restart after gateway/portal code changes so the old page does not keep running.
- **Tests**: `tests/test_hud_legend_sommelier.py` covers the legend overlay and the HUD checkbox (`force_sommelier` passed through); `tests/test_context_gateway.py` covers the gateway checkbox consulting the Master Sommelier via `/dialog` and the `/chat` wiring.
- **Command legend & grounded answers**: The legend is on the **web chat page `/chat`** in the browser — not in the HUD window (`main.py`), the mentor welcome page `/`, or `/mentor`: local `http://127.0.0.1:8010/chat`, via Tailscale `https://macbook-air-von-johannes.tailac9062.ts.net/chat`. It shows a collapsible legend beside the chat (below it on screens under 880 px — scroll down if needed): Chat (`/ask` vs. checkbox → `/dialog`), HUD (wake word, workspace modes, protocols, approvals), Telegram commands, security rules and a tool catalog per category with example utterances (destructive/unknown tools ask for HUD confirmation). Entry points: dashboard sidebar link “💬 Operator chat & command legend” (`/chat`), HUD header button “📖 LEGENDE” next to “🎙 VOICE” (scrollable popup inside the HUD window under the button, no browser needed; “Im Browser öffnen” opens `/chat`), and HUD Setup button “📖 COMMAND LEGEND”. Both web and HUD legends are rendered from `core/command_legend.py`. The checkbox “Master Sommelier befragen” exists in the gateway chat and in the HUD command input (forces `sommelier_ask` before answering). Project/QnA questions automatically consult the Master Sommelier knowledge base; the HUD falls back to `sommelier_ask` when a project question was answered without a tool call, and missing verified info is stated plainly instead of guessed. `core/prompt.txt` carries fixed workflow chains (project/QnA, testing/debug, Git/deploy, UI checks).
- **Memory & CPU footprint**: heavy optional libraries (`cv2`, `playwright`, `requests`, `dns`, `bs4`, `pyautogui`, `send2trash`, `pytesseract`, `youtube_transcript_api`, `bleak`, …) are lazy-loaded per action via `core/lazy.py` (`lazy_module` / `module_available`), `google.genai` is lazy in `main.py`, and `pynvml` is skipped on macOS (HUD shows GPU `N/A`). The HUD loads Whisper only on the first utterance and unloads it after `ULTRON_STT_IDLE_UNLOAD_SEC` seconds of inactivity (default `300`, `gc.collect()`), so an idle HUD does not keep the model resident; `HudCanvas` paints ~15 FPS idle / ~30 FPS active and stops stepping while hidden or minimised. Runbook details: `../docs/ULTRON_OPERATOR.md`.
- **Full operations runbook**: `../docs/ULTRON_OPERATOR.md`.

### 👤 Author & Contact

The **Master Sommelier × Ultron** operator/Mentor-Portal integration in this fork was created by **Johannes Schreiber** ([GitHub @John4-pixel2](https://github.com/John4-pixel2), [LinkedIn](https://www.linkedin.com/in/johannes-schreiber-23ba452bb/)).

Want to work with the live system, collaborate, or give feedback? Reach out via GitHub or LinkedIn. The upstream Ultron base is [AbuZar-Ansarii/Ultron](https://github.com/AbuZar-Ansarii/Ultron) (MIT).

---

## 🚀 Quick Start

### 1. Clone & Install
```bash
git clone https://github.com/John4-pixel2/Ultron.git
cd "Ultron"
python3.13 -m venv .venv
source .venv/bin/activate
python setup.py
```
`setup.py` installs the cross-platform dependencies and Playwright browsers (Python 3.11–3.13 tested). Upstream project: `https://github.com/AbuZar-Ansarii/Ultron`.

### 2. Configure API Key
Create or edit `config/api_keys.json` with your free [Google Gemini API Key](https://aistudio.google.com/app/apikey) (or copy from `config/api_keys.json.example`):
```json
{
  "gemini_api_key": "YOUR_GEMINI_API_KEY",
  "provider": "gemini",
  "model": "models/gemini-2.0-flash-exp",
  "ultron_voice_warp": true,
  "voice_warp_intensity": 0.55
}
```

### 3. Launch Ultron
```bash
python main.py
```

---

## 🌌 The 6 God-Tier Superhuman Capabilities

### 1. Project Prometheus (Autonomous Self-Evolution & Tool Creation)
* **File**: `actions/self_evolution.py`
* **Trigger Phrases**: *"Ultron, create a tool to track crypto prices"*, *"Synthesize a tool for X"*, *"Evolve capability Y"*
* Ultron writes new Python tool code, verifies static AST syntax, compiles bytecode (.pyc), validates against security heuristics, writes to `actions/` or `plugins/`, and hot-loads it into active memory without needing an application restart.

### 2. Project Chronos (Predictive Proactive Engine & Overdrive Watchdog)
* **File**: `actions/chronos_predictive.py`
* **Trigger Phrases**: *"Ultron, status briefing"*, *"Ultron, engage overdrive mode"*, *"What should I do next?"*
* Runs a background context watchdog that monitors active windows, GPU/CPU thermals, and work duration. Auto-engages Windows High Performance power scheme and clears memory working sets during games/renders, while watching for developer fatigue.

### 3. Project Minority (Touchless Spatial Gestural Mind-Control)
* **File**: `actions/gesture_control.py`
* **Trigger Phrases**: *"Ultron, activate gesture control"*, *"Enable touchless mode"*
* Uses pure OpenCV YCrCb skin segmentation and convex hull defect topology at 30 FPS (~2.2% CPU):
  * **Open Palm** (`🖐️`): Wakes Ultron & arms listening mode.
  * **Fist Clench** (`✊`): Triggers emergency workstation screen lock.
  * **Swipe Right / Left** (`👉` / `👈`): Next / Previous media track.
  * **Peace Sign** (`✌️`): Toggles media Play / Pause.
  * **Hand Up / Down**: Dynamically adjusts master system volume.

### 4. Project Cerebro (Infinite Neural Memory Vector Graph / Local RAG)
* **Files**: `memory/cerebro_graph.py` & `actions/cerebro_memory.py`
* **Trigger Phrases**: *"Ultron, recall my flight details"*, *"Remember that I prefer dark mode"*, *"Show connections for Project Ultron"*
* Maintains an encrypted SQLite knowledge graph pairing concept nodes and weighted directed edges with L2-normalized cosine vector embeddings. Supports semantic fuzzy search even when exact words differ (e.g. querying *"plane tickets"* finds *"IndiGo 6E-204 to Mumbai"*).

### 5. Project Genesis (Full IoT Smart Room Dominion)
* **File**: `actions/iot_overlord.py`
* **Trigger Phrases**: *"Ultron, set room to crimson alert"*, *"Turn room lights to coding cyan"*, *"Lockdown protocol"*
* Synchronizes smart lighting via Home Assistant with atmospheric presets:
  * `crimson`: Crimson Red Alert strobe on perimeter sentry breach.
  * `cyan`: Cyberpunk matrix cyan for deep code engineering.
  * `amber`: Warm amber focus illumination for relaxation.
  * `stealth`: Complete room luminaire blackout.
  * `daylight`: 6500K crisp daylight for daytime overdrive.

### 6. Project Deep-Vocal (Offline Neural Voice & James Spader DSP Warp Engine)
* **Files**: `core/tts.py` & `actions/voice_matrix.py`
* **Trigger Phrases**: *"Ultron, test voice chassis"*, *"Set voice warp intensity to 70%"*
* Authentic Marvel Cinematic Universe robotic vocal modulation:
  * Dual-stage metallic comb filters (8.5ms vocal tract + 13.2ms chassis reflections).
  * Sub-octave harmonic underlay (60-110 Hz vibranium bass fundamental).
  * Soft-knee analog tape saturation for signature James Spader mechanical rasp.
  * Offline fallback synthesis via Windows SAPI5 + Miniaudio float32 pipeline.

---

## ⚡ Workspace Matrix (Mood & Intent Triggers)

Ultron natively understands both natural English and casual Hinglish phrasing:

| Mode / Intent | Example Spoken Trigger (English & Hinglish) | Autonomous Workstation Orchestration | HUD Mode |
| :--- | :--- | :--- | :--- |
| **Coding** | *"Ultron, I feel like coding today"*<br>*(or "Ultron, aaj mere coding ka man hai")* | Opens VS Code & Terminal into active project directory, GitHub portal, lo-fi audio stream, 35% volume, focus lighting. | `CODE` |
| **Gaming** | *"Ultron, turn on gaming mode"*<br>*(or "Ultron, gaming mode on karo")* | Launches Steam & Discord, un-mutes 70% audio, 95% display brightness, Crimson Red combat alert lighting, Overdrive power plan. | `MATRIX` |
| **Research** | *"Ultron, I need to study and research"*<br>*(or "Ultron, aaj padhai karni hai")* | Opens Notion/Obsidian, arXiv, Google Scholar, 25% calm acoustics, warm amber lighting, DND mode. | `SEARCH` |
| **Cyber Audit** | *"Ultron, cyber security audit mode"*<br>*(or "Ultron, security scan shuru karo")* | Launches developer terminal, executes network vulnerability & port audit, tactical sentry radar. | `SENTRY` |
| **Chill / Cinema** | *"Ultron, chill mode / let's watch a movie"*<br>*(or "Ultron, movie dekhni hai")* | Launches Netflix/YouTube/VLC, dims display (45%), sets immersive audio (55%), cinema low-light. | `SONIC` |
| **Creative Studio** | *"Ultron, video editing setup"*<br>*(or "Ultron, content creation mode")* | Launches CapCut/Premiere/Blender, YouTube Studio dashboard, 50% monitor audio, balanced studio lighting. | `CODE` |

---

## 🗂️ Project Architecture

```
Ultron/
├── main.py                   # Master event loop, Gemini Live session & tool dispatcher
├── ui.py                     # PyQt6 holographic HUD, waveform & animated avatar
├── requirements.txt          # Universal cross-platform dependencies
├── core/
│   ├── task_animator.py      # 60 FPS procedural Marvel task animations (11 categories)
│   ├── tts.py                # James Spader DSP vocoder, EdgeTTS & offline SAPI5 engine
│   ├── action_loader.py      # Dynamic action discovery & runtime hot-reloader
│   ├── plugin_loader.py      # Drop-in plugin loader & UI configurator
│   ├── llm_client.py         # Multi-provider LLM connector (Gemini, Ollama, OpenAI)
│   └── prompt.txt            # MCU Ultron James Spader prime directive & bilingual protocols
├── actions/                  # 51 Auto-discovered native workstation actions
│   ├── self_evolution.py     # Project Prometheus: Autonomous code synthesis & hot-reloader
│   ├── chronos_predictive.py # Project Chronos: Predictive context & gaming overdrive
│   ├── gesture_control.py    # Project Minority: Touchless OpenCV webcam hand-tracking
│   ├── cerebro_memory.py     # Project Cerebro: Infinite Neural Memory Vector Graph RAG
│   ├── iot_overlord.py       # Project Genesis: Smart home lighting & room dominion
│   ├── voice_matrix.py       # Project Deep-Vocal: James Spader DSP modulation telemetry
│   ├── web_autopilot.py      # Web flight booking prep & multi-step browsing
│   ├── sentry_protocol.py    # Perimeter lockdown & mobile breach broadcast
│   └── drone_swarm.py        # Parallel sub-agent worker swarm & 3D HUD telemetry
├── memory/
│   ├── cerebro_graph.py      # SQLite Knowledge Graph & L2 Cosine Vector Engine
│   ├── cerebro_graph.db      # Neural graph database with entities, edges & embeddings
│   ├── workspace_presets.json# Presets for coding, gaming, study, chill, & cyber modes
│   └── workspace_recall.db   # FTS5 neural memory database (local & encrypted)
└── config/
    ├── api_keys.json.example # Safe configuration template
    └── api_keys.json         # API keys and provider preferences (git-ignored)
```

---

## 🛠️ Complete Tools & Capabilities Registry (51 Active Actions)

Ultron comes equipped with **51 auto-discovered native tools**, categorized below:

### 1. God-Tier Superhuman Powers (Projects Prometheus, Chronos, Minority, Cerebro, Genesis, Deep-Vocal)
| Tool Name | Action File | Description |
| :--- | :--- | :--- |
| **`self_evolution`** | `actions/self_evolution.py` | **Project Prometheus**: Synthesizes, compiles, and hot-loads new Python actions directly into memory without restarting. |
| **`chronos_predictive`** | `actions/chronos_predictive.py` | **Project Chronos**: Anticipatory context briefings, gaming/render overdrive mode, and developer fatigue watchdog. |
| **`gesture_control`** | `actions/gesture_control.py` | **Project Minority**: Touchless OpenCV webcam hand-tracking (Open Palm, Fist Clench, Swipe, Volume Up/Down). |
| **`cerebro_memory`** | `actions/cerebro_memory.py` | **Project Cerebro**: Infinite Neural Memory Vector Graph & Local RAG with L2-normalized cosine similarity. |
| **`iot_overlord`** | `actions/iot_overlord.py` | **Project Genesis**: Full room lighting dominion (Crimson Red Alert, Matrix Cyan, Warm Amber, Stealth Blackout). |
| **`voice_matrix`** | `actions/voice_matrix.py` | **Project Deep-Vocal**: James Spader MCU Ultron robotic DSP warp engine, vocoder tuning, and offline vocal synthesis. |

### 2. Workspace Matrix & Multi-Monitor Command
| Tool Name | Action File | Description |
| :--- | :--- | :--- |
| **`workspace_matrix`** | `actions/workspace_matrix.py` | Mood-aware orchestrator: sets up IDE, terminal, browser portals, volume, brightness, and IoT lights. |
| **`war_room`** | `actions/war_room.py` | Multi-monitor matrix: maps physical displays, positions windows across screens, cyber telemetry stream. |
| **`desktop_control`** | `actions/desktop.py` | Desktop and taskbar operations: organize desktop files, window placement, minimization, and cleanup. |
| **`macro_protocol`** | `actions/macro_protocol.py` | Vibranium protocol engine: executes complex multi-step automated chained routines. |

### 3. Cyber Security, Sentry & Defense
| Tool Name | Action File | Description |
| :--- | :--- | :--- |
| **`network_auditor`** | `actions/network_auditor.py` | Full cyber audit: listening ports, active connections, SSL/TLS certificates, DNS benchmarks, security score. |
| **`network_scanner`** | `actions/network_scanner.py` | LAN perimeter surveillance: IP/MAC discovery, Wi-Fi telemetry, port probing, network speed/latency test. |
| **`airspace_sentinel`** | `actions/airspace_sentinel.py` | Over-the-air RF scanner: inspects nearby Bluetooth Low Energy (BLE) peripherals and Wi-Fi beacons. |
| **`sentry_protocol`** | `actions/sentry_protocol.py` | Workstation surveillance: webcam face/motion tracking, spoken intruder warnings, Telegram alert dispatch. |
| **`biometric_sentinel`** | `actions/biometric_sentinel.py` | Biometric Face ID: face enrollment, live facial verification, unauthorized intruder lockout. |

### 4. Hands-Free Automation & Ghost Pilot
| Tool Name | Action File | Description |
| :--- | :--- | :--- |
| **`ghost_pilot`** | `actions/ghost_pilot.py` | Autonomous mouse/keyboard driver: organic cubic Bézier mouse gliding and human cadence typing. |
| **`computer_control`** | `actions/computer_control.py` | Direct computer control: click, type, press shortcuts, capture screens, and manage active windows. |
| **`computer_settings`** | `actions/computer_settings.py` | System settings: volume level, screen brightness, Wi-Fi state, and display settings. |
| **`system_command`** | `actions/system_command.py` | Terminal automation: executes PowerShell, Command Prompt, or Bash commands safely with output capture. |
| **`system_utility`** | `actions/system_utility.py` | System health utilities: lock workstation, sleep PC, empty Recycle Bin, battery & network IP checks. |
| **`process_manager`** | `actions/process_manager.py` | Task manager: inspect active processes, bring windows to front, and terminate tasks by name or PID. |

### 5. DevOps, Development & Neural Memory
| Tool Name | Action File | Description |
| :--- | :--- | :--- |
| **`workspace_recall`** | `actions/workspace_recall.py` | Local SQLite FTS5 semantic memory: recall past notes, commands, copied code snippets, and tasks. |
| **`git_sentinel`** | `actions/git_sentinel.py` | Git Forge assistant: git status, diff summaries, automated AI conventional commits, branch management. |
| **`dev_agent`** | `actions/dev_agent.py` | Autonomous software engineer: multi-file codebase analysis, architectural planning, code modification. |
| **`decision_council`** | `actions/decision_council.py` | Parallel LLM expert council (architecture, UX, security, delivery, QA): structured trade-offs, open questions and moderator recommendation grounded in project knowledge. |
| **`agency_delegate`** | `actions/agency_delegate.py` | Developer agency bridge: read-only parallel role reviews (`analyze`) or HUD-confirmed repo implementation (`execute`) with secret/path guards, Python syntax check, explicit verification and repair loop. |
| **`code_helper`** | `actions/code_helper.py` | Code debugger: explains algorithms, identifies syntax errors, and provides optimized code solutions. |
| **`cloud_watchtower`** | `actions/cloud_watchtower.py` | Server fleet & DevOps monitor: SSH ping, HTTP/HTTPS endpoint uptime checks, GitHub activity watching. |

### 6. Web Intelligence & Autonomous Recon
| Tool Name | Action File | Description |
| :--- | :--- | :--- |
| **`web_autopilot`** | `actions/web_autopilot.py` | Autonomous browser concierge: multi-step web browsing, flight booking prep, product dossier extraction. |
| **`web_search`** | `actions/web_search.py` | Grounded search: multi-mode Google Grounded and DuckDuckGo search (news, research, price, compare). |
| **`browser_control`** | `actions/browser_control.py` | Playwright browser driver: opens URLs, switches tabs, scrolls, clicks, and inputs form data. |
| **`bounty_hunter`** | `actions/bounty_hunter.py` | Autonomous e-commerce intelligence: tracks price drops, product availability, and discount alerts. |
| **`flight_finder`** | `actions/flight_finder.py` | Travel intelligence: scans airline routes, ticket fares, flight schedules, and connection options. |
| **`drone_swarm`** | `actions/drone_swarm.py` | Background sub-agent swarms: parallel headless workers for deep research, crypto tickers, and hardware sentries. |

### 7. Vision, Audio Matrix & Telepathy
| Tool Name | Action File | Description |
| :--- | :--- | :--- |
| **`screen_mind_read`** | `actions/screen_processor.py`| Real-time screen analysis: captures active display context, OCR text, and diagrams via Gemini Vision. |
| **`optical_hud`** | `actions/optical_hud.py` | Computer vision & OCR: inspects live screen content, triages compiler error tracebacks, parses UI text. |
| **`omni_telepathy`** | `actions/omni_telepathy.py` | Phone bridge: shared clipboard synchronization, remote phone screen camera feed, mobile telemetry. |
| **`audio_matrix`** | `actions/audio_matrix.py` | Procedural MCU soundboard: synthesizes repulsor charges, Red Alert sirens, sub-bass drops, and sonar pings. |
| **`media_controller`** | `actions/media_controller.py` | Universal media playback: play, pause, next track, previous track, stop, and volume controls. |
| **`video_player`** | `actions/video_player.py` | In-HUD media playback: renders local video files and direct media streams where the avatar sits. |
| **`youtube_video`** | `actions/youtube_video.py` | YouTube player: stream resolution, audio/video synchronization, and original audio dub tracking. |
| **`meeting_scribe`** | `actions/meeting_scribe.py` | Audio recorder: captures meetings in background, transcribes audio, and generates executive debriefs. |

### 8. Mobile Bridge, Communications & System Utilities
| Tool Name | Action File | Description |
| :--- | :--- | :--- |
| **`android_bridge`** | `actions/android_bridge.py` | Android ADB & Fastboot: battery specs, device mirroring via scrcpy, DND toggling, recovery rebooting. |
| **`send_message`** | `actions/send_message.py` | Messaging bridge: composes and sends instant messages via WhatsApp Web and Telegram. |
| **`weather_report`** | `actions/weather_report.py` | Atmospheric reports: live weather conditions, humidity, wind speeds, and forecasts. |
| **`game_updater`** | `actions/game_updater.py` | Gaming client companion: monitors Steam and launcher updates, patch notes, and downloads. |
| **`open_app`** | `actions/open_app.py` | Application launcher: cross-platform alias mapping for dozens of applications and binaries. |
| **`file_controller`** | `actions/file_controller.py` | File management: move, copy, rename, delete files with undo support, and download files directly via URL. |
| **`file_processor`** | `actions/file_processor.py` | Document reader: parses PDF, Word (.docx), PowerPoint (.pptx), and text files; describes/OCRs/analyzes images locally via Apple Vision/Tesseract + Pillow incl. color style, accents and text-layout facts (`describe`/`ocr`/`style`/`colors`; Gemini optional). |
| **`clipboard_control`** | `actions/clipboard_control.py` | System clipboard utility: inspects, replaces, pastes, and clears system clipboard contents. |
| **`purge_protocol`** | `actions/purge_protocol.py` | Disk cleaner: safely audits and purges temporary files, crash dumps, compiler caches, and the Recycle Bin. |
| **`reminder`** | `actions/reminder.py` | Scheduled notifications: integrates with Windows Task Scheduler, macOS LaunchAgent, and Linux systemd. |
| **`quick_timer`** | `actions/quick_timer.py` | Countdown timers: background spoken countdowns with voice completion alerts. |

---

## 🔒 Privacy & Security

- **100% Local Execution**: All memories, terminal actions, filesystem operations, and presets remain strictly on your local machine.
- **Protected Actions**: Irreversible system commands (shutdown, reboot, network disconnect) require explicit on-screen confirmation.
- **Credential Safety**: Private keys in `config/api_keys.json` and biometric embeddings are strictly git-ignored.

---

## 📄 License

This project is licensed under the **MIT License**.
