#!/usr/bin/env python3
"""
🧠 Real Learning Tracker - Echte Lernmetriken basierend auf Git-Aktivität und Skill-Progression
"""

import subprocess
import json
from pathlib import Path
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional


@dataclass
class GitActivity:
    """Git-Aktivität für eine Woche"""
    commits: int = 0
    files_changed: int = 0
    insertions: int = 0
    deletions: int = 0
    unique_files: set = None
    
    def __post_init__(self):
        if self.unique_files is None:
            self.unique_files = set()
    
    def to_dict(self):
        return {
            "commits": self.commits,
            "files_changed": self.files_changed,
            "insertions": self.insertions,
            "deletions": self.deletions,
            "unique_files_count": len(self.unique_files)
        }


@dataclass
class SkillProgress:
    """Skill-Fortschritt mit Historie"""
    name: str
    level: str
    practice_count: int = 0
    success_rate: float = 0.0
    last_practiced: Optional[str] = None
    first_learned: Optional[str] = None
    
    def to_dict(self):
        return {
            "name": self.name,
            "level": self.level,
            "practice_count": self.practice_count,
            "success_rate": self.success_rate,
            "last_practiced": self.last_practiced,
            "first_learned": self.first_learned
        }


@dataclass
class LearningMetrics:
    """Gesamte Lernmetriken für eine Woche"""
    week: str
    date: str
    git_activity: GitActivity
    skills: Dict[str, SkillProgress]
    pm_quotient: float
    pattern_matching_score: float
    strategic_thinking_score: float
    
    def to_dict(self):
        return {
            "week": self.week,
            "date": self.date,
            "git_activity": self.git_activity.to_dict(),
            "skills": {k: v.to_dict() for k, v in self.skills.items()},
            "pm_quotient": self.pm_quotient,
            "pattern_matching_score": self.pattern_matching_score,
            "strategic_thinking_score": self.strategic_thinking_score
        }


