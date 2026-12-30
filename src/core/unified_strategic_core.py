"""
🧠 UNIFIED STRATEGIC CORE - Single Source of Truth

Integriert ALLE Systeme in eine einheitliche Architektur:
- Controlling Manager (Tactical)
- Master Sommelier (Strategic)
- Research Lab (Discovery)
- AI University (Learning)
- SkillHarvester (Skill extraction)
- Self-Optimizer Swarm (Coordination)

Architecture:
┌─────────────────────────────────────────────────────────┐
│  🎯 UNIFIED STRATEGIC CORE (Single Source of Truth)     │
│                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ 🧠 Strategy  │  │ 🧪 Research   │  │ 🎓 Learning │  │
│  │   Engine     │  │   Engine     │  │   Engine    │  │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  │
│         │                  │                  │       │
│  ┌──────┴──────────────────┴──────────────────┴─────┐ │
│  │         UNIFIED KNOWLEDGE GRAPH                     │ │
│  │  • Goals & Milestones                              │ │
│  │  • Skills & Patterns                               │ │
│  │  • Research Findings                               │ │
│  │  • Performance Metrics                             │ │
│  └───────────────────────────────────────────────────┘ │
│                         │                               │
│  ┌──────────────────────┴──────────────────────────────┐ │
│  │              SELF-IMPROVEMENT LOOP                  │ │
│  │  Analyze → Learn → Optimize → Execute → Validate   │ │
│  └───────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
                        │
         ┌──────────────┼──────────────┐
         ▼              ▼              ▼
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│ 👨‍💻 USER     │  │ 🤖 AGENTS   │  │ 🌐 EXTERNAL │
│ Interface   │  │ Execution   │  │ APIs/Tools  │
└─────────────┘  └─────────────┘  └─────────────┘
"""

import json
import logging
import asyncio
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Set, Callable
from enum import Enum
import hashlib


logger = logging.getLogger(__name__)


class SystemComponent(Enum):
    """Alle integrierten System-Komponenten"""
    CONTROLLING_MANAGER = "controlling_manager"
    MASTER_SOMMELIER = "master_sommelier"
    RESEARCH_LAB = "research_lab"
    AI_UNIVERSITY = "ai_university"
    SKILL_HARVESTER = "skill_harvester"
    SELF_OPTIMIZER = "self_optimizer"
    BROWSER_LAB = "browser_lab"


class GoalPriority(Enum):
    """Prioritäten für Ziele"""
    CRITICAL = 4      # Blockiert andere Arbeit
    HIGH = 3          # Wichtig für Milestone
    MEDIUM = 2        # Verbesserung
    LOW = 1           # Nice-to-have
    BACKLOG = 0       # Idee für später


@dataclass
class UnifiedGoal:
    """Ein Ziel, das alle Systeme verstehen"""
    goal_id: str
    title: str
    description: str
    priority: GoalPriority
    phase: str                    # "phase_1_foundation", "phase_2_core", etc.
    milestone: str               # Zu welchem Milestone gehört es
    
    # Verknüpfungen zu Systemen
    related_systems: List[SystemComponent] = field(default_factory=list)
    required_skills: List[str] = field(default_factory=list)
    research_needed: bool = False
    
    # Status
    progress: float = 0.0         # 0.0 - 1.0
    status: str = "not_started"  # not_started, in_progress, blocked, completed
    
    # Metadaten
    created_at: datetime = field(default_factory=datetime.now)
    target_date: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Learning
    lessons_learned: List[str] = field(default_factory=list)
    blockers: List[str] = field(default_factory=list)


@dataclass
class Skill:
    """Ein Skill im Unified System"""
    skill_id: str
    name: str
    category: str               # "coding", "testing", "architecture", etc.
    description: str
    
    # Quelle
    source: SystemComponent     # Woher kommt der Skill?
    source_reference: str       # Datei/URL/Context
    
    # Qualität
    confidence: float = 0.5     # 0.0 - 1.0
    usage_count: int = 0        # Wie oft verwendet?
    success_rate: float = 0.0   # Erfolgsquote
    
    # Verknüpfungen
    related_skills: List[str] = field(default_factory=list)
    applicable_goals: List[str] = field(default_factory=list)
    
    # Inhalt
    implementation: Optional[str] = None  # Code/Template
    examples: List[str] = field(default_factory=list)
    
    created_at: datetime = field(default_factory=datetime.now)
    last_used: Optional[datetime] = None


