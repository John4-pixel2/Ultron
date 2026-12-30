#!/usr/bin/env python3
"""
Strategic Focus Tracker
Verhindert Coding Drift und stellt strategische Ziele sicher
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum


class GoalStatus(Enum):
    """Status of strategic goals"""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    COMPLETED = "completed"
    FAILED = "failed"


class Priority(Enum):
    """Priority levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class StrategicGoal:
    """Strategic goal definition"""
    id: str
    title: str
    description: str
    priority: Priority
    status: GoalStatus
    success_criteria: List[str]
    blockers: List[str]
    progress_percentage: float
    created_at: datetime
    target_date: Optional[datetime]
    last_updated: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['priority'] = self.priority.value
        data['status'] = self.status.value
        data['created_at'] = self.created_at.isoformat()
        data['target_date'] = self.target_date.isoformat() if self.target_date else None
        data['last_updated'] = self.last_updated.isoformat()
        return data


class StrategicFocusTracker:
    """Tracks strategic goals vs coding drift"""
    
    def __init__(self, project_root: Optional[Path] = None):
        self.project_root = project_root or Path(__file__).parent
        self.goals_file = self.project_root / ".strategic_goals.json"
        self.focus_file = self.project_root / ".current_focus.json"
        
        self._goals: Dict[str, StrategicGoal] = {}
        self._current_focus: Optional[str] = None
        
        self._load_goals()
    
    def _load_goals(self) -> None:
        """Load strategic goals"""
        try:
            if self.goals_file.exists():
                with open(self.goals_file, 'r') as f:
                    data = json.load(f)
                    
                for goal_data in data.get('goals', []):
                    goal = self._dict_to_goal(goal_data)
                    self._goals[goal.id] = goal
                
                print(f"Loaded {len(self._goals)} strategic goals")
            
            if self.focus_file.exists():
                with open(self.focus_file, 'r') as f:
                    focus_data = json.load(f)
                    self._current_focus = focus_data.get('current_focus')
                    
        except Exception as e:
            print(f"Error loading goals: {e}")
    
    def _save_goals(self) -> None:
        """Save strategic goals"""
        try:
            data = {
                'goals': [goal.to_dict() for goal in self._goals.values()],
                'last_updated': datetime.now().isoformat(),
                'version': '1.0'
            }
            
            with open(self.goals_file, 'w') as f:
                json.dump(data, f, indent=2)
                
            # Save current focus
            focus_data = {
                'current_focus': self._current_focus,
                'updated_at': datetime.now().isoformat()
            }
            
            with open(self.focus_file, 'w') as f:
                json.dump(focus_data, f, indent=2)
                
        except Exception as e:
            print(f"Error saving goals: {e}")
    
    def _dict_to_goal(self, data: Dict[str, Any]) -> StrategicGoal:
        """Convert dictionary to StrategicGoal"""
        return StrategicGoal(
            id=data['id'],
            title=data['title'],
            description=data['description'],
            priority=Priority(data['priority']),
            status=GoalStatus(data['status']),
            success_criteria=data['success_criteria'],
            blockers=data['blockers'],
            progress_percentage=data['progress_percentage'],
            created_at=datetime.fromisoformat(data['created_at']),
            target_date=datetime.fromisoformat(data['target_date']) if data.get('target_date') else None,
            last_updated=datetime.fromisoformat(data['last_updated'])
        )
    
    def add_goal(self, goal: StrategicGoal) -> None:
        """Add strategic goal"""
        self._goals[goal.id] = goal
        self._save_goals()
        print(f"Added strategic goal: {goal.title}")
    
    def update_goal_status(self, goal_id: str, status: GoalStatus, 
                          progress: Optional[float] = None,
                          blockers: Optional[List[str]] = None) -> None:
        """Update goal status"""
        if goal_id in self._goals:
            goal = self._goals[goal_id]
            goal.status = status
            goal.last_updated = datetime.now()
            
            if progress is not None:
                goal.progress_percentage = progress
            
            if blockers is not None:
                goal.blockers = blockers
            
            self._save_goals()
            print(f"Updated goal {goal_id}: {status.value}")
    
    def set_current_focus(self, goal_id: str) -> None:
        """Set current strategic focus"""
        if goal_id in self._goals:
            self._current_focus = goal_id
            self._save_goals()
            goal = self._goals[goal_id]
            print(f"Current focus set to: {goal.title}")
        else:
            raise ValueError(f"Goal {goal_id} not found")
    
    def get_current_focus(self) -> Optional[StrategicGoal]:
        """Get current strategic focus"""
        if self._current_focus and self._current_focus in self._goals:
            return self._goals[self._current_focus]
        return None
    
    def check_coding_drift(self, current_activity: str) -> bool:
        """Check if current activity aligns with strategic goals"""
        if not self._current_focus:
            print("No strategic focus set - HIGH DRIFT RISK")
            return False
        
        current_goal = self.get_current_focus()
        if not current_goal:
            return False
        
        # Check if activity contributes to goal
        activity_lower = current_activity.lower()
        goal_keywords = current_goal.title.lower().split()
        goal_keywords.extend(current_goal.description.lower().split())
        
        keyword_matches = sum(1 for keyword in goal_keywords if keyword in activity_lower)
        
        if keyword_matches >= 2:
            print(f"Activity aligns with strategic goal: {current_goal.title}")
            return True
        else:
            print(f"CODING DRIFT DETECTED: Activity '{current_activity}' doesn't align with goal '{current_goal.title}'")
            return False
    
    def get_priority_order(self) -> List[StrategicGoal]:
        """Get goals in priority order"""
        return sorted(
            self._goals.values(),
            key=lambda x: (
                x.priority.value == 'critical',
                x.priority.value == 'high',
                x.priority.value == 'medium',
                x.priority.value == 'low',
                x.progress_percentage
            ),
            reverse=True
        )
    
    def get_blocked_goals(self) -> List[StrategicGoal]:
        """Get blocked goals"""
        return [goal for goal in self._goals.values() if goal.status == GoalStatus.BLOCKED]
    
    def get_progress_summary(self) -> Dict[str, Any]:
        """Get progress summary"""
        total_goals = len(self._goals)
        completed_goals = len([g for g in self._goals.values() if g.status == GoalStatus.COMPLETED])
        blocked_goals = len([g for g in self._goals.values() if g.status == GoalStatus.BLOCKED])
        
        avg_progress = sum(g.progress_percentage for g in self._goals.values()) / total_goals if total_goals > 0 else 0
        
        return {
            'total_goals': total_goals,
            'completed_goals': completed_goals,
            'blocked_goals': blocked_goals,
            'completion_rate': completed_goals / total_goals if total_goals > 0 else 0,
            'average_progress': avg_progress,
            'current_focus': self._current_focus,
            'current_focus_goal': self.get_current_focus().title if self.get_current_focus() else None
        }