class RealLearningTracker:
    """
    Trackt echte Lernmetriken basierend auf:
    - Git-Aktivität (Commits, Files, LOC)
    - Skill-Praxis-Historie
    - Knowledge-Base-Wachstum
    """
    
    def __init__(self, project_path: Path = None):
        self.project_path = project_path or Path.cwd()
        self.data_dir = self.project_path / ".learning_data"
        self.data_dir.mkdir(exist_ok=True)
        self.metrics_file = self.data_dir / "learning_metrics.json"
        
    def get_git_activity_for_week(self, week_start: datetime) -> GitActivity:
        """Holt Git-Aktivität für eine bestimmte Woche"""
        week_end = week_start + timedelta(days=7)
        
        activity = GitActivity()
        
        try:
            # Commits in dieser Woche
            since = week_start.strftime("%Y-%m-%d")
            until = week_end.strftime("%Y-%m-%d")
            
            # Anzahl Commits
            result = subprocess.run(
                ["git", "-C", str(self.project_path), "rev-list", "--count", 
                 f"--since={since}", f"--until={until}", "HEAD"],
                capture_output=True, text=True, check=True
            )
            activity.commits = int(result.stdout.strip() or 0)
            
            # Files changed und LOC
            result = subprocess.run(
                ["git", "-C", str(self.project_path), "diff", "--shortstat", 
                 f"--since={since}", f"--until={until}", "HEAD"],
                capture_output=True, text=True
            )
            
            if result.stdout:
                stats = self._parse_git_shortstat(result.stdout)
                activity.files_changed = stats.get("files", 0)
                activity.insertions = stats.get("insertions", 0)
                activity.deletions = stats.get("deletions", 0)
            
            # Unique files
            result = subprocess.run(
                ["git", "-C", str(self.project_path), "diff", "--name-only",
                 f"--since={since}", f"--until={until}", "HEAD"],
                capture_output=True, text=True
            )
            if result.stdout:
                activity.unique_files = set(result.stdout.strip().split("\n"))
                activity.files_changed = len(activity.unique_files)
                
        except Exception as e:
            print(f"⚠️ Git activity fetch failed: {e}")
            
        return activity
    
    def _parse_git_shortstat(self, output: str) -> dict:
        """Parsed git diff --shortstat output"""
        stats = {"files": 0, "insertions": 0, "deletions": 0}
        
        # Format: " X files changed, Y insertions(+), Z deletions(-)"
        if "files changed" in output:
            parts = output.split(",")
            for part in parts:
                if "files changed" in part:
                    stats["files"] = int(part.strip().split()[0])
                elif "insertions" in part:
                    stats["insertions"] = int(part.strip().split()[0])
                elif "deletions" in part:
                    stats["deletions"] = int(part.strip().split()[0])
        
        return stats
    
    def get_skill_progress(self) -> Dict[str, SkillProgress]:
        """Liest Skill-Fortschritt aus der Knowledge Base"""
        skills = {}
        
        # 1. Aus learned_skills.json laden
        learned_file = self.project_path / "sandbox" / "learned_skills.json"
        if learned_file.exists():
            try:
                with open(learned_file, 'r') as f:
                    data = json.load(f)
                    
                for name, skill_data in data.get("skills", {}).items():
                    skills[name] = SkillProgress(
                        name=skill_data.get("name", name),
                        level=skill_data.get("level", "unknown"),
                        practice_count=len(skill_data.get("mastery_evidence", [])),
                        success_rate=self._calculate_success_rate(skill_data),
                        last_practiced=skill_data.get("learned_at"),
                        first_learned=skill_data.get("learned_at")
                    )
            except Exception as e:
                print(f"⚠️ Could not load learned skills: {e}")
        
        # 2. Aus knowledge_base.json laden (security skills, etc.)
        kb_file = self.project_path / "data" / "knowledge_base.json"
        if kb_file.exists():
            try:
                with open(kb_file, 'r') as f:
                    data = json.load(f)
                    
                # Security skills
                for skill in data.get("security_skills", []):
                    name = skill.get("skill_name", "unknown")
                    if name not in skills:
                        skills[name] = SkillProgress(
                            name=name,
                            level="competent" if skill.get("severity") == "high" else "practicing",
                            practice_count=1,
                            success_rate=1.0
                        )
            except Exception as e:
                print(f"⚠️ Could not load knowledge base: {e}")
        
        return skills
    
    def _calculate_success_rate(self, skill_data: dict) -> float:
        """Berechnet Success Rate aus mastery_evidence"""
        evidence = skill_data.get("mastery_evidence", [])
        if not evidence:
            return 0.0
        
        successes = sum(1 for e in evidence if "✅" in str(e))
        return successes / len(evidence)
    
    def calculate_pm_quotient(self, git_activity: GitActivity, skills: Dict[str, SkillProgress]) -> float:
        """
        Berechnet PM Quotient dynamisch basierend auf:
        - Git-Aktivität (Konsistenz)
        - Skill-Diversity
        - Production-Readiness
        """
        # Base score
        base_score = 0.4
        
        # Git-Aktivität Bonus (max +0.2)
        if git_activity.commits >= 10:
            base_score += 0.2
        elif git_activity.commits >= 5:
            base_score += 0.1
        elif git_activity.commits >= 1:
            base_score += 0.05
        
        # Skill-Diversity Bonus (max +0.2)
        competent_count = sum(1 for s in skills.values() if s.level == "competent")
        if competent_count >= 8:
            base_score += 0.2
        elif competent_count >= 5:
            base_score += 0.15
        elif competent_count >= 3:
            base_score += 0.1
        
        # Production-Readiness Bonus (max +0.2)
        high_success_rate = sum(1 for s in skills.values() if s.success_rate >= 0.8)
        if high_success_rate >= 5:
            base_score += 0.2
        elif high_success_rate >= 3:
            base_score += 0.1
        
        return min(base_score, 1.0)
    
    def calculate_learning_scores(self, git_activity: GitActivity, skills: Dict[str, SkillProgress]) -> tuple:
        """
        Berechnet Pattern Matching und Strategic Thinking Scores
        """
        # Pattern Matching: basiert auf Files changed (Diversität) und Skill-Praxis
        pattern_score = 0.3  # Base
        
        if git_activity.files_changed >= 20:
            pattern_score += 0.4
        elif git_activity.files_changed >= 10:
            pattern_score += 0.3
        elif git_activity.files_changed >= 5:
            pattern_score += 0.2
        
        # Bonus für viele gepracticed Skills
        total_practices = sum(s.practice_count for s in skills.values())
        if total_practices >= 20:
            pattern_score += 0.3
        elif total_practices >= 10:
            pattern_score += 0.2
        elif total_practices >= 5:
            pattern_score += 0.1
        
        # Strategic Thinking: basiert auf Komplexität und LOC
        strategic_score = 0.1  # Base
        
        # LOC als Indikator für Komplexität
        total_loc = git_activity.insertions + git_activity.deletions
        if total_loc >= 1000:
            strategic_score += 0.4
        elif total_loc >= 500:
            strategic_score += 0.3
        elif total_loc >= 100:
            strategic_score += 0.2
        
        # Bonus für kompetente Skills (zeigt tiefes Verständnis)
        competent = sum(1 for s in skills.values() if s.level == "competent")
        if competent >= 5:
            strategic_score += 0.3
        elif competent >= 3:
            strategic_score += 0.2
        
        # Bonus für gute Success Rates
        avg_success = sum(s.success_rate for s in skills.values()) / len(skills) if skills else 0
        strategic_score += avg_success * 0.2
        
        return min(pattern_score, 1.0), min(strategic_score, 1.0)
    
    def generate_weekly_metrics(self) -> LearningMetrics:
        """Generiert Metriken für die aktuelle Woche"""
        now = datetime.now()
        week = now.strftime('%Y-%W')
        
        # Wochenstart berechnen (Montag)
        week_start = now - timedelta(days=now.weekday())
        
        # Daten sammeln
        git_activity = self.get_git_activity_for_week(week_start)
        skills = self.get_skill_progress()
        pm_quotient = self.calculate_pm_quotient(git_activity, skills)
        pattern_score, strategic_score = self.calculate_learning_scores(git_activity, skills)
        
        metrics = LearningMetrics(
            week=week,
            date=now.isoformat(),
            git_activity=git_activity,
            skills=skills,
            pm_quotient=pm_quotient,
            pattern_matching_score=pattern_score,
            strategic_thinking_score=strategic_score
        )
        
        # Speichern
        self._save_metrics(metrics)
        
        return metrics
    
    def _save_metrics(self, metrics: LearningMetrics):
        """Speichert Metriken in Historie"""
        history = []
        if self.metrics_file.exists():
            try:
                with open(self.metrics_file, 'r') as f:
                    history = json.load(f)
            except:
                history = []
        
        # Update oder Append
        existing = next((i for i, h in enumerate(history) if h["week"] == metrics.week), None)
        if existing is not None:
            history[existing] = metrics.to_dict()
        else:
            history.append(metrics.to_dict())
        
        with open(self.metrics_file, 'w') as f:
            json.dump(history, f, indent=2)
    
    def load_historical_metrics(self, weeks: int = 4) -> List[LearningMetrics]:
        """Lädt historische Metriken"""
        if not self.metrics_file.exists():
            return []
        
        try:
            with open(self.metrics_file, 'r') as f:
                history = json.load(f)
            
            # Sort by week, return last N
            history.sort(key=lambda x: x["week"])
            return history[-weeks:]
        except:
            return []
    
    def calculate_trends(self) -> Dict[str, float]:
        """Berechnet Week-over-Week Trends"""
        history = self.load_historical_metrics(weeks=2)
        
        if len(history) < 2:
            return {}  # Kein Trend möglich
        
        current = history[-1]
        previous = history[-2]
        
        return {
            "pm_quotient_change": current["pm_quotient"] - previous["pm_quotient"],
            "competent_skills_change": (
                sum(1 for s in current["skills"].values() if s["level"] == "competent") -
                sum(1 for s in previous["skills"].values() if s["level"] == "competent")
            ),
            "pattern_matching_change": current["pattern_matching_score"] - previous["pattern_matching_score"],
            "strategic_thinking_change": current["strategic_thinking_score"] - previous["strategic_thinking_score"],
            "commits_change": current["git_activity"]["commits"] - previous["git_activity"]["commits"],
            "files_changed_change": current["git_activity"]["files_changed"] - previous["git_activity"]["files_changed"],
        }