@dataclass
class ResearchFinding:
    """Ein Forschungsergebnis"""
    finding_id: str
    title: str
    category: str               # "framework", "tool", "pattern", "bug"
    source_url: Optional[str] = None
    
    # Inhalt
    summary: str = ""
    details: Dict[str, Any] = field(default_factory=dict)
    code_samples: List[str] = field(default_factory=list)
    
    # Integration
    applicable_systems: List[SystemComponent] = field(default_factory=list)
    integration_complexity: str = "unknown"  # trivial, simple, moderate, complex
    
    # Status
    integrated: bool = False
    integration_date: Optional[datetime] = None
    
    created_at: datetime = field(default_factory=datetime.now)
    discovered_by: SystemComponent = SystemComponent.RESEARCH_LAB


@dataclass
class SystemMetrics:
    """Metriken für das gesamte System"""
    timestamp: datetime = field(default_factory=datetime.now)
    
    # Goals
    total_goals: int = 0
    completed_goals: int = 0
    in_progress_goals: int = 0
    blocked_goals: int = 0
    
    # Skills
    total_skills: int = 0
    high_confidence_skills: int = 0
    recently_learned_skills: int = 0
    
    # Research
    pending_research: int = 0
    integrated_findings: int = 0
    
    # Performance
    auto_fix_success_rate: float = 0.0
    average_fix_confidence: float = 0.0
    system_health_score: float = 1.0
    
    # Self-improvement
    improvement_cycles: int = 0
    last_improvement: Optional[datetime] = None


