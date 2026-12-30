"""
Verfolgt Erfolg der Pylint-Optimierung
"""

from typing import Dict, List

import matplotlib.pyplot as plt


class SuccessTracker:
    """Verfolgt den Fortschritt der Pylint-Optimierung."""

    def __init__(self):
        self.milestones = {
            "week_1": {"target_score": 8.5, "critical_issues": 0},
            "week_2": {"target_score": 9.0, "total_issues": 288},
            "week_3": {"target_score": 9.3, "total_issues": 173},
            "week_4": {"target_score": 9.5, "total_issues": 115},
        }

    def check_milestone(self, week: str, current_metrics: Dict) -> Dict[str, bool]:
        """Prüft ob Meilenstein erreicht wurde."""
        if week not in self.milestones:
            return {"valid_week": False}
        target = self.milestones[week]
        results = {"valid_week": True}
        if "target_score" in target:
            results["score_achieved"] = (
                current_metrics.get("score", 0) >= target["target_score"]
            )
        if "critical_issues" in target:
            results["critical_fixed"] = (
                current_metrics.get("critical_issues", 999) <= target["critical_issues"]
            )
        if "total_issues" in target:
            results["issues_reduced"] = (
                current_metrics.get("total_issues", 999) <= target["total_issues"]
            )
        return results

    def generate_progress_chart(self, metrics_history: List[Dict]) -> None:
        """Generiert Fortschritts-Diagramm."""
        dates = [datetime.fromisoformat(m["timestamp"]) for m in metrics_history]
        scores = [m["pylint_score"] for m in metrics_history]
        issues = [m["total_issues"] for m in metrics_history]
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        ax1.plot(dates, scores, "b-o", linewidth=2, markersize=6)
        ax1.set_ylabel("Pylint Score")
        ax1.set_title("Pylint Score Entwicklung")
        ax1.grid(True, alpha=0.3)
        ax1.axhline(y=9.5, color="g", linestyle="--", label="Ziel: 9.5")
        ax1.legend()
        ax2.plot(dates, issues, "r-o", linewidth=2, markersize=6)
        ax2.set_ylabel("Anzahl Issues")
        ax2.set_xlabel("Datum")
        ax2.set_title("Issue-Reduktion")
        ax2.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig("pylint_progress.png", dpi=300, bbox_inches="tight")
        plt.show()
