# 🧪 Tool-Evolution — Strategischer Testplan

**Stand:** 2026-12-30
**Status:** Lab-only, keine Produktionsintegration, keine automatische Übernahme von Kandidaten.
**Bezug:** `scripts/tool_evolution_lab.py`, `tests/unit/test_tool_evolution_lab.py`, `logs/lab/tool_evolution_latest.json`.

## 1. Ziel

Systematisch prüfen, ob ein externer/nativer Tool-Kandidat (z. B. ein kleiner
Blood-Micro-Worker) reale Hotpaths im Projekt messbar beschleunigt, ohne
Verhalten, Sicherheit oder Nachvollziehbarkeit zu verschlechtern. Der Lab-Harness
misst und bewertet nur; er ändert keine Produktionsdateien und integriert nichts
automatisch.

**Leitfrage:** Gibt es einen konkreten, ausreichend teuren, zustandslosen Pfad
(> 5 ms p95), für den ein Kandidat 100 % Parität und mindestens 2× Speedup bei
mindestens 10 ms Ersparnis erreicht — und ist er sicher genug für einen
menschlich freigegebenen Shadow-Test?

## 2. Hypothesen

| ID | Hypothese | Prüfung |
|---|---|---|
| H1 | Bestehende In-Process-Hotpaths (Policy, Audit-Sanitizing, Titelähnlichkeit) sind bereits im Sub-Millisekunden-Bereich. | `collect_hotpaths()`: p95 < 5 ms ⇒ CLI-/Native-Ersatz bringt hier nichts. |
| H2 | Ein nativer CLI-Kandidat kann einen Python-CLI-Baseline-Pfad bei identischem stdin→JSON-Vertrag deutlich beschleunigen. | Parität auf allen 4 Samples + p95-Speedup ≥ 2× + ≥ 10 ms Ersparnis. |
| H3 | Frühe Blood-Kandidaten sind nur für kleine, zustandslose Worker mit minimalen Capabilities geeignet. | Capability-/Scanner-Prüfung, keine Secrets in Argumenten/Reports, keine Krypto-/TLS-Abhängigkeit. |
| H4 | Eine spätere Integration ist nur als Shadow-Test nach menschlicher Freigabe und mit Outcome-Kontrolle verantwortbar. | HUD-/Swarm-Freigabe, 24h/7d-Outcome, Rollback-Pfad. |

## 3. Scope

**In Scope**
- Reproduzierbarer, read-only Lab-Harness mit klaren Gates.
- Vertrags-Parität (stdin-Text → JSON `{ok, chars, lines}`) zwischen Python-Baseline und Kandidat.
- Latenzmessung (p50/p95/mean/min/max) und Gate-Entscheidung.
- In-Process-Baseline der bestehenden Hotpaths.
- Sichere Report-Ausgabe unter `logs/lab/` ohne Kandidaten-Argumente (Secret-Schutz).
- Unit-Tests für Vertrag, Gates, Report und Fehlerfälle.

**Out of Scope (vorerst)**
- Produktionsintegration, Auto-Deploy oder Auto-Commit von Kandidaten.
- Ersatz von LLM-, Netzwerk-, Krypto-/TLS- oder zustandsbehafteten Pfaden.
- Blood-Toolchain als Systemvoraussetzung.
- Änderungen an bestehenden Docker-Containern, Supabase-Migrationen oder Freigaben.

## 4. Phasen & Entscheidungspunkte

| Phase | Inhalt | Exit-Kriterium |
|---|---|---|
| 0 — Baseline | QnA-Prompt-Eval, In-Process-Hotpaths, Gateway-Import/Prompt-Baseline messen. | Werte dokumentiert; keine Regression. |
| 1 — Harness | `tool_evolution_lab.py` + Unit-Tests; Report atomar nach `logs/lab/`. | `py_compile` + 4/4 Tests grün; Report enthält keine Argumente/Secrets. |
| 2 — Kandidat | Kandidat gegen Python-CLI-Baseline laufen lassen; Parität + Latenz + Gate. | `candidate_for_shadow` nur bei Parität + Speedup ≥ 2× + Savings ≥ 10 ms; sonst `reject_*`. |
| 3 — Shadow | Kandidat nur lesend/parallel zu einem klar abgegrenzten CLI-Pfad, hinter menschlicher Freigabe; Produktionsantwort kommt weiter aus Python. | Keine Verhaltensabweichung; Latenzgewinn bestätigt; Abbruch jederzeit möglich. |
| 4 — Canary | Kleiner, explizit freigegebener Anteil eines nicht-kritischen Pfads; Fallback auf Python bei Fehler. | Fehlerrate/Parität stabil; keine Security-Findings. |
| 5 — Outcome | 24h/7d-Outcome-Check (`swarm/outcomes.py`), Entscheidung behalten oder zurückrollen. | Messbarer Nutzen ohne Qualitätsverlust; sonst Rollback. |

