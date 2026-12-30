"""
🧠 AIOS Data Interface — Unified access layer for Bot, Dashboard, and Lab

Provides single source of truth for:
- Bot metrics (Telegram interactions)
- Dashboard KPIs (AIOS metrics)
- Lab state (Browser automation status)

All 3 pillars read/write through this interface.
"""

from typing import Dict, Any, List, Optional
from pathlib import Path
from dataclasses import dataclass, field
from datetime import datetime
import json
import asyncio


@dataclass
class BotMetrics:
    """Metrics from Telegram Bot"""
    total_interactions: int = 0
    successful_tasks: int = 0
    swarm_executions: int = 0
    lab_commands: int = 0
    avg_response_time_ms: float = 0.0
    user_satisfaction: float = 0.0
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class DashboardKPIs:
    """KPIs for Streamlit Dashboard"""
    pm_quotient: float = 0.0
    automation_percentage: float = 0.0
    trust_score: float = 0.0
    knowledge_depth: float = 0.0
    learning_velocity: float = 0.0
    decisions_this_week: int = 0
    adopted_count: int = 0
    adapted_count: int = 0
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class LabState:
    """State from Browser Automation Lab"""
    is_active: bool = False
    current_task: Optional[str] = None
    target_url: Optional[str] = None
    insights_gained: int = 0
    patterns_learned: int = 0
    mastery_percentage: float = 0.0
    quizzes_learned: int = 0
    projects_learned: int = 0
    last_run: Optional[str] = None
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())


