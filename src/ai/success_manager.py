#!/usr/bin/env python3
"""
Success Manager - Ensures AI Manager follows directives and achieves goals
"""

import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional


class SuccessManager:
    """
    Manages and tracks AI Manager success based on defined directives
    """

    def __init__(self, directives_file: str = "AI_MANAGER_DIRECTIVES.md"):
        self.directives_file = directives_file
        self.metrics_file = "data/success_metrics.json"
        self.metrics = self.load_metrics()

    def load_metrics(self) -> Dict:
        """Load or initialize success metrics"""
        if Path(self.metrics_file).exists():
            with open(self.metrics_file, "r") as f:
                return json.load(f)

        # Initialize metrics
        return {
            "start_date": datetime.now().isoformat(),
            "code_quality": {
                "initial_score": 0,
                "current_score": 0,
                "target_reduction": 80,
                "issues_fixed": 0,
                "issues_detected": 0,
            },
            "autonomous_fixes": {
                "total_attempts": 0,
                "successful_fixes": 0,
                "success_rate": 0,
                "target_rate": 95,
            },
            "system_health": {
                "uptime": 0,
                "target_uptime": 99,
                "self_healing_events": 0,
            },
            "learning_effectiveness": {
                "patterns_learned": 0,
                "improvement_rate": 0,
                "target_improvement": 10,
            },
            "milestones": {
                "week_1_achieved": False,
                "week_2_achieved": False,
                "week_3_achieved": False,
                "week_4_achieved": False,
            },
        }

    def save_metrics(self):
        """Save current metrics"""
        Path("data").mkdir(exist_ok=True)
        with open(self.metrics_file, "w") as f:
            json.dump(self.metrics, f, indent=2)

    def update_code_quality(
        self,
        initial_score: int,
        current_score: int,
        issues_fixed: int,
        issues_detected: int,
    ):
        """Update code quality metrics"""
        self.metrics["code_quality"]["initial_score"] = initial_score
        self.metrics["code_quality"]["current_score"] = current_score
        self.metrics["code_quality"]["issues_fixed"] += issues_fixed
        self.metrics["code_quality"]["issues_detected"] += issues_detected
        self.save_metrics()

    def update_autonomous_fixes(self, attempts: int, successful: int):
        """Update autonomous fix metrics"""
        self.metrics["autonomous_fixes"]["total_attempts"] += attempts
        self.metrics["autonomous_fixes"]["successful_fixes"] += successful

        total = self.metrics["autonomous_fixes"]["total_attempts"]
        success = self.metrics["autonomous_fixes"]["successful_fixes"]

        if total > 0:
            self.metrics["autonomous_fixes"]["success_rate"] = (success / total) * 100

        self.save_metrics()

    def update_system_health(self, uptime: float, healing_events: int):
        """Update system health metrics"""
        self.metrics["system_health"]["uptime"] = uptime
        self.metrics["system_health"]["self_healing_events"] += healing_events
        self.save_metrics()

    def update_learning(self, patterns_learned: int):
        """Update learning effectiveness metrics"""
        self.metrics["learning_effectiveness"]["patterns_learned"] += patterns_learned

        # Calculate weekly improvement rate
        start_date = datetime.fromisoformat(self.metrics["start_date"])
        weeks_running = (datetime.now() - start_date).days / 7

        if weeks_running > 0:
            improvement = (
                self.metrics["learning_effectiveness"]["patterns_learned"]
                / weeks_running
            )
            self.metrics["learning_effectiveness"]["improvement_rate"] = improvement

        self.save_metrics()

    def check_milestones(self):
        """Check and update milestone achievements"""
        start_date = datetime.fromisoformat(self.metrics["start_date"])
        weeks_running = (datetime.now() - start_date).days / 7

        # Week 1: Basic autonomous fixes working
        if weeks_running >= 1 and not self.metrics["milestones"]["week_1_achieved"]:
            if self.metrics["autonomous_fixes"]["success_rate"] >= 50:
                self.metrics["milestones"]["week_1_achieved"] = True
                print("🎯 MILESTONE: Week 1 achieved - Basic autonomous fixes working!")

        # Week 2: Learning system operational
        if weeks_running >= 2 and not self.metrics["milestones"]["week_2_achieved"]:
            if self.metrics["learning_effectiveness"]["patterns_learned"] >= 10:
                self.metrics["milestones"]["week_2_achieved"] = True
                print("🎯 MILESTONE: Week 2 achieved - Learning system operational!")

        # Week 3: 50% reduction in manual interventions
        if weeks_running >= 3 and not self.metrics["milestones"]["week_3_achieved"]:
            if self.metrics["autonomous_fixes"]["success_rate"] >= 75:
                self.metrics["milestones"]["week_3_achieved"] = True
                print(
                    "🎯 MILESTONE: Week 3 achieved - 50% reduction in manual interventions!"
                )

        # Week 4: 80% code quality improvement achieved
        if weeks_running >= 4 and not self.metrics["milestones"]["week_4_achieved"]:
            if (
                self.metrics["code_quality"]["issues_fixed"]
                >= self.metrics["code_quality"]["issues_detected"] * 0.8
            ):
                self.metrics["milestones"]["week_4_achieved"] = True
                print("🎯 MILESTONE: Week 4 achieved - 80% code quality improvement!")

        self.save_metrics()

    def get_success_report(self) -> Dict:
        """Generate comprehensive success report"""
        self.check_milestones()

        return {
            "overall_status": self.calculate_overall_status(),
            "metrics": self.metrics,
            "recommendations": self.generate_recommendations(),
            "next_actions": self.get_next_actions(),
        }

    def calculate_overall_status(self) -> str:
        """Calculate overall system success status"""
        score = 0
        max_score = 4

        # Code quality improvement
        if self.metrics["code_quality"]["issues_fixed"] > 0:
            reduction = (
                self.metrics["code_quality"]["issues_fixed"]
                / max(1, self.metrics["code_quality"]["issues_detected"])
            ) * 100
            if reduction >= 80:
                score += 1
            elif reduction >= 50:
                score += 0.5

        # Autonomous fixes success rate
        if self.metrics["autonomous_fixes"]["success_rate"] >= 95:
            score += 1
        elif self.metrics["autonomous_fixes"]["success_rate"] >= 75:
            score += 0.5

        # System health
        if self.metrics["system_health"]["uptime"] >= 99:
            score += 1
        elif self.metrics["system_health"]["uptime"] >= 95:
            score += 0.5

        # Learning effectiveness
        if self.metrics["learning_effectiveness"]["improvement_rate"] >= 10:
            score += 1
        elif self.metrics["learning_effectiveness"]["improvement_rate"] >= 5:
            score += 0.5

        if score >= 3.5:
            return "🟢 EXCELLENT - System exceeding expectations"
        elif score >= 2.5:
            return "🟡 GOOD - System meeting expectations"
        elif score >= 1.5:
            return "🟠 NEEDS IMPROVEMENT - System partially meeting expectations"
        else:
            return "🔴 CRITICAL - System not meeting expectations"

    def generate_recommendations(self) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []

        if self.metrics["autonomous_fixes"]["success_rate"] < 95:
            recommendations.append(
                "🔧 Improve autonomous fix success rate - analyze failure patterns"
            )

        if self.metrics["learning_effectiveness"]["improvement_rate"] < 10:
            recommendations.append(
                "🧠 Enhance learning system - increase pattern recognition"
            )

        if self.metrics["system_health"]["uptime"] < 99:
            recommendations.append("🏥 Improve system stability - reduce downtime")

        return recommendations

    def get_next_actions(self) -> List[str]:
        """Get immediate next actions"""
        actions = []

        if not self.metrics["milestones"]["week_1_achieved"]:
            actions.append(
                "🎯 Focus on achieving Week 1 milestone - basic autonomous fixes"
            )
        elif not self.metrics["milestones"]["week_2_achieved"]:
            actions.append("🎯 Focus on achieving Week 2 milestone - learning system")
        elif not self.metrics["milestones"]["week_3_achieved"]:
            actions.append(
                "🎯 Focus on achieving Week 3 milestone - reduce manual interventions"
            )
        elif not self.metrics["milestones"]["week_4_achieved"]:
            actions.append(
                "🎯 Focus on achieving Week 4 milestone - code quality improvement"
            )
        else:
            actions.append(
                "🚀 All milestones achieved - focus on optimization and scaling"
            )

        return actions


if __name__ == "__main__":
    # Test the Success Manager
    manager = SuccessManager()

    # Simulate some updates
    manager.update_code_quality(
        initial_score=50, current_score=70, issues_fixed=15, issues_detected=20
    )
    manager.update_autonomous_fixes(attempts=20, successful=18)
    manager.update_system_health(uptime=98.5, healing_events=5)
    manager.update_learning(patterns_learned=8)

    # Get success report
    report = manager.get_success_report()

    print("🎯 AI MANAGER SUCCESS REPORT")
    print("=" * 50)
    print(f"Overall Status: {report['overall_status']}")
    print(f"\nNext Actions:")
    for action in report["next_actions"]:
        print(f"  {action}")

    if report["recommendations"]:
        print(f"\nRecommendations:")
        for rec in report["recommendations"]:
            print(f"  {rec}")