**Aktueller Stand:** Phase 0–2 abgeschlossen. Der Vertragstest liefert
`candidate_for_shadow` nur für den isolierten stdin→JSON-Test; die
Capability-Prüfung (Abschnitt 7.1) und die realen Prozess-Messungen
(Abschnitt 7.2) zeigen: **keine Produktionsintegration, kein Shadow-Test für
reale Pfade.** Der Kandidat liegt nur temporär unter `/tmp` und ist keine
Projektabhängigkeit.

## 5. Gates (verbindlich)

Ein Kandidat darf **nur** in Phase 3 (Shadow) betrachtet werden, wenn alle
folgenden Kriterien erfüllt sind:

1. **Parität:** 100 % Übereinstimmung mit `baseline_contract()` auf allen
   `CONTRACT_SAMPLES`; keine Timeouts/Nonzero-Exits.
2. **Messbarer Gewinn:** p95-Speedup ≥ 2.0× **und** p95-Ersparnis ≥ 10 ms
   gegenüber dem Python-CLI-Baseline im selben Lauf.
3. **Relevanter Pfad:** Der Zielpfad ist ein echter, ausreichend teurer
   CLI-/Prozesspfad (> 5 ms p95). In-Process-Pfade unter 5 ms werden **nicht**
   durch CLI-Worker ersetzt (`all_below_cli_gate`).
4. **Sicherheit & Capabilities:** minimale Capabilities (kein unnötiger
   Netzwerk-/Datei-/Prozesszugriff), keine Secrets in Argumenten, Reports oder
   Logs; `_command_label()` speichert nur Executable-Basename + `argc`.
5. **Toolchain-Vertrauen:** Version gepinnt, Herkunft/Provenance nachvollziehbar,
   Scanner-/Lint-Befund dokumentiert; keine ungeprüften Krypto-/TLS-Pfade.
6. **Regression:** bestehende Unit-Tests und `qna_eval.py --prompt-only`
   (100 % Golden QnA) bleiben grün.
7. **Menschliche Freigabe:** Shadow/Canary nur über HUD-/Swarm-Freigabe
   (`core/confirm.py`), nie automatisch. Rollback-Pfad ist vorab benannt.

**Abbruchkriterien (Stop):** Paritätsabweichung, Secret im Report/Log,
unerwartete Capabilities, Timeout/Flakiness, Outcome-Regression oder fehlende
menschliche Freigabe.

## 6. Befehle

```bash
# Syntax + Unit-Tests des Lab-Harness
venv_ai_core/bin/python -m py_compile scripts/tool_evolution_lab.py
venv_ai_core/bin/python -m unittest tests.unit.test_tool_evolution_lab -v

# Baseline ohne Kandidat (nur Hotpaths + Python-CLI, Report nach logs/lab/)
venv_ai_core/bin/python scripts/tool_evolution_lab.py

# Kandidat prüfen (Beispiel: lokaler Blood-Micro-Worker; Pfad nur temporär)
venv_ai_core/bin/python scripts/tool_evolution_lab.py \
  --candidate-cmd "/tmp/blood_lab.93GuTO/work/mini_worker/mini_worker"

# Kandidat + reale Projekt-Prozesspfade messen (launchctl, qna_eval)
venv_ai_core/bin/python scripts/tool_evolution_lab.py \
  --candidate-cmd "/tmp/blood_lab.93GuTO/work/mini_worker/mini_worker" \
  --process-probes --process-iterations 5

# Report ansehen / JSON auf stdout, ohne zu schreiben
venv_ai_core/bin/python scripts/tool_evolution_lab.py --no-write --json

# Golden-QnA-Prompt-Eval als Regressionscheck
cd operator_ultron && .venv/bin/python scripts/qna_eval.py --prompt-only
```

Report: `logs/lab/tool_evolution_latest.json` (atomar geschrieben; nur
Lab-Ergebnis, keine Produktionsänderung).

## 7. Gemessene Baseline (2026-12-30)

- **Hotpaths (p95):** `tool_policy_allow` 0.0038 ms, `tool_policy_confirm`
  0.0202 ms, `tool_audit_sanitize` 0.0270 ms, `decision_title_similarity`
  0.0823 ms; alle < 5 ms ⇒ `all_below_cli_gate = true`.
- **CLI-Vertragstest:** Python-Baseline p95 761.68 ms (venv-Start), Blood
  `mini_worker` p95 38.84 ms; Parität 4/4, Speedup **19.61×**, Ersparnis
  **722.84 ms** ⇒ Gate `candidate_for_shadow` (nur Laborbefund).
- **Golden QnA:** `qna_eval.py --prompt-only` 100 % (11/11), ca. 116 ms
  Eval-Dauer (vorheriger Lauf ca. 341 ms); kein Produktionspfad durch den
  Lab-Harness verändert.

## 7.1 Capability-Prüfung Blood-Kandidat (2026-12-30)

- **Deklaration (`main.blood`):** `needs { std.sys.Stdio }`, `fails {
  std.sys.IoError, std.sys.Malformed }`; keine Datei-, Netzwerk-, Prozess- oder
  Umgebungszugriffe. `blood check` → `ok`, `blood test` → 1/1 ausgeführt/bestanden.
