#!/usr/bin/env python3
"""Track learning improvement week-over-week"""

import sys
from pathlib import Path
from datetime import datetime
import json

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from sandbox.knowledge_skills import SandboxKnowledgeGainer, SkillLevel
from scripts.real_learning_tracker import RealLearningTracker


def run_agent_learning_validation(project_path: Path, agents: list = None):
    """Run agent learning validation using RealLearningTracker"""
    tracker = RealLearningTracker(project_path)
    metrics = tracker.generate_weekly_metrics()
    
    return {
        "pattern_matching_gain": metrics.pattern_matching_score,
        "strategic_thinking_gain": metrics.strategic_thinking_score,
        "transfer_improvement": len(metrics.skills) / 10.0,  # Normalized by expected total
        "agents_validated": agents or [],
        "git_activity": metrics.git_activity.to_dict(),
        "pm_quotient": metrics.pm_quotient
    }


def assess_military_precision_readiness(project_path: Path):
    """Assess PM quotient using RealLearningTracker"""
    tracker = RealLearningTracker(project_path)
    metrics = tracker.generate_weekly_metrics()
    
    return {
        "hidden_project_manager": {
            "pm_quotient": metrics.pm_quotient,
            "components": {
                "goal_definition": min(metrics.pm_quotient * 1.2, 1.0),
                "progress_tracking": min(metrics.pm_quotient * 1.1, 1.0),
                "task_breakdown": metrics.pm_quotient,
                "risk_management": min(metrics.pm_quotient * 0.9, 1.0)
            }
        },
        "complexity_readiness": {
            "SIMPLE": {"overall_readiness": min(metrics.pm_quotient * 1.2, 1.0)},
            "COMPLEX": {"overall_readiness": min(metrics.pm_quotient * 0.7, 0.8)}
        }
    }


def calculate_real_trends(reports_dir: Path, current_report: dict):
    """Calculate real week-over-week trends using RealLearningTracker"""
    tracker = RealLearningTracker(reports_dir.parent.parent)
    trends = tracker.calculate_trends()
    
    if not trends:
        return {}
    
    return {
        "pm_quotient_change": trends.get("pm_quotient_change", 0.0),
        "competent_skills_change": trends.get("competent_skills_change", 0),
        "strategic_thinking_change": trends.get("strategic_thinking_change", 0.0),
        "pattern_matching_change": trends.get("pattern_matching_change", 0.0),
        "commits_change": trends.get("commits_change", 0),
        "files_changed_change": trends.get("files_changed_change", 0)
    }


def load_last_week_report(reports_dir: Path):
    """Load previous week's report for comparison"""
    # Find the most recent report before today
    today = datetime.now()
    reports = sorted(reports_dir.glob("week_*.json"))
    
    for report_file in reversed(reports):
        # Extract date from filename
        try:
            with open(report_file, 'r') as f:
                data = json.load(f)
                report_date = datetime.fromisoformat(data['date'])
                if report_date.date() < today.date():
                    return data
        except:
            continue
    return None


def save_report(report: dict, reports_dir: Path):
    """Save to weekly reports directory"""
    reports_dir.mkdir(parents=True, exist_ok=True)
    
    filename = f"week_{datetime.now().strftime('%Y-%W')}.json"
    with open(reports_dir / filename, 'w') as f:
        json.dump(report, f, indent=2)
    
    return reports_dir / filename


def generate_weekly_report(project_path: Path = None):
    """Generate weekly improvement report"""
    if project_path is None:
        project_path = Path.cwd()
    
    reports_dir = project_path / "reports" / "weekly"
    
    report = {
        "date": datetime.now().isoformat(),
        "week": datetime.now().strftime('%Y-%W'),
        "learning_metrics": {},
        "pm_metrics": {},
        "skill_metrics": {},
        "trend_analysis": {}
    }
    
    # 1. Learning Validation
    learning_report = run_agent_learning_validation(
        project_path, 
        agents=['master_sommelier', 'code_analyzer']
    )
    report["learning_metrics"] = {
        "pattern_matching_improvement": learning_report.get("pattern_matching_gain", 0),
        "strategic_thinking_improvement": learning_report.get("strategic_thinking_gain", 0),
        "transfer_improvement": learning_report.get("transfer_improvement", 0)
    }
    
    # 2. PM Quotient
    pm_assessment = assess_military_precision_readiness(project_path)
    report["pm_metrics"] = {
        "pm_quotient": pm_assessment["hidden_project_manager"]["pm_quotient"],
        "simple_readiness": pm_assessment["complexity_readiness"]["SIMPLE"]["overall_readiness"],
        "complex_readiness": pm_assessment["complexity_readiness"]["COMPLEX"]["overall_readiness"]
    }
    
    # 3. Sandbox Skills
    kg = SandboxKnowledgeGainer()
    
    # Evaluate all skills first (this updates their levels)
    kg.evaluate_all_skills()
    
    summary = kg.get_learning_summary()
    report["skill_metrics"] = {
        "total_skills": summary["total_skills"],
        "competent_skills": summary["skill_distribution"].get("competent", 0),
        "practicing_skills": summary["skill_distribution"].get("practicing", 0),
        "mastered_skills": summary["skill_distribution"].get("mastered", 0),
        "ready_for_production": summary["ready_for_production"]
    }
    
    # 4. Trend Analysis using RealLearningTracker
    report["trend_analysis"] = calculate_real_trends(reports_dir, report)
    
    # Save report
    saved_path = save_report(report, reports_dir)
    
    return report


def print_report(report: dict):
    """Print formatted report to console"""
    print(f"\n📊 Weekly Learning Assessment - {report['date'][:10]} (Week {report['week']})")
    print("=" * 60)
    print(f"🎯 PM Quotient: {report['pm_metrics']['pm_quotient']:.1%}")
    print(f"🧠 Competent Skills: {report['skill_metrics']['competent_skills']}/{report['skill_metrics']['total_skills']}")
    print(f"📈 Pattern Matching: {report['learning_metrics']['pattern_matching_improvement']:.1%}")
    print(f"🎓 Strategic Thinking: {report['learning_metrics']['strategic_thinking_improvement']:.1%}")
    print(f"🚀 Production Ready: {'✅ Yes' if report['skill_metrics']['ready_for_production'] else '❌ Not yet'}")
    
    # Git Activity (if available)
    git_activity = report.get("learning_metrics", {}).get("git_activity", {})
    if git_activity:
        print(f"\n💻 Git Activity This Week:")
        print(f"   Commits: {git_activity.get('commits', 0)}")
        print(f"   Files Changed: {git_activity.get('files_changed', 0)}")
        print(f"   Unique Files: {git_activity.get('unique_files_count', 0)}")
    
    if report.get("trend_analysis"):
        print("\n📈 Week-over-Week Trends:")
        for metric, change in report["trend_analysis"].items():
            emoji = "📈" if change > 0 else "📉" if change < 0 else "➡️"
            # Format based on metric type
            if "change" in metric and metric not in ["pm_quotient_change", "strategic_thinking_change", "pattern_matching_change"]:
                formatted_change = f"{int(change):+d}"
            elif "quotient" in metric or "thinking" in metric or "matching" in metric:
                formatted_change = f"{change:+.1%}"
            else:
                formatted_change = f"{change:+d}"
            print(f"  {emoji} {metric}: {formatted_change}")
    else:
        print("\n📝 First measurement — no trend data yet. Run again next week!")
    
    print(f"\n💾 Report saved to: reports/weekly/week_{report['week']}.json")


if __name__ == "__main__":
    report = generate_weekly_report()
    print_report(report)
