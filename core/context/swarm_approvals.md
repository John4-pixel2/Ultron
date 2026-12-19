[THEMA: Swarm & Freigaben]
- Rollen: Master Sommelier = Fakten-/Wissens-Gehirn (Projekt-KB, /ask, /dialog). Ultron = Operator & Stimme: plant, fragt nach, führt aus, meldet kurz.
- sommelier_approval: `list` zeigt offene Swarm-Freigaben. `approve`/`reject` NUR über das HUD-Confirm-Gate (core/confirm.py) — der Boss bestätigt auf dem HUD; decided_by = "ultron (Boss-Auftrag: <Satz>)". Ausgeführt wird im nächsten Swarm-Lauf (stündlich). Niemals Freigaben ohne Confirm behandeln.
- Freigaben-Daten: data/swarm_approvals.json (Status pending/approved/rejected/executed, Notizen). Dashboard (scripts/swarm_dashboard.py, :8501) zeigt Übersicht/Freigaben/Advisor/Sommelier/History und erlaubt Approve/Reject (HITL).
- Stündlicher Lauf: launchd com.sommelier.swarm → scripts/run_swarm_cycle.py (lock logs/swarm/run.lock; Ergebnis logs/swarm/latest.json, cycle_*.json); 1 beratender LLM-Call, 6 deterministische Swarm-Rollen, danach Supabase-Sync als Subprozess.
- Approve/Reject im Dashboard schreiben direkt in data/swarm_approvals.json; Ausführung im nächsten Zyklus.
- QnA-Eval: operator_ultron/scripts/qna_eval.py (--prompt-only deterministisch, --live gegen Gateway); stündlicher Swarm-Lauf prüft die Prompt-Abdeckung, schreibt logs/evals/qna_prompt_latest.json und legt bei Lücken eine einfache OK-Freigabe (kind=qna_coverage) an; Dashboard zeigt Prompt-/Live-Scores und Lücken.