class AIOSDataInterface:
    """
    🧠 AIOS Data Interface — Single source of truth for all 3 pillars
    
    Usage:
        interface = AIOSDataInterface(Path.cwd())
        
        # Bot reads/writes
        metrics = interface.get_bot_metrics()
        interface.update_bot_metrics(successful_tasks=10)
        
        # Dashboard reads
        kpis = interface.get_dashboard_kpis()
        
        # Lab reads/writes
        state = interface.get_lab_state()
        interface.update_lab_state(insights_gained=5)
    """
    
    def __init__(self, workspace_path: Path):
        self.workspace_path = Path(workspace_path)
        self.data_dir = self.workspace_path / ".ai_memory" / "aios_data"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # File paths
        self.bot_metrics_file = self.data_dir / "bot_metrics.json"
        self.dashboard_kpis_file = self.data_dir / "dashboard_kpis.json"
        self.lab_state_file = self.data_dir / "lab_state.json"
        self.interaction_log_file = self.data_dir / "interactions.jsonl"
        
        # Cache
        self._bot_metrics: Optional[BotMetrics] = None
        self._dashboard_kpis: Optional[DashboardKPIs] = None
        self._lab_state: Optional[LabState] = None
        self._last_update: Dict[str, float] = {}
        
        print(f"🧠 AIOSDataInterface initialized at {self.data_dir}")
    
    def _load_json(self, filepath: Path, default: Any) -> Any:
        """Load JSON file or return default"""
        if filepath.exists():
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)
                    # Convert dict to dataclass if needed
                    if isinstance(default, BotMetrics):
                        return BotMetrics(**data)
                    elif isinstance(default, DashboardKPIs):
                        return DashboardKPIs(**data)
                    elif isinstance(default, LabState):
                        return LabState(**data)
                    return data
            except Exception as e:
                print(f"⚠️ Error loading {filepath}: {e}")
        return default
    
    def _save_json(self, filepath: Path, data: Any):
        """Save dataclass or dict to JSON"""
        try:
            if hasattr(data, '__dict__'):
                data = data.__dict__
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as e:
            print(f"⚠️ Error saving {filepath}: {e}")
    
    # ═══════════════════════════════════════════════════════════════════
    # BOT METRICS
    # ═══════════════════════════════════════════════════════════════════
    
    def get_bot_metrics(self) -> BotMetrics:
        """Get current bot metrics (creates if not exists)"""
        if self._bot_metrics is None or self._is_stale('bot'):
            self._bot_metrics = self._load_json(
                self.bot_metrics_file, 
                BotMetrics()
            )
            self._last_update['bot'] = datetime.now().timestamp()
        return self._bot_metrics
    
    def update_bot_metrics(self, 
                          total_interactions: Optional[int] = None,
                          successful_tasks: Optional[int] = None,
                          swarm_executions: Optional[int] = None,
                          lab_commands: Optional[int] = None,
                          avg_response_time_ms: Optional[float] = None,
                          user_satisfaction: Optional[float] = None):
        """Update bot metrics incrementally"""
        metrics = self.get_bot_metrics()
        
        if total_interactions is not None:
            metrics.total_interactions = total_interactions
        if successful_tasks is not None:
            metrics.successful_tasks = successful_tasks
        if swarm_executions is not None:
            metrics.swarm_executions = swarm_executions
        if lab_commands is not None:
            metrics.lab_commands = lab_commands
        if avg_response_time_ms is not None:
            metrics.avg_response_time_ms = avg_response_time_ms
        if user_satisfaction is not None:
            metrics.user_satisfaction = user_satisfaction
        
        metrics.last_updated = datetime.now().isoformat()
        self._bot_metrics = metrics
        self._save_json(self.bot_metrics_file, metrics)
    
    def increment_bot_metric(self, metric_name: str, increment: int = 1):
        """Increment a specific bot metric by name"""
        metrics = self.get_bot_metrics()
        current = getattr(metrics, metric_name, 0)
        setattr(metrics, metric_name, current + increment)
        metrics.last_updated = datetime.now().isoformat()
        self._save_json(self.bot_metrics_file, metrics)
        self._bot_metrics = metrics
    
    # ═══════════════════════════════════════════════════════════════════
    # DASHBOARD KPIs
    # ═══════════════════════════════════════════════════════════════════
    
    def get_dashboard_kpis(self) -> DashboardKPIs:
        """Get current dashboard KPIs (creates if not exists)"""
        if self._dashboard_kpis is None or self._is_stale('dashboard'):
            self._dashboard_kpis = self._load_json(
                self.dashboard_kpis_file,
                DashboardKPIs()
            )
            self._last_update['dashboard'] = datetime.now().timestamp()
        return self._dashboard_kpis
    
    def update_dashboard_kpis(self, **kwargs):
        """Update dashboard KPIs"""
        kpis = self.get_dashboard_kpis()
        
        for key, value in kwargs.items():
            if hasattr(kpis, key):
                setattr(kpis, key, value)
        
        kpis.last_updated = datetime.now().isoformat()
        self._dashboard_kpis = kpis
        self._save_json(self.dashboard_kpis_file, kpis)
    
    def calculate_pm_quotient(self) -> float:
        """Calculate PM Quotient from available data"""
        kpis = self.get_dashboard_kpis()
        # PM Quotient formula: weighted combination of metrics
        weights = {
            'automation': 0.3,
            'trust': 0.3,
            'knowledge': 0.2,
            'learning': 0.2
        }
        
        score = (
            kpis.automation_percentage * weights['automation'] +
            kpis.trust_score * weights['trust'] +
            kpis.knowledge_depth * weights['knowledge'] +
            kpis.learning_velocity * weights['learning']
        )
        
        return min(score * 100, 100.0)  # Cap at 100%
    
    # ═══════════════════════════════════════════════════════════════════
    # LAB STATE
    # ═══════════════════════════════════════════════════════════════════
    
    def get_lab_state(self) -> LabState:
        """Get current lab state (creates if not exists)"""
        if self._lab_state is None or self._is_stale('lab'):
            self._lab_state = self._load_json(
                self.lab_state_file,
                LabState()
            )
            self._last_update['lab'] = datetime.now().timestamp()
        return self._lab_state
    
    def update_lab_state(self, **kwargs):
        """Update lab state"""
        state = self.get_lab_state()
        
        for key, value in kwargs.items():
            if hasattr(state, key):
                setattr(state, key, value)
        
        state.last_updated = datetime.now().isoformat()
        self._lab_state = state
        self._save_json(self.lab_state_file, state)
    
    def start_lab_session(self, task: str, url: str):
        """Record lab session start"""
        self.update_lab_state(
            is_active=True,
            current_task=task,
            target_url=url,
            last_run=datetime.now().isoformat()
        )
    
    def stop_lab_session(self, insights_gained: int = 0, patterns_learned: int = 0):
        """Record lab session completion"""
        state = self.get_lab_state()
        self.update_lab_state(
            is_active=False,
            current_task=None,
            target_url=None,
            insights_gained=state.insights_gained + insights_gained,
            patterns_learned=state.patterns_learned + patterns_learned
        )
    
    # ═══════════════════════════════════════════════════════════════════
    # UNIFIED INTERACTION LOGGING
    # ═══════════════════════════════════════════════════════════════════
    
    def log_interaction(self, 
                       source: str,  # 'bot', 'dashboard', 'lab'
                       action: str,
                       user_id: Optional[str] = None,
                       result: Optional[Dict] = None,
                       metadata: Optional[Dict] = None):
        """
        Log any interaction from Bot, Dashboard, or Lab
        
        This creates the unified event log that all pillars can query.
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'source': source,
            'action': action,
            'user_id': user_id,
            'result': result or {},
            'metadata': metadata or {}
        }
        
        try:
            with open(self.interaction_log_file, 'a') as f:
                f.write(json.dumps(log_entry) + '\n')
        except Exception as e:
            print(f"⚠️ Error logging interaction: {e}")
    
    def get_recent_interactions(self, 
                                source: Optional[str] = None,
                                limit: int = 10) -> List[Dict]:
        """Get recent interactions, optionally filtered by source"""
        interactions = []
        
        if not self.interaction_log_file.exists():
            return interactions
        
        try:
            with open(self.interaction_log_file, 'r') as f:
                for line in reversed(f.readlines()):
                    if len(interactions) >= limit:
                        break
                    try:
                        entry = json.loads(line.strip())
                        if source is None or entry.get('source') == source:
                            interactions.append(entry)
                    except json.JSONDecodeError:
                        continue
        except Exception as e:
            print(f"⚠️ Error reading interactions: {e}")
        
        return list(reversed(interactions))  # Return oldest first
    
    # ═══════════════════════════════════════════════════════════════════
    # DECISION FRAMEWORK INTEGRATION
    # ═══════════════════════════════════════════════════════════════════
    
    def get_decision_summary(self) -> Dict[str, Any]:
        """Get summary from Decision Framework"""
        try:
            from src.core.decision_framework import get_decision_framework
            framework = get_decision_framework(self.workspace_path)
            
            summary = framework.get_weekly_summary()
            return {
                'total_decisions': summary.get('total_decisions', 0),
                'adopted': summary.get('adopted', 0),
                'adapted': summary.get('adapted', 0),
                'abandoned': summary.get('abandoned', 0),
                'pending': summary.get('pending', 0)
            }
        except Exception as e:
            print(f"⚠️ Error getting decision summary: {e}")
            return {'total_decisions': 0, 'adopted': 0, 'adapted': 0, 'abandoned': 0, 'pending': 0}
    
    # ═══════════════════════════════════════════════════════════════════
    # HELPERS
    # ═══════════════════════════════════════════════════════════════════
    
    def _is_stale(self, data_type: str, max_age_seconds: float = 5.0) -> bool:
        """Check if cached data is stale"""
        last_update = self._last_update.get(data_type, 0)
        return (datetime.now().timestamp() - last_update) > max_age_seconds
    
    def get_system_health(self) -> Dict[str, Any]:
        """Get overall system health across all 3 pillars"""
        bot = self.get_bot_metrics()
        dashboard = self.get_dashboard_kpis()
        lab = self.get_lab_state()
        decisions = self.get_decision_summary()
        
        return {
            'bot': {
                'interactions': bot.total_interactions,
                'success_rate': bot.successful_tasks / max(bot.total_interactions, 1),
                'last_updated': bot.last_updated
            },
            'dashboard': {
                'pm_quotient': self.calculate_pm_quotient(),
                'automation': dashboard.automation_percentage,
                'trust_score': dashboard.trust_score,
                'last_updated': dashboard.last_updated
            },
            'lab': {
                'is_active': lab.is_active,
                'mastery': lab.mastery_percentage,
                'insights': lab.insights_gained,
                'last_updated': lab.last_updated
            },
            'decisions': decisions,
            'overall_health': 'healthy' if all([
                bot.total_interactions > 0,
                dashboard.trust_score > 0.5,
                lab.mastery_percentage > 0
            ]) else 'building'
        }


# ═══════════════════════════════════════════════════════════════════════
# Singleton pattern for easy access
# ═══════════════════════════════════════════════════════════════════════

_ail_interface: Optional[AIOSDataInterface] = None


def get_aios_interface(workspace_path: Optional[Path] = None) -> AIOSDataInterface:
    """Get or create singleton AIOSDataInterface"""
    global _ail_interface
    if _ail_interface is None:
        path = workspace_path or Path.cwd()
        _ail_interface = AIOSDataInterface(path)
    return _ail_interface


def reset_aios_interface():
    """Reset singleton (useful for testing)"""
    global _ail_interface
    _ail_interface = None
