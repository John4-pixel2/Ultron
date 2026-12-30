#!/usr/bin/env python3
"""
🍷 Decision Framework - Master Sommelier
Reproducible decision-making and institutional memory system
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Dict, Optional
import json
from pathlib import Path


class DecisionOutcome(Enum):
    ADOPT = "adopt"
    ADAPT = "adapt" 
    ABANDON = "abandon"
    PENDING = "pending"


@dataclass
class DecisionRecord:
    question: str
    criteria_weights: Dict[str, float]  # e.g., {"privacy": 0.4, "speed": 0.3}
    options: List[str]
    chosen_option: str
    test_plan: str
    success_metric: str
    outcome: DecisionOutcome = DecisionOutcome.PENDING
    lessons: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    test_results: Optional[Dict] = None
    
    def calculate_score(self, option_name: str, scores: Dict[str, float]) -> float:
        """Calculate weighted score for an option"""
        return sum(
            scores.get(criterion, 0) * weight 
            for criterion, weight in self.criteria_weights.items()
        ) / sum(self.criteria_weights.values())
    
    def log_decision(self) -> str:
        """Create log entry for institutional memory"""
        return f"""
🍷 DECISION: {self.question}
📊 Criteria: {self.criteria_weights}
🎯 Options: {self.options}
✅ Chosen: {self.chosen_option}
🧪 Test: {self.test_plan}
📈 Success = {self.success_metric}
🎯 Outcome: {self.outcome.value}
📚 Lessons: {self.lessons}
📅 Date: {self.created_at.strftime('%Y-%m-%d')}
"""
    
    def validate_decision(self) -> List[str]:
        """Check for red flags in decision process"""
        warnings = []
        if not self.test_plan:
            warnings.append("⚠️ No test plan defined — risk of over-investment")
        if not self.success_metric:
            warnings.append("⚠️ No success metric — can't measure outcome")
        if len(self.options) < 2:
            warnings.append("⚠️ Only one option considered — risk of confirmation bias")
        if sum(self.criteria_weights.values()) != 1.0:
            warnings.append("⚠️ Criteria weights don't sum to 1.0 — inconsistent prioritization")
        return warnings


class DecisionFramework:
    def __init__(self, workspace_path: Path):
        self.workspace_path = workspace_path
        self.decisions_log = workspace_path / ".ai_memory" / "decisions.json"
        self.decisions_log.parent.mkdir(exist_ok=True)
        self.decisions = self._load_decisions()
    
    def _load_decisions(self) -> List[DecisionRecord]:
        """Load existing decisions from log"""
        if not self.decisions_log.exists():
            return []
        
        try:
            with open(self.decisions_log, 'r') as f:
                data = json.load(f)
                decisions = []
                for d in data:
                    # Convert string dates back to datetime objects
                    if 'created_at' in d and isinstance(d['created_at'], str):
                        d['created_at'] = datetime.fromisoformat(d['created_at'])
                    # Convert string outcomes back to enums
                    if 'outcome' in d and isinstance(d['outcome'], str):
                        d['outcome'] = DecisionOutcome(d['outcome'])
                    decisions.append(DecisionRecord(**d))
                return decisions
        except Exception as e:
            print(f"Error loading decisions: {e}")
            return []
    
    def record_decision(self, decision: DecisionRecord):
        """Record a new decision"""
        self.decisions.append(decision)
        self._save_decisions()
    
    def _save_decisions(self):
        """Save decisions to log"""
        data = []
        for d in self.decisions:
            data.append({
                'question': d.question,
                'criteria_weights': d.criteria_weights,
                'options': d.options,
                'chosen_option': d.chosen_option,
                'test_plan': d.test_plan,
                'success_metric': d.success_metric,
                'outcome': d.outcome.value,
                'lessons': d.lessons,
                'created_at': d.created_at.isoformat(),
                'test_results': d.test_results
            })
        
        with open(self.decisions_log, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get_weekly_summary(self) -> Dict:
        """Get summary of this week's decisions"""
        week_ago = datetime.now().timestamp() - (7 * 24 * 3600)
        recent = [d for d in self.decisions if d.created_at.timestamp() > week_ago]
        
        return {
            'total_decisions': len(recent),
            'adopted': len([d for d in recent if d.outcome == DecisionOutcome.ADOPT]),
            'abandoned': len([d for d in recent if d.outcome == DecisionOutcome.ABANDON]),
            'adapted': len([d for d in recent if d.outcome == DecisionOutcome.ADAPT]),
            'pending': len([d for d in recent if d.outcome == DecisionOutcome.PENDING])
        }
    
    def get_decision_trends(self) -> Dict:
        """Analyze decision patterns over time"""
        if not self.decisions:
            return {"message": "No decisions recorded yet"}
        
        # Most common criteria
        all_criteria = {}
        for d in self.decisions:
            for criterion in d.criteria_weights:
                all_criteria[criterion] = all_criteria.get(criterion, 0) + d.criteria_weights[criterion]
        
        # Success rate
        completed = [d for d in self.decisions if d.outcome != DecisionOutcome.PENDING]
        success_rate = len([d for d in completed if d.outcome == DecisionOutcome.ADOPT]) / len(completed) if completed else 0
        
        return {
            'total_decisions': len(self.decisions),
            'completed_decisions': len(completed),
            'success_rate': success_rate,
            'top_criteria': sorted(all_criteria.items(), key=lambda x: x[1], reverse=True)[:5],
            'recent_activity': len([d for d in self.decisions if (datetime.now() - d.created_at).days <= 7])
        }
    
    def create_verdent_routing_decision(self) -> DecisionRecord:
        """Create the Verdent routing decision record"""
        return DecisionRecord(
            question="Should routing decisions be made locally or via Verdent AI?",
            criteria_weights={
                "privacy": 0.3, 
                "speed": 0.4, 
                "cost": 0.2, 
                "complexity": 0.1
            },
            options=[
                "local_only - All processing stays local",
                "verdant_routing - Route complex tasks to Verdent",
                "hybrid_approach - Privacy-sensitive local, complex to Verdent"
            ],
            chosen_option="hybrid_approach",
            test_plan="Run 5 representative tasks through each approach: simple chat, code analysis, multi-agent coordination, privacy-sensitive query, complex problem solving",
            success_metric="Hybrid approach completes 80% of tasks with 90% privacy compliance and ≤2s response time",
            outcome=DecisionOutcome.PENDING
        )


# Convenience function for quick access
def get_decision_framework(workspace_path: Optional[Path] = None) -> DecisionFramework:
    """Get decision framework instance"""
    if workspace_path is None:
        workspace_path = Path.cwd()
    return DecisionFramework(workspace_path)
