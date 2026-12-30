"""
🔗 Decision Framework Integration — Unified logging for Bot, Dashboard, and Lab

Integrates Decision Framework with all 3 pillars:
- Telegram Bot: Log user commands and outcomes
- Dashboard: Display decision timeline and metrics
- Lab: Log autonomous learning decisions

All decisions are recorded and synced via AIOSDataInterface.
"""

from typing import Dict, Any, List, Optional, Callable
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime
import json

from src.core.decision_framework import (
    DecisionFramework, DecisionRecord, DecisionOutcome, get_decision_framework
)
from services.aios_data_interface import get_aios_interface
from services.event_bus import get_event_bus, EventTypes, publish_decision_logged


@dataclass
class PillarDecision:
    """Decision context for a specific pillar"""
    pillar: str  # 'bot', 'dashboard', 'lab'
    action: str
    context: Dict[str, Any]
    outcome: Optional[str] = None
    lessons: Optional[List[str]] = None


class DecisionIntegration:
    """
    🔗 Decision Framework Integration
    
    Central coordinator for decision logging across all 3 pillars.
    Ensures every action is logged and tracked for learning.
    
    Usage:
        di = DecisionIntegration(Path.cwd())
        
        # From Telegram Bot
        di.log_bot_command("/lab", user_id="123", args=["learn"])
        
        # From Dashboard
        di.log_dashboard_action("view_metrics", user_id="admin")
        
        # From Lab
        di.log_lab_action("start_learning", url="...")
    """
    
    def __init__(self, workspace_path: Path):
        self.workspace_path = Path(workspace_path)
        self.framework = get_decision_framework(self.workspace_path)
        self.data_interface = get_aios_interface(self.workspace_path)
        self.event_bus = get_event_bus(self.workspace_path)
        
        # Decision counts for metrics
        self._decision_counts = {
            'bot': 0,
            'dashboard': 0,
            'lab': 0
        }
        
        print(f"🔗 DecisionIntegration initialized")
    
    def _create_decision(self,
                        question: str,
                        options: List[str],
                        chosen: str,
                        test_plan: str,
                        success_metric: str,
                        criteria_weights: Optional[Dict[str, float]] = None) -> DecisionRecord:
        """Create DecisionRecord with default weights if not provided"""
        if criteria_weights is None:
            criteria_weights = {"utility": 0.4, "risk": 0.3, "learning": 0.3}
        
        return DecisionRecord(
            question=question,
            criteria_weights=criteria_weights,
            options=options,
            chosen_option=chosen,
            test_plan=test_plan,
            success_metric=success_metric,
            outcome=DecisionOutcome.PENDING
        )
    
    def _finalize_decision(self, 
                          decision: DecisionRecord,
                          outcome: DecisionOutcome,
                          lessons: Optional[List[str]] = None):
        """Finalize decision and broadcast event"""
        decision.outcome = outcome
        if lessons:
            decision.lessons = lessons
        
        # Save to framework
        self.framework._save_decisions()
        
        # Broadcast event
        publish_decision_logged(
            question=decision.question,
            outcome=outcome.value,
            lessons=lessons or []
        )
        
        # Update data interface
        self._update_decision_metrics()
    
    def _update_decision_metrics(self):
        """Update decision counts in AIOS interface"""
        summary = self.framework.get_weekly_summary()
        self.data_interface.update_dashboard_kpis(
            decisions_this_week=summary.get('total_decisions', 0),
            adopted_count=summary.get('adopted', 0),
            adapted_count=summary.get('adapted', 0)
        )
    
    # ═══════════════════════════════════════════════════════════════════
    # BOT INTEGRATION
    # ═══════════════════════════════════════════════════════════════════
    
    def log_bot_command(self,
                       command: str,
                       user_id: str,
                       args: Optional[List[str]] = None,
                       result: Optional[Dict] = None) -> DecisionRecord:
        """Log a Telegram bot command as a decision"""
        args_str = ' '.join(args) if args else ''
        question = f"Bot command: {command} {args_str} (user: {user_id})"
        
        decision = self._create_decision(
            question=question,
            options=["execute", "reject", "queue"],
            chosen="execute",
            test_plan=f"Execute {command} with args: {args}",
            success_metric="Command completes successfully with user feedback",
            criteria_weights={"utility": 0.5, "user_satisfaction": 0.3, "risk": 0.2}
        )
        
        self.framework.record_decision(decision)
        self._decision_counts['bot'] += 1
        
        # Log to data interface
        self.data_interface.log_interaction(
            source='bot',
            action=command,
            user_id=user_id,
            result=result,
            metadata={'args': args, 'decision_id': len(self.framework.decisions)}
        )
        
        # Update bot metrics
        self.data_interface.increment_bot_metric('total_interactions')
        
        return decision
    
    def finalize_bot_command(self,
                            decision: DecisionRecord,
                            success: bool,
                            lessons: Optional[List[str]] = None):
        """Finalize bot command outcome"""
        outcome = DecisionOutcome.ADOPT if success else DecisionOutcome.ADAPT
        self._finalize_decision(decision, outcome, lessons)
        
        if success:
            self.data_interface.increment_bot_metric('successful_tasks')
    
    # ═══════════════════════════════════════════════════════════════════
    # LAB INTEGRATION
    # ═══════════════════════════════════════════════════════════════════
    
    def log_lab_action(self,
                      action: str,
                      url: Optional[str] = None,
                      metadata: Optional[Dict] = None) -> DecisionRecord:
        """Log a lab action as a decision"""
        url_str = f" on {url}" if url else ""
        question = f"Lab action: {action}{url_str}"
        
        decision = self._create_decision(
            question=question,
            options=["proceed", "skip", "manual_review"],
            chosen="proceed",
            test_plan=f"Execute {action}{url_str} with autonomous browser",
            success_metric="Action completes with extracted insights > 0",
            criteria_weights={"learning": 0.5, "utility": 0.3, "risk": 0.2}
        )
        
        self.framework.record_decision(decision)
        self._decision_counts['lab'] += 1
        
        # Update lab state
        self.data_interface.start_lab_session(action, url or "unknown")
        
        # Log interaction
        self.data_interface.log_interaction(
            source='lab',
            action=action,
            metadata={'url': url, **(metadata or {})}
        )
        
        return decision
    
    def finalize_lab_action(self,
                           decision: DecisionRecord,
                           insights_gained: int = 0,
                           patterns_learned: int = 0,
                           lessons: Optional[List[str]] = None):
        """Finalize lab action outcome"""
        success = insights_gained > 0 or patterns_learned > 0
        outcome = DecisionOutcome.ADOPT if success else DecisionOutcome.ADAPT
        
        all_lessons = lessons or []
        if insights_gained:
            all_lessons.append(f"Gained {insights_gained} insights")
        if patterns_learned:
            all_lessons.append(f"Learned {patterns_learned} patterns")
        
        self._finalize_decision(decision, outcome, all_lessons)
        
        # Update lab state
        self.data_interface.stop_lab_session(insights_gained, patterns_learned)
    
    # ═══════════════════════════════════════════════════════════════════
    # DASHBOARD INTEGRATION
    # ═══════════════════════════════════════════════════════════════════
    
    def log_dashboard_action(self,
                            action: str,
                            user_id: Optional[str] = None,
                            metadata: Optional[Dict] = None) -> DecisionRecord:
        """Log a dashboard action as a decision"""
        question = f"Dashboard action: {action} (user: {user_id or 'anonymous'})"
        
        decision = self._create_decision(
            question=question,
            options=["allow", "deny", "audit"],
            chosen="allow",
            test_plan=f"Execute {action} via dashboard UI",
            success_metric="Action displays correct data without errors",
            criteria_weights={"utility": 0.4, "security": 0.4, "audit": 0.2}
        )
        
        self.framework.record_decision(decision)
        self._decision_counts['dashboard'] += 1
        
        # Log interaction
        self.data_interface.log_interaction(
            source='dashboard',
            action=action,
            user_id=user_id,
            metadata=metadata
        )
        
        return decision
    
    def finalize_dashboard_action(self,
                                decision: DecisionRecord,
                                success: bool,
                                lessons: Optional[List[str]] = None):
        """Finalize dashboard action outcome"""
        outcome = DecisionOutcome.ADOPT if success else DecisionOutcome.ABANDON
        self._finalize_decision(decision, outcome, lessons)
    
    # ═══════════════════════════════════════════════════════════════════
    # QUERY METHODS (for Dashboard display)
    # ═══════════════════════════════════════════════════════════════════
    
    def get_recent_decisions(self, pillar: Optional[str] = None, limit: int = 10) -> List[Dict]:
        """Get recent decisions, optionally filtered by pillar"""
        decisions = []
        
        for d in reversed(self.framework.decisions[-limit*2:]):  # Check last 2x for filtering
            if len(decisions) >= limit:
                break
            
            decision_pillar = self._infer_pillar(d.question)
            if pillar and decision_pillar != pillar:
                continue
            
            decisions.append({
                'id': len(decisions),
                'question': d.question[:80] + '...' if len(d.question) > 80 else d.question,
                'outcome': d.outcome.value,
                'chosen': d.chosen_option,
                'date': d.created_at.strftime('%Y-%m-%d %H:%M'),
                'pillar': decision_pillar,
                'lessons': d.lessons
            })
        
        return list(reversed(decisions))
    
    def get_decision_stats(self) -> Dict[str, Any]:
        """Get decision statistics for all pillars"""
        summary = self.framework.get_weekly_summary()
        
        return {
            'total': summary.get('total_decisions', 0),
            'by_outcome': {
                'adopted': summary.get('adopted', 0),
                'adapted': summary.get('adapted', 0),
                'abandoned': summary.get('abandoned', 0),
                'pending': summary.get('pending', 0)
            },
            'by_pillar': self._decision_counts,
            'adoption_rate': summary.get('adopted', 0) / max(summary.get('total_decisions', 1), 1)
        }
    
    def get_decision_timeline(self, days: int = 7) -> List[Dict]:
        """Get decision timeline for visualization"""
        from collections import defaultdict
        
        timeline = defaultdict(lambda: {'adopted': 0, 'adapted': 0, 'abandoned': 0, 'pending': 0})
        
        for d in self.framework.decisions:
            date_str = d.created_at.strftime('%Y-%m-%d')
            if d.outcome.value in timeline[date_str]:
                timeline[date_str][d.outcome.value] += 1
        
        return [
            {'date': date, **counts}
            for date, counts in sorted(timeline.items())
        ][-days:]
    
    def _infer_pillar(self, question: str) -> str:
        """Infer which pillar a decision came from"""
        q_lower = question.lower()
        if 'bot command' in q_lower or 'telegram' in q_lower:
            return 'bot'
        elif 'lab action' in q_lower or 'masterschool' in q_lower:
            return 'lab'
        elif 'dashboard' in q_lower:
            return 'dashboard'
        return 'system'