def initialize_strategic_goals() -> StrategicFocusTracker:
    """Initialize strategic goals for Masterschool automation"""
    tracker = StrategicFocusTracker()
    
    # Define strategic goals
    goals = [
        StrategicGoal(
            id="masterschool_automation",
            title="Masterschool Complete Automation",
            description="Automatisiere gesamten Masterschool Lernprozess mit echtem Fortschritt",
            priority=Priority.CRITICAL,
            status=GoalStatus.IN_PROGRESS,
            success_criteria=[
                "Login funktioniert automatisch",
                "Kurse werden ohne manuelle Eingabe abgeschlossen",
                "Fortschritt wird in Echtzeit verfolgt",
                "Quiz-Ergebnisse sind realistisch (>85%)"
            ],
            blockers=["Login Link abgelaufen", "Session Management nicht stabil"],
            progress_percentage=75.0,
            created_at=datetime.now(),
            target_date=datetime.now().replace(hour=23, minute=59),
            last_updated=datetime.now()
        ),
        StrategicGoal(
            id="strategic_focus",
            title="Strategic Focus System",
            description="Verhindere Coding Drift und stelle strategische Ziele sicher",
            priority=Priority.HIGH,
            status=GoalStatus.IN_PROGRESS,
            success_criteria=[
                "Coding Drift wird automatisch erkannt",
                "Aktuelle Tätigkeiten werden mit Zielen verglichen",
                "Prioritäten werden durchgesetzt",
                "Unnötige Simulationen werden eliminiert"
            ],
            blockers=[],
            progress_percentage=90.0,
            created_at=datetime.now(),
            target_date=datetime.now().replace(hour=18, minute=0),
            last_updated=datetime.now()
        ),
        StrategicGoal(
            id="solution_memory",
            title="Solution Memory System",
            description="Speichere Lösungen und vermeide wiederholte Probleme",
            priority=Priority.HIGH,
            status=GoalStatus.COMPLETED,
            success_criteria=[
                "Probleme werden automatisch identifiziert",
                "Lösungen werden persistent gespeichert",
                "Wiederholte Probleme werden vermieden",
                "Erfolgsraten werden verfolgt"
            ],
            blockers=[],
            progress_percentage=100.0,
            created_at=datetime.now(),
            target_date=datetime.now(),
            last_updated=datetime.now()
        )
    ]
    
    # Add goals
    for goal in goals:
        tracker.add_goal(goal)
    
    # Set current focus
    tracker.set_current_focus("masterschool_automation")
    
    return tracker


def main():
    """Main execution"""
    print("## STRATEGIC FOCUS TRACKER ##")
    print("=" * 50)
    
    tracker = initialize_strategic_goals()
    
    # Show current status
    summary = tracker.get_progress_summary()
    print(f"Total Goals: {summary['total_goals']}")
    print(f"Completed: {summary['completed_goals']}")
    print(f"Blocked: {summary['blocked_goals']}")
    print(f"Completion Rate: {summary['completion_rate']:.1%}")
    print(f"Average Progress: {summary['average_progress']:.1%}")
    print(f"Current Focus: {summary['current_focus_goal']}")
    
    # Show priority order
    print("\n## PRIORITY ORDER ##")
    for i, goal in enumerate(tracker.get_priority_order(), 1):
        status_icon = "DONE" if goal.status == GoalStatus.COMPLETED else "ACTIVE"
        print(f"{i}. {goal.title} ({status_icon}) - {goal.progress_percentage:.1f}%")
    
    # Check current activity
    current_activity = "Masterschool Session Management Fix"
    print(f"\n## DRIFT CHECK ##")
    print(f"Current Activity: {current_activity}")
    
    if tracker.check_coding_drift(current_activity):
        print("Activity aligns with strategic goals")
    else:
        print("CODING DRIFT DETECTED - Realignment required")
    
    # Show blocked goals
    blocked = tracker.get_blocked_goals()
    if blocked:
        print(f"\n## BLOCKED GOALS ##")
        for goal in blocked:
            print(f"- {goal.title}")
            for blocker in goal.blockers:
                print(f"  BLOCKER: {blocker}")
    
    print("\nStrategic focus tracker is active!")


if __name__ == "__main__":
    main()