class UnifiedKnowledgeGraph:
    """
    🗄️ SINGLE SOURCE OF TRUTH
    
    Zentrale Wissensdatenbank, die alle Systeme speist:
    - Goals & Milestones
    - Skills & Patterns
    - Research Findings
    - Performance Metrics
    """
    
    def __init__(self, base_path: str = ".unified_knowledge"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(exist_ok=True)
        
        # Storage paths
        self.goals_path = self.base_path / "goals.json"
        self.skills_path = self.base_path / "skills.json"
        self.research_path = self.base_path / "research.json"
        self.metrics_path = self.base_path / "metrics.jsonl"
        self.learning_path = self.base_path / "learning.jsonl"
        
        # In-memory cache
        self._goals: Dict[str, UnifiedGoal] = {}
        self._skills: Dict[str, Skill] = {}
        self._research: Dict[str, ResearchFinding] = {}
        
        # Load existing data
        self._load_all()
        
        logger.info(f"🗄️ Unified Knowledge Graph initialized at {base_path}")
    
    def _load_all(self):
        """Lade alle persistierten Daten"""
        if self.goals_path.exists():
            with open(self.goals_path) as f:
                data = json.load(f)
                self._goals = {k: UnifiedGoal(**v) for k, v in data.items()}
        
        if self.skills_path.exists():
            with open(self.skills_path) as f:
                data = json.load(f)
                self._skills = {k: Skill(**v) for k, v in data.items()}
        
        if self.research_path.exists():
            with open(self.research_path) as f:
                data = json.load(f)
                self._research = {k: ResearchFinding(**v) for k, v in data.items()}
    
    def _save_all(self):
        """Speichere alle Daten"""
        with open(self.goals_path, 'w') as f:
            json.dump({k: asdict(v) for k, v in self._goals.items()}, f, indent=2, default=str)
        
        with open(self.skills_path, 'w') as f:
            json.dump({k: asdict(v) for k, v in self._skills.items()}, f, indent=2, default=str)
        
        with open(self.research_path, 'w') as f:
            json.dump({k: asdict(v) for k, v in self._research.items()}, f, indent=2, default=str)
    
    # Goal Management
    def add_goal(self, goal: UnifiedGoal):
        """Füge ein Ziel hinzu"""
        self._goals[goal.goal_id] = goal
        self._save_all()
        logger.info(f"🎯 Goal added: {goal.title}")
    
    def update_goal_progress(self, goal_id: str, progress: float):
        """Aktualisiere Fortschritt"""
        if goal_id in self._goals:
            self._goals[goal_id].progress = progress
            if progress >= 1.0:
                self._goals[goal_id].status = "completed"
                self._goals[goal_id].completed_at = datetime.now()
            self._save_all()
    
    def get_goals_by_phase(self, phase: str) -> List[UnifiedGoal]:
        """Hole alle Ziele einer Phase"""
        return [g for g in self._goals.values() if g.phase == phase]
    
    def get_critical_goals(self) -> List[UnifiedGoal]:
        """Hole kritische/blockierende Ziele"""
        return [g for g in self._goals.values() 
                if g.priority == GoalPriority.CRITICAL or g.status == "blocked"]
    
    # Skill Management
    def add_skill(self, skill: Skill):
        """Füge einen Skill hinzu"""
        self._skills[skill.skill_id] = skill
        self._save_all()
        logger.info(f"🎓 Skill learned: {skill.name}")
    
    def update_skill_usage(self, skill_id: str, success: bool):
        """Aktualisiere Skill-Nutzung"""
        if skill_id in self._skills:
            skill = self._skills[skill_id]
            skill.usage_count += 1
            skill.last_used = datetime.now()
            
            # Update success rate with smoothing
            if skill.usage_count == 1:
                skill.success_rate = 1.0 if success else 0.0
            else:
                skill.success_rate = (
                    skill.success_rate * (skill.usage_count - 1) + (1.0 if success else 0.0)
                ) / skill.usage_count
            
            # Increase confidence with usage
            skill.confidence = min(0.95, skill.confidence + 0.02)
            
            self._save_all()
    
    def get_skills_for_goal(self, goal_id: str) -> List[Skill]:
        """Hole relevante Skills für ein Ziel"""
        if goal_id not in self._goals:
            return []
        
        goal = self._goals[goal_id]
        return [s for s in self._skills.values() 
                if s.skill_id in goal.required_skills or 
                any(gs in s.applicable_goals for gs in [goal_id])]
    
    def get_high_confidence_skills(self, min_confidence: float = 0.8) -> List[Skill]:
        """Hole Skills mit hoher Konfidenz"""
        return [s for s in self._skills.values() if s.confidence >= min_confidence]
    
    # Research Management
    def add_finding(self, finding: ResearchFinding):
        """Füge ein Forschungsergebnis hinzu"""
        self._research[finding.finding_id] = finding
        self._save_all()
        logger.info(f"🔬 Research finding added: {finding.title}")
    
    def integrate_finding(self, finding_id: str):
        """Markiere Forschung als integriert"""
        if finding_id in self._research:
            self._research[finding_id].integrated = True
            self._research[finding_id].integration_date = datetime.now()
            self._save_all()
    
    def get_pending_research(self) -> List[ResearchFinding]:
        """Hole nicht-integrierte Forschung"""
        return [r for r in self._research.values() if not r.integrated]
    
    # Metrics
    def record_metrics(self, metrics: SystemMetrics):
        """Speichere System-Metriken"""
        with open(self.metrics_path, 'a') as f:
            f.write(json.dumps(asdict(metrics), default=str) + "\n")
    
    def get_latest_metrics(self) -> Optional[SystemMetrics]:
        """Hole neueste Metriken"""
        if not self.metrics_path.exists():
            return None
        
        lines = self.metrics_path.read_text().strip().split("\n")
        if lines:
            return SystemMetrics(**json.loads(lines[-1]))
        return None
    
    # Queries
    def get_system_health(self) -> Dict[str, Any]:
        """Gesundheitscheck des gesamten Systems"""
        metrics = self.get_latest_metrics()
        
        return {
            "goals_status": {
                "total": len(self._goals),
                "completed": len([g for g in self._goals.values() if g.status == "completed"]),
                "blocked": len([g for g in self._goals.values() if g.status == "blocked"]),
                "critical": len([g for g in self._goals.values() 
                               if g.priority == GoalPriority.CRITICAL]),
            },
            "skills_learned": len(self._skills),
            "high_confidence_skills": len(self.get_high_confidence_skills()),
            "pending_research": len(self.get_pending_research()),
            "system_health_score": metrics.system_health_score if metrics else 1.0,
        }


class UnifiedStrategicCore:
    """
    🎯 UNIFIED STRATEGIC CORE
    
    Die "Single Source of Truth", die alle Systeme orchestriert:
    - Versteht GOALS und MILESTONES
    - Nutzt alle Komponenten (Lab, University, Harvester, Swarm)
    - Proaktive Selbstverbesserung
    - Koordiniert User + Agents parallel
    """
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        
        # Single Source of Truth
        self.knowledge = UnifiedKnowledgeGraph()
        
        # System-Komponenten (werden lazy initialisiert)
        self._controlling_manager = None
        self._master_sommelier = None
        self._research_lab = None
        self._ai_university = None
        self._skill_harvester = None
        self._self_optimizer = None
        self._evolution_coordinator = None
        
        # State
        self.running = False
        self._improvement_task = None
        
        logger.info("🎯 Unified Strategic Core initialized")
    
    def initialize_all_systems(self):
        """Initialisiere alle Subsysteme"""
        # Lazy imports to avoid circular dependencies
        try:
            from .controlling_manager import ControllingManager
            self._controlling_manager = ControllingManager(str(self.project_root))
        except ImportError as e:
            logger.warning(f"ControllingManager not available: {e}")
        
        try:
            from ..ai.master_sommelier_orchestrator import MasterSommelierOrchestrator
            self._master_sommelier = MasterSommelierOrchestrator()
        except ImportError as e:
            logger.warning(f"MasterSommelier not available: {e}")

        try:
            from .system_evolution_coordinator import SystemEvolutionCoordinator
            self._evolution_coordinator = SystemEvolutionCoordinator(
                self.project_root
            )
        except ImportError as e:
            logger.warning(f"SystemEvolutionCoordinator not available: {e}")
        
        # TODO: Initialize other systems
        logger.info("✅ All systems initialized")
    
    async def start(self):
        """Starte den Unified Core"""
        self.running = True
        self.initialize_all_systems()
        
        logger.info("🚀 Unified Strategic Core started")
        
        # Start background improvement loop
        self._improvement_task = asyncio.create_task(self._self_improvement_loop())
        
        # Starte Controlling Manager
        if self._controlling_manager:
            asyncio.create_task(self._controlling_manager.start())
    
    def stop(self):
        """Stoppe den Unified Core"""
        self.running = False
        
        if self._improvement_task:
            self._improvement_task.cancel()
        
        if self._controlling_manager:
            self._controlling_manager.stop()
        
        logger.info("🛑 Unified Strategic Core stopped")
    
    async def _self_improvement_loop(self):
        """
        🔄 SELF-IMPROVEMENT LOOP
        
        Analyse → Learn → Optimize → Execute → Validate
        """
        while self.running:
            try:
                await self._run_improvement_cycle()
                await asyncio.sleep(300)  # Alle 5 Minuten
            except Exception as e:
                logger.error(f"❌ Improvement cycle error: {e}")
                await asyncio.sleep(60)
    
    async def _run_improvement_cycle(self):
        """Ein kompletter Verbesserungszyklus"""
        cycle_start = datetime.now()
        
        # 1. ANALYSE - Systemzustand analysieren
        health = self.knowledge.get_system_health()
        
        # 2. LEARN - Neue Skills/Patterns identifizieren
        await self._learn_from_recent_activity()
        
        # 3. OPTIMIZE - Strategie optimieren
        optimizations = await self._identify_optimizations(health)
        
        # 4. EXECUTE - Verbesserungen anwenden
        for opt in optimizations:
            await self._execute_optimization(opt)
        
        # 5. VALIDATE - Ergebnisse prüfen
        metrics = SystemMetrics(
            improvement_cycles=1,
            last_improvement=cycle_start,
            **health
        )
        self.knowledge.record_metrics(metrics)
        
        logger.info(f"✅ Improvement cycle completed: {len(optimizations)} optimizations")
    
    async def _learn_from_recent_activity(self):
        """Lerne aus kürzlicher Aktivität."""
        if not self._evolution_coordinator:
            return

        evidence = self._evolution_coordinator.collect_evidence()
        promotion = evidence["promotion"]
        logger.info(
            "Evolution evidence: %s trials, %s success rate, %s level",
            promotion.trial_count,
            promotion.success_rate,
            promotion.level,
        )
    
    async def _identify_optimizations(self, health: Dict) -> List[Dict]:
        """Identifiziere Verbesserungsmöglichkeiten"""
        optimizations = []

        if self._evolution_coordinator:
            coordination = await self._evolution_coordinator.coordinate()
            if coordination.selected_action:
                optimizations.append(
                    {
                        "type": "evolution_proposal",
                        "target": coordination.selected_action.lane,
                        "action": coordination.selected_action.title,
                        "description": coordination.selected_action.description,
                        "mode": coordination.mode.value,
                        "auto_build_allowed": coordination.auto_build_allowed,
                    }
                )
        
        # Prüfe blockierte Ziele
        blocked_goals = self.knowledge.get_critical_goals()
        for goal in blocked_goals:
            if goal.status == "blocked":
                optimizations.append({
                    "type": "unblock_goal",
                    "target": goal.goal_id,
                    "action": f"Resolve blockers: {goal.blockers}",
                })
        
        # Prüfe ausstehende Forschung
        pending_research = self.knowledge.get_pending_research()
        if pending_research:
            optimizations.append({
                "type": "integrate_research",
                "target": pending_research[0].finding_id,
                "action": "Integrate research findings",
            })
        
        return optimizations
    
    async def _execute_optimization(self, optimization: Dict):
        """Führe eine Verbesserung aus"""
        opt_type = optimization.get("type")
        
        if opt_type == "unblock_goal":
            logger.info(f"🔧 Attempting to unblock goal: {optimization['target']}")
            # TODO: Trigger Master Sommelier to suggest alternative strategy
            
        elif opt_type == "integrate_research":
            logger.info(f"🔬 Integrating research: {optimization['target']}")
            # TODO: Trigger Research Lab integration

        elif opt_type == "evolution_proposal":
            if optimization.get("auto_build_allowed") and self._evolution_coordinator:
                result = await self._evolution_coordinator.execute_auto_build()
                logger.info(f"Evolution auto-build result: {result}")
            else:
                logger.info("Evolution proposal awaiting stronger evidence.")
            
    # User-facing API
    def get_dashboard(self) -> Dict[str, Any]:
        """Dashboard-Daten für den User"""
        return {
            "system_health": self.knowledge.get_system_health(),
            "active_goals": len([g for g in self.knowledge._goals.values() 
                                if g.status == "in_progress"]),
            "recent_skills": [s.name for s in self.knowledge._skills.values() 
                            if s.last_used and s.last_used > datetime.now() - timedelta(days=7)],
            "pending_alerts": len(self._controlling_manager.get_pending_alerts()) 
                            if self._controlling_manager else 0,
            "improvement_cycles": self._get_improvement_cycles(),
        }
    
    def _get_improvement_cycles(self) -> int:
        """Hole Anzahl der Improvement Cycles"""
        # TODO: Track properly
        return 0
    
    def suggest_next_action(self) -> Optional[str]:
        """Schlage nächste Aktion vor (basierend auf Zielen)"""
        critical = self.knowledge.get_critical_goals()
        if critical:
            goal = critical[0]
            return f"🎯 Focus on: {goal.title} ({goal.progress:.0%} complete)"
        
        # Check for pending research
        pending = self.knowledge.get_pending_research()
        if pending:
            return f"🔬 Review research: {pending[0].title}"
        
        return None


# Convenience factory
async def create_unified_core(project_root: str = ".") -> UnifiedStrategicCore:
    """Erstelle und starte den Unified Core"""
    core = UnifiedStrategicCore(project_root)
    await core.start()
    return core