# ═══════════════════════════════════════════════════════════════════════
# Singleton
# ═══════════════════════════════════════════════════════════════════════

_integration_instance: Optional[DecisionIntegration] = None


def get_decision_integration(workspace_path: Optional[Path] = None) -> DecisionIntegration:
    """Get or create singleton DecisionIntegration"""
    global _integration_instance
    if _integration_instance is None:
        path = workspace_path or Path.cwd()
        _integration_instance = DecisionIntegration(path)
    return _integration_instance


def reset_decision_integration():
    """Reset singleton (useful for testing)"""
    global _integration_instance
    _integration_instance = None


# ═══════════════════════════════════════════════════════════════════════
# Convenience decorators for easy integration
# ═══════════════════════════════════════════════════════════════════════

def log_decision(pillar: str, action: str, criteria_weights: Optional[Dict[str, float]] = None):
    """
    Decorator to automatically log function execution as a decision
    
    Usage:
        @log_decision('lab', 'extract_content')
        async def extract_content(url: str):
            # ... do work ...
            return result
    """
    def decorator(func: Callable) -> Callable:
        async def async_wrapper(*args, **kwargs):
            di = get_decision_integration()
            
            if pillar == 'bot':
                decision = di.log_bot_command(action, user_id=str(args[0]) if args else 'unknown')
            elif pillar == 'lab':
                decision = di.log_lab_action(action, kwargs.get('url'))
            else:
                decision = di.log_dashboard_action(action)
            
            try:
                result = await func(*args, **kwargs)
                
                # Auto-finalize based on result
                if pillar == 'lab':
                    di.finalize_lab_action(decision, insights_gained=1)
                elif pillar == 'bot':
                    di.finalize_bot_command(decision, success=True)
                else:
                    di.finalize_dashboard_action(decision, success=True)
                
                return result
            except Exception as e:
                if pillar == 'lab':
                    di.finalize_lab_action(decision, insights_gained=0, lessons=[f"Error: {e}"])
                elif pillar == 'bot':
                    di.finalize_bot_command(decision, success=False, lessons=[f"Error: {e}"])
                else:
                    di.finalize_dashboard_action(decision, success=False)
                raise
        
        def sync_wrapper(*args, **kwargs):
            di = get_decision_integration()
            
            if pillar == 'bot':
                decision = di.log_bot_command(action, user_id=str(args[0]) if args else 'unknown')
            elif pillar == 'lab':
                decision = di.log_lab_action(action, kwargs.get('url'))
            else:
                decision = di.log_dashboard_action(action)
            
            try:
                result = func(*args, **kwargs)
                
                if pillar == 'lab':
                    di.finalize_lab_action(decision, insights_gained=1)
                elif pillar == 'bot':
                    di.finalize_bot_command(decision, success=True)
                else:
                    di.finalize_dashboard_action(decision, success=True)
                
                return result
            except Exception as e:
                if pillar == 'lab':
                    di.finalize_lab_action(decision, insights_gained=0, lessons=[f"Error: {e}"])
                elif pillar == 'bot':
                    di.finalize_bot_command(decision, success=False, lessons=[f"Error: {e}"])
                else:
                    di.finalize_dashboard_action(decision, success=False)
                raise
        
        # Return appropriate wrapper based on if function is async
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper
    
    return decorator