if __name__ == "__main__":
    tracker = RealLearningTracker()
    metrics = tracker.generate_weekly_metrics()
    
    print(f"\n📊 Real Learning Metrics - Week {metrics.week}")
    print("=" * 60)
    print(f"🎯 PM Quotient: {metrics.pm_quotient:.1%}")
    print(f"📈 Pattern Matching: {metrics.pattern_matching_score:.1%}")
    print(f"🎓 Strategic Thinking: {metrics.strategic_thinking_score:.1%}")
    print(f"\n💻 Git Activity:")
    print(f"   Commits: {metrics.git_activity.commits}")
    print(f"   Files Changed: {metrics.git_activity.files_changed}")
    print(f"   Insertions: {metrics.git_activity.insertions}")
    print(f"   Deletions: {metrics.git_activity.deletions}")
    print(f"\n🧠 Skills: {len(metrics.skills)} tracked")
    
    trends = tracker.calculate_trends()
    if trends:
        print(f"\n📈 Trends vs Last Week:")
        for metric, change in trends.items():
            emoji = "📈" if change > 0 else "📉" if change < 0 else "➡️"
            if "quotient" in metric or "score" in metric or "change" in metric:
                formatted = f"{change:+.1%}"
            else:
                formatted = f"{change:+d}"
            print(f"   {emoji} {metric}: {formatted}")
    else:
        print(f"\n📝 First measurement - no trends yet.")
