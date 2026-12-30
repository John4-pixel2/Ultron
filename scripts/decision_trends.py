#!/usr/bin/env python3
"""Analyze decision logging trends over time"""

import sys
from pathlib import Path
from datetime import datetime, timedelta
from collections import Counter

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.decision_framework import get_decision_framework, DecisionOutcome


def analyze_decision_trends(workspace_path: Path = None):
    """Analyze decision patterns over time"""
    
    if workspace_path is None:
        workspace_path = Path.cwd()
    
    framework = get_decision_framework(workspace_path)
    
    # Group decisions by week
    decisions_by_week = Counter()
    outcomes_by_week = {}
    
    for decision in framework.decisions:
        week = decision.created_at.strftime('%Y-%W')
        decisions_by_week[week] += 1
        
        if week not in outcomes_by_week:
            outcomes_by_week[week] = Counter()
        outcomes_by_week[week][decision.outcome.value] += 1
    
    # Calculate trends
    total_decisions = len(framework.decisions)
    outcome_distribution = Counter(d.outcome.value for d in framework.decisions)
    
    # Health indicator calculations
    adopt_rate = outcome_distribution.get('adopt', 0) / total_decisions if total_decisions > 0 else 0
    abandon_rate = outcome_distribution.get('abandon', 0) / total_decisions if total_decisions > 0 else 0
    adapt_rate = outcome_distribution.get('adapt', 0) / total_decisions if total_decisions > 0 else 0
    pending_rate = outcome_distribution.get('pending', 0) / total_decisions if total_decisions > 0 else 0
    
    print(f"\n🍷 Decision Framework Trends")
    print("=" * 60)
    print(f"Total Decisions Logged: {total_decisions}")
    
    if total_decisions == 0:
        print("\n📝 No decisions recorded yet.")
        print("   Start logging decisions using the decision framework!")
        return None
    
    print(f"\nOutcome Distribution:")
    for outcome, count in outcome_distribution.most_common():
        percentage = (count / total_decisions) * 100
        emoji = {
            'adopt': '✅',
            'adapt': '🔄',
            'abandon': '❌',
            'pending': '⏳'
        }.get(outcome, '📊')
        print(f"  {emoji} {outcome.upper()}: {count} ({percentage:.1f}%)")
    
    print(f"\nDecisions by Week:")
    for week, count in sorted(decisions_by_week.items()):
        week_outcomes = outcomes_by_week.get(week, Counter())
        adopt_pct = (week_outcomes.get('adopt', 0) / count * 100) if count > 0 else 0
        print(f"  Week {week}: {count} decisions (✅ {adopt_pct:.0f}% adopted)")
    
    # Health indicator
    print(f"\n📊 System Health Indicator:")
    
    completed_decisions = total_decisions - outcome_distribution.get('pending', 0)
    if completed_decisions > 0:
        completed_adopt_rate = outcome_distribution.get('adopt', 0) / completed_decisions
    else:
        completed_adopt_rate = 0
    
    if completed_adopt_rate > 0.6:
        print("  ✅ Healthy: Most decisions lead to adoption")
        health_status = "healthy"
    elif completed_adopt_rate > 0.4:
        print("  ⚠️ Mixed: Significant adaptation needed")
        health_status = "mixed"
    else:
        print("  ❌ Concerning: High abandonment/adaptation rate")
        health_status = "concerning"
    
    # Recent activity (last 7 days)
    recent_decisions = len([d for d in framework.decisions 
                          if (datetime.now() - d.created_at).days <= 7])
    print(f"\n📅 Recent Activity (Last 7 Days): {recent_decisions} decisions")
    
    if recent_decisions == 0:
        print("  ⚠️ No recent decisions — decision-making may be stale")
    elif recent_decisions >= 3:
        print("  ✅ Active decision-making detected")
    
    # Decision velocity trend
    if len(decisions_by_week) >= 2:
        weeks = sorted(decisions_by_week.keys())
        recent_weeks = weeks[-4:]  # Last 4 weeks
        avg_recent = sum(decisions_by_week[w] for w in recent_weeks) / len(recent_weeks)
        print(f"\n🚀 Decision Velocity: {avg_recent:.1f} decisions/week (last 4 weeks)")
    
    return {
        "total_decisions": total_decisions,
        "adopt_rate": adopt_rate,
        "abandon_rate": abandon_rate,
        "adapt_rate": adapt_rate,
        "pending_rate": pending_rate,
        "completed_adopt_rate": completed_adopt_rate,
        "health_status": health_status,
        "recent_activity": recent_decisions,
        "weekly_trend": dict(decisions_by_week),
        "outcome_distribution": dict(outcome_distribution)
    }


def get_weekly_summary(workspace_path: Path = None):
    """Get quick weekly summary for dashboard"""
    if workspace_path is None:
        workspace_path = Path.cwd()
    
    framework = get_decision_framework(workspace_path)
    summary = framework.get_weekly_summary()
    trends = framework.get_decision_trends()
    
    return {
        "weekly": summary,
        "trends": trends
    }


if __name__ == "__main__":
    analyze_decision_trends()