- **Scanner (`blood-scanner 0.17.0`, Regeln 2.7.0) auf `mini_worker_clean`:**
  Score **84/100 (B)**, Gate **clear**, Confidence **high**; Security 31/31,
  Authority 14/14, Package Conformance 17/21, Provenance 5/5; 1 medium
  (`TOOLCHAIN_UNPINNED`), 3 low (`LICENSE_MISSING`, `README_MISSING`,
  `SECURITY_MD_MISSING`). Capabilities: Paket `mini_worker` nutzt nur `Stdio`,
  `dependencies=[]`, `native=[]`.
- **Mit eingechecktem Binary (`mini_worker/`):** Score 81/100 (B), Medium
  `NATIVE_BINARY_COMMITTED` zusätzlich. Binary: Mach-O 64-bit arm64, `otool -L`
  nur `/usr/lib/libSystem.B.dylib`; keine Socket-/Netzwerk-Symbole in `strings`.
- **Fazit:** Ehrlicher, kleiner Stdio-Worker ohne Prozess-/Datei-Capabilities.
  Er kann **keinen** bestehenden macOS-/Python-CLI-Aufruf ersetzen, der selbst
  Prozesse startet oder Python-Module importiert.

## 7.2 Reale CLI-/Prozess-Engpässe im Projekt (2026-12-30)

| Pfad | Gemessen (p50 / p95) | Häufigkeit | Kann Blood-Kandidat helfen? |
|---|---|---|---|
| `scripts/swarm_dashboard.py`: 2× `launchctl print gui/<uid>/com.sommelier.{swarm,freellm}` pro Streamlit-Rerun | swarm 42.8 / 57.1 ms, freellm 28.6 / 58.0 ms; in einer früheren Messreihe swarm bis 285 ms p95 | jeder UI-Rerun | **Nein** — benötigt Prozesszugriff/launchctl; Kandidat hat nur Stdio. Fix im Projekt: `_launchd_state` mit `@st.cache_data(ttl=20)` gekapselt, kalte Reruns spawnen weiter, warme Reruns nicht. |
| `scripts/run_swarm_cycle.py::_run_qna_eval`: `operator_ultron/.venv/bin/python operator_ultron/scripts/qna_eval.py --prompt-only --json` | 828 / 957 ms | stündlicher Swarm-Zyklus (1×) | **Nein** — braucht Python-Projektmodule/Golden-QnA; kein stdin→JSON-Ersatz. |
| `swarm/agents/validator.py` / `executor.py`: `python -m py_compile <datei>` pro geänderter `.py` | ~100 ms pro Datei (Python-Start) | nur bei Swarm-Validierung/Freigabe | **Nein** — Blood ist kein Python-Parser. |
| In-Process-Hotpaths (`tool_policy`, `sanitize`, `title_similarity`) | < 1 ms p95 | pro Tool-Call | **Nein** — bereits unter CLI-Schwelle. |

**Konsequenz:** Der synthetische `candidate_for_shadow`-Befund bleibt auf den
isolierten Vertragstest begrenzt und ist **keine** Rechtfertigung für einen
Shadow-/Canary-Test realer Pfade. Der messbar größte UI-Engpass
(`launchctl`-Spawns) wurde direkt in Python durch kurzes Caching entschärft,
ohne neue Toolchain-Abhängigkeit. `qna_eval` bleibt bewusst Subprozess
(Stündlich, Isolationsnutzen), kann später bei Bedarf in-process aufgerufen
werden.

## 8. Risiken & Gegenmaßnahmen

| Risiko | Gegenmaßnahme |
|---|---|
| CLI-Startlatenz wird mit einem bereits schnellen In-Process-Pfad verglichen und täuscht einen Gewinn vor. | Getrennte Gates: In-Process-Schwelle 5 ms; CLI-Baseline im selben Lauf. |
| Kandidatenargumente enthalten Secrets. | `_command_label()` persistiert nur Executable-Basename + `argc`; Test prüft, dass Argumente nicht im Report erscheinen. |
| Blood ist Pre-Alpha, Syntax instabil, Krypto/TLS ungeprüft. | Kein Produktivpfad, keine Abhängigkeit; nur isolierte Micro-Worker nach Security-Prüfung. |
| Shadow-Test verändert Verhalten unbemerkt. | Parität 100 %, Python-Fallback, menschliche Freigabe, 24h/7d-Outcome, Rollback. |
| Lab-Report verstopft Git. | Report liegt unter `logs/lab/` und ist Laufzeit-Artefakt; keine Secrets, keine Kandidaten-Binaries im Repo. |

## 9. Nächste Entscheidung nach diesem Patch

Der Boss entscheidet nach Sichtung der Baseline, ob ein konkreter CLI-Pfad
überhaupt einen Shadow-Test wert ist. Falls ja: erst Pfad + Kandidat benennen,
Capability-/Scanner-Prüfung, dann menschliche Freigabe. Falls nein: bleibt es
beim Lab-Harness als wiederholbarer Mess- und Regressionsbaustein.
