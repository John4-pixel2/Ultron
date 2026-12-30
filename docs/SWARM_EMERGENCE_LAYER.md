# 🧬 Schwarm-Emergenz-Layer (Stufe 1)

**Stand:** 2026-12-30
**Ziel (Option C):** Unified Orchestrator/Registry, Outcome-Feedback und Stigmergie im aktiven Schwarm verdrahten – ohne den bestehenden Freigabe-/Audit-Pfad zu umgehen.

## Architektur (Ist-Stand nach Stufe 1)

```
launchd com.sommelier.swarm (stündlich)
        │
        ▼
scripts/run_swarm_cycle.py
        │  instanziiert
        ▼
swarm/unified_orchestrator.py  ──►  swarm/registry.py
   │  (ein Einstiegspunkt)            └─ logs/swarm/agent_registry.json (Snapshot, swarm-registry/v1)
   │
   ├─► swarm/orchestrator.py (SelfImprovingSwarm, unverändert):
   │      Observer → Analyst → Proposer → [Decision-Feedback + Outcome-Priors
   │      + 🕸️ Stigmergie-Priors] → Validator → Executor → Librarian
   │
   ├─► swarm/outcomes.py  (24 h / 7 d Checks → evaluate_due_outcomes)
   │      └─► swarm/stigmergy.py: record_outcome_signals()
   │              └─ pattern_signal-Marker in data/swarm_stigmergy.json
   │                 (improved = +1, regressed = -1; Stärke/Decay/TTL 7 d)
   │
   ├─► Kanäle (read-only):
   │      ├─ Dashboard :8501 – Abschnitt „🧬 Emergenz-Layer“ (Registry + Marker)
   │      └─ Telegram /swarm – letzter Lauf, offene Freigaben, Top-Marker
   │
   └─► logs/swarm/latest.json + cycle_*.json: + "registry", "stigmergy"
```

## Registry-Schema (`swarm-registry/v1`)

`swarm/registry.py` deklariert aktive Rollen/Kanäle statisch (keine Secrets, keine Seiteneffekte beim Lesen):

| Feld | Bedeutung |
|---|---|
| `id` | stabiler Slug, z. B. `swarm.observer` |
| `name` | Anzeigename |
| `role` | `observer`, `analyst`, `proposer`, `validator`, `executor`, `librarian`, `learner`, `feedback`, `advisor`, `memory`, `channel`, `orchestrator` |
| `layer` | `swarm`, `feedback`, `memory`, `channel` |
| `capabilities` | Liste der Fähigkeiten |
| `module` / `attr` | Fundstelle in Code |
| `requires_approval` | `true` nur für schreibende Rollen wie `swarm.executor` |
| `writes` | berührte Speicher/Dateien |
| `description` | Kurzbeschreibung |

Snapshot: `logs/swarm/agent_registry.json` (wird zu Beginn jedes Zyklus atomar geschrieben).

## Stigmergie-Protokoll (`data/swarm_stigmergy.json`)

Gemeinsames Umgebungsgedächtnis statt direkter Agent-zu-Agent-Aufrufe:

- **Marker-ID:** `<kind>::<key>`; Stufe 1 nutzt `kind = pattern_signal`, `key = <pattern_type>`.
- **Value:** `{ "score": ±1, "outcome": "improved|regressed", "proposal_id", "proposal_title", "check": "24h|7d" }`.
- **Stärke:** Start 1,0; erneutes Ablegen erhöht um `0,5 × Zusatz` (max. 2,0).
- **Verfall:** `expires_at` = jetzt + 7 Tage; abgelaufene Marker werden beim Zyklusstart entfernt (`clear_expired`).
- **Wirkung (`apply_stigmergy_priors`):** Faktor `1 + 0,1 × score × strength`, begrenzt auf `[0,75; 1,25]`. Negativer Faktor senkt `expected_roi` und erzwingt `human_approval_required = True` (wie Outcome-Priors). Positive Signale heben den ROI.
- **Lesen:** Orchestrator (vor Validierung), Dashboard, Telegram `/swarm` (read-only).

## Kanäle (Prototyp, read-only)

- **Dashboard :8501** (`scripts/swarm_dashboard.py`, Übersicht-Tab):
  - „🧬 Emergenz-Layer (Registry & Stigmergie)“: Registry-Snapshot (Rollen, Layer, Fähigkeiten, Freigabepflicht) und aktive Marker (Art, Schlüssel, Stärke, Signal, Quelle, Zeitstempel).
  - „🗂️ Dienste & Ports (Projekt-Bibliothek, read-only)“: liest `operator_ultron/core/project_library.json`, zeigt Dienst, Art, Status (🟢 online / ⚪ offline via kurzem Health-Probe auf `urls.health` bzw. `url`, Timeout 0,5 s), URL und Beschreibung; Buttons öffnen die lokale URL im Browser.
  - Der Katalog enthält u. a. Mentor-Portal `:8010`, Dashboard `:8501`, API `:8000`, FreeLLM `:3001`, Ollama `:11434` (`/api/tags`), Legacy-Dashboards `:8502`–`:8504` und GitHub-Repos.
- **Telegram** (`operator_ultron/core/telegram_bot.py`): read-only Befehle `/swarm` (Alias `/emergenz`, `/emergence`) liefern letzter Lauf (Status, Verbesserungen, Dauer, Startzeit), offene Freigaben und Top-3 der aktiven Stigmergie-Marker. Keine Schreib- oder Freigabeaktion; derselbe Chat-ID-Auth-Gate wie alle Telegram-Befehle. `/help` listet `/swarm`.
- **Doku/Beispiele/Tests**: `tests/unit/test_swarm_emergence.py`, `operator_ultron/tests/test_telegram_swarm.py`, `operator_ultron/tests/test_project_library.py`.

## Sicherheitsgrenzen (unverändert)

- Keine automatische Ausführung ohne menschliche Freigabe: `swarm.executor` bleibt `requires_approval=true`; Freigaben nur über HUD/Dashboard (`core/confirm.py` / `approve/reject`).
- Marker enthalten keine Secrets/Pfade Inhalte, nur Pattern-Typen, Scores, Zeitstempel.
- Schreibzugriffe auf `data/swarm_stigmergy.json` und `logs/swarm/agent_registry.json` sind atomar (tmp + replace).
- Telegram `/swarm` ist read-only und nutzt denselben Chat-ID-Auth-Gate wie alle Telegram-Befehle.

## Nächste Ausbaustufen (noch offen)

1. Weitere Stigmergie-Quellen: Mentor-Feedback-Topics, abgelehnte Freigaben als `avoid_topic`-Marker (Entlastung von `decision_feedback`).
2. Registry dynamisch aus Instanzen prüfen (Health/Last-Seen statt statischer Liste).
3. Outcome-Feedback vertiefen: mehrere Signale je Pattern (gewichteter Mittelwert/Recency) statt letztem Wert.
4. Tests in CI unter pytest (lokal derzeit via `venv_ai_core/bin/python -m unittest`).
