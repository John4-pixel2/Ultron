"""Psychologically safe learning bridge for University and Zero Pain coding."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from ai_university import AIUniversity
from src.ai.repair_evolution_bridge import RepairEvolutionBridge
from src.ai.safe_repair_loop import RepairOutcome


class PsychologicalLearningBridge:
    """Turn repair outcomes into safe, progressive learning sessions."""

    def __init__(
        self,
        project_root: Path,
        university: Optional[AIUniversity] = None,
        evolution_bridge: Optional[RepairEvolutionBridge] = None,
    ):
        self.project_root = Path(project_root).resolve()
        self.university = university or AIUniversity(self.project_root)
        self.evolution_bridge = evolution_bridge or RepairEvolutionBridge(
            self.project_root
        )

    def record_outcome(self, outcome: RepairOutcome) -> Dict[str, Any]:
        """Record a repair as a psychologically safe University learning session."""
        evolution_result = self.evolution_bridge.record_outcome(outcome)
        prior_sessions = self._load_learning_sessions()
        prior_successes = sum(
            1
            for session in prior_sessions
            if session.get("outcome", {}).get("success") is True
        )
        stage = self._choose_stage(prior_successes)
        feedback = self._build_feedback(outcome, stage)

        session = {
            "session_id": f"repair_learning_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
            "goal": "safe_repair_loop",
            "stage": stage,
            "phase": outcome.phase,
            "outcome": {
                "success": outcome.success,
                "message": outcome.message,
                "changed_files": outcome.changed_files,
                "rollback_performed": outcome.rollback_performed,
            },
            "feedback": feedback,
            "evolution": evolution_result,
            "timestamp": datetime.now().isoformat(),
        }

        learning_db = self._load_learning_database()
        learning_db.setdefault("learning_sessions", []).append(session)
        learning_db.setdefault("improvement_cycles", []).append(
            {
                "cycle_id": session["session_id"],
                "goal": session["goal"],
                "stage": stage,
                "success": outcome.success,
                "feedback": feedback,
                "timestamp": session["timestamp"],
            }
        )
        self._save_learning_database(learning_db)

        return {
            "session_id": session["session_id"],
            "stage": stage,
            "feedback": feedback,
            "evolution": evolution_result,
        }

    def _choose_stage(self, prior_successes: int) -> str:
        if prior_successes == 0:
            return "guided_practice"
        if prior_successes < 3:
            return "independent_practice"
        if prior_successes < 5:
            return "consolidation"
        return "stretch_practice"

    def _build_feedback(self, outcome: RepairOutcome, stage: str) -> Dict[str, str]:
        if outcome.success:
            return {
                "celebrate": "Yay: Der sichere Reparaturversuch wurde validiert.",
                "what_worked": "Die Sandbox-Prüfung und Projektvalidierung waren erfolgreich.",
                "why_it_worked": "Der Kandidat wurde isoliert getestet und erst danach übernommen.",
                "next_step": self._next_step(stage),
            }

        return {
            "celebrate": "Sicher gelernt: Der Versuch wurde kontrolliert gestoppt.",
            "what_worked": "Der Zero-Pain-Gate hat die Änderung nicht blind übernommen.",
            "why_it_worked": (
                f"Die Phase '{outcome.phase}' war nicht stabil; "
                "die Ursache wird als Lernsignal gespeichert."
            ),
            "next_step": self._next_step(stage),
        }

    @staticmethod
    def _next_step(stage: str) -> str:
        return {
            "guided_practice": "Wiederhole denselben kleinen Repair mit klarer Validierung.",
            "independent_practice": "Probiere eine ähnliche Reparatur ohne zusätzliche Hinweise.",
            "consolidation": "Wiederhole den Repair mit einem neuen, aber verwandten Fehlerbild.",
            "stretch_practice": "Teste eine schwierigere Variante mit zusätzlichem Regressionstest.",
        }[stage]

    def _load_learning_sessions(self) -> list[Dict[str, Any]]:
        return self._load_learning_database().get("learning_sessions", [])

    def _load_learning_database(self) -> Dict[str, Any]:
        try:
            return json.loads(
                self.university.learning_db.read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError):
            return {"learning_sessions": [], "improvement_cycles": []}

    def _save_learning_database(self, learning_db: Dict[str, Any]) -> None:
        self.university.learning_db.parent.mkdir(parents=True, exist_ok=True)
        self.university.learning_db.write_text(
            json.dumps(learning_db, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
