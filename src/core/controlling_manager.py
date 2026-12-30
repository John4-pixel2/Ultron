"""
🎯 CONTROLLING MANAGER - Background Supervisor

Aligns with Vision:
┌─────────────────────────────────────────┐
│  🧠 CONTROLLING MANAGER (Background)   │
│  • Überwacht alle Agents & Prozesse    │
│  • Loggt strukturiert (JSONL)          │
│  • Triggert Auto-Fix/Re-Test bei Need │
│  • Sendet nur "Actionable Alerts"      │
└─────────────────────────────────────────┘
         ▲              ▲
         │              │
┌────────┴─┐    ┌──────┴────────┐
│ 👨‍💻 DU    │    │ 🤖 AGENTS     │
│ • Codest  │    │ • Testen      │
│ • Testest │    │ • Lernen      │
│ • Ideest  │    │ • Reports     │
└───────────┘    └───────────────┘
         │              │
         ▼              ▼
┌─────────────────────────────────────────┐
│  🗄️ SHARED KNOWLEDGE LAYER            │
│  • tests/.knowledge/*.json            │
│  • logs/structured/*.jsonl            │
│  • queue/pending_tasks/*.yaml         │
└─────────────────────────────────────────┘
"""

import json
import logging
import asyncio
import hashlib
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from enum import Enum
import aiofiles

from .strategic_learning_engine import StrategicLearningEngine, FixOutcome
from .auto_healing_system import AutoHealingSystem


logger = logging.getLogger(__name__)


class AlertPriority(Enum):
    """Priority levels for actionable alerts"""
    CRITICAL = "critical"    # Immediate action needed
    HIGH = "high"             # Should handle soon
    MEDIUM = "medium"         # Worth considering
    LOW = "low"               # FYI only
    AUTO = "auto"             # Handled automatically


@dataclass
class ActionableAlert:
    """An alert that requires user attention or auto-action"""
    alert_id: str
    priority: AlertPriority
    category: str              # "test_failure", "style_issue", "security", etc.
    title: str
    message: str
    file_path: Optional[str]
    suggested_action: str
    auto_fix_available: bool
    auto_fix_confidence: float
    created_at: datetime = field(default_factory=datetime.now)
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[str] = None  # "user", "auto", "agent"


@dataclass
class AgentTask:
    """Task for parallel agents"""
    task_id: str
    agent_type: str          # "tester", "security", "style", "docs"
    file_path: str
    task_type: str           # "test", "lint", "scan", "document"
    status: str = "pending"  # pending, running, completed, failed
    result: Optional[Dict] = None
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None


class SharedKnowledgeLayer:
    """
    🗄️ SHARED KNOWLEDGE LAYER
    Central storage for all agents and user
    """

    def __init__(self, base_path: str = ".knowledge"):
        self.base_path = Path(base_path)
        self.knowledge_path = self.base_path / "manager"
        self.logs_path = self.base_path / ".." / "logs" / "structured"
        self.queue_path = self.base_path / ".." / "queue" / "pending_tasks"

        # Ensure directories exist
        self.knowledge_path.mkdir(parents=True, exist_ok=True)
        self.logs_path.mkdir(parents=True, exist_ok=True)
        self.queue_path.mkdir(parents=True, exist_ok=True)

        # Structured log file (JSONL format)
        self.log_file = self.logs_path / f"manager_{datetime.now().strftime('%Y%m')}.jsonl"

    async def write_structured_log(self, event_type: str, data: Dict):
        """Write structured JSONL log entry"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "data": data,
        }

        async with aiofiles.open(self.log_file, "a") as f:
            await f.write(json.dumps(entry) + "\n")

    def write_knowledge(self, key: str, data: Dict):
        """Write to shared knowledge store"""
        knowledge_file = self.knowledge_path / f"{key}.json"
        with open(knowledge_file, "w") as f:
            json.dump(data, f, indent=2, default=str)

    def read_knowledge(self, key: str) -> Optional[Dict]:
        """Read from shared knowledge store"""
        knowledge_file = self.knowledge_path / f"{key}.json"
        if knowledge_file.exists():
            with open(knowledge_file) as f:
                return json.load(f)
        return None

    def queue_task(self, task: AgentTask):
        """Queue a task for parallel agents"""
        task_file = self.queue_path / f"{task.task_id}.yaml"
        with open(task_file, "w") as f:
            # Simple YAML serialization
            f.write(f"task_id: {task.task_id}\n")
            f.write(f"agent_type: {task.agent_type}\n")
            f.write(f"file_path: {task.file_path}\n")
            f.write(f"task_type: {task.task_type}\n")
            f.write(f"status: {task.status}\n")
            f.write(f"created_at: {task.created_at.isoformat()}\n")

    def get_pending_tasks(self) -> List[AgentTask]:
        """Get all pending tasks from queue"""
        tasks = []
        for task_file in self.queue_path.glob("*.yaml"):
            # Simple YAML parsing (for production, use PyYAML)
            with open(task_file) as f:
                lines = f.readlines()
                data = {}
                for line in lines:
                    if ":" in line:
                        key, value = line.strip().split(":", 1)
                        data[key] = value.strip()

                tasks.append(AgentTask(
                    task_id=data.get("task_id", ""),
                    agent_type=data.get("agent_type", ""),
                    file_path=data.get("file_path", ""),
                    task_type=data.get("task_type", ""),
                    status=data.get("status", "pending"),
                ))
        return tasks


class ControllingManager:
    """
    🧠 CONTROLLING MANAGER (Background)

    - Überwacht alle Agents & Prozesse
    - Loggt strukturiert (JSONL)
    - Triggert Auto-Fix/Re-Test bei Need
    - Sendet nur "Actionable Alerts"
    """

    def __init__(self, project_root: str = ".", watch_patterns: Optional[List[str]] = None):
        self.project_root = Path(project_root)
        self.watch_patterns = watch_patterns or ["*.py"]
        self.knowledge = SharedKnowledgeLayer()
        self.learning = StrategicLearningEngine()
        self.healing = AutoHealingSystem()

        # State
        self.running = False
        self.alerts: List[ActionableAlert] = []
        self.alert_handlers: Dict[str, Callable] = {}
        self.file_hashes: Dict[str, str] = {}

        # Configuration
        self.check_interval = 5  # seconds
        self.auto_fix_threshold = 0.85

        logger.info("🎯 Controlling Manager initialized")

    def register_alert_handler(self, category: str, handler: Callable):
        """Register a handler for alert categories"""
        self.alert_handlers[category] = handler

    async def start(self):
        """Start the background supervisor"""
        self.running = True
        logger.info("🚀 Controlling Manager started - watching your back")

        await self.knowledge.write_structured_log(
            "manager_start",
            {"message": "Controlling Manager started", "pid": None}
        )

        while self.running:
            try:
                await self._monitor_cycle()
                await asyncio.sleep(self.check_interval)
            except Exception as e:
                logger.error(f"❌ Monitor cycle error: {e}")
                await self.knowledge.write_structured_log(
                    "manager_error", {"error": str(e)}
                )

    def stop(self):
        """Stop the background supervisor"""
        self.running = False
        logger.info("🛑 Controlling Manager stopped")

    async def _monitor_cycle(self):
        """One monitoring cycle - check files, agents, tests"""
        # 1. Check for file changes
        await self._check_file_changes()

        # 2. Check pending agent tasks
        await self._process_agent_tasks()

        # 3. Check for issues needing alerts
        await self._check_and_alert()

    async def _check_file_changes(self):
        """Monitor file changes and learn from edits"""
        python_files = list(self.project_root.rglob("*.py"))

        for file_path in python_files[:50]:  # Limit to avoid overload
            try:
                content = file_path.read_text()
                current_hash = hashlib.md5(content.encode()).hexdigest()

                file_key = str(file_path.relative_to(self.project_root))

                if file_key in self.file_hashes:
                    old_hash = self.file_hashes[file_key]
                    if old_hash != current_hash:
                        # File changed - log it
                        await self.knowledge.write_structured_log(
                            "file_change",
                            {
                                "file": file_key,
                                "old_hash": old_hash,
                                "new_hash": current_hash,
                            }
                        )

                        # Trigger analysis
                        await self._analyze_changed_file(file_path, content)

                self.file_hashes[file_key] = current_hash

            except Exception as e:
                logger.debug(f"Could not read {file_path}: {e}")

    async def _analyze_changed_file(self, file_path: Path, content: str):
        """Analyze a changed file for issues"""
        # Check for style issues
        analysis = self.healing.analyze_file(str(file_path))

        if analysis.get("style_issues"):
            for issue in analysis["style_issues"]:
                # Check confidence before alerting
                confidence = self.learning.get_fix_confidence(issue["type"])

                if confidence >= self.auto_fix_threshold:
                    # High confidence - queue auto-fix
                    await self._queue_auto_fix(file_path, issue, confidence)
                elif confidence >= 0.60:
                    # Medium confidence - actionable alert
                    await self._create_alert(file_path, issue, confidence)
                # Low confidence - silently skip

    async def _queue_auto_fix(self, file_path: Path, issue: Dict, confidence: float):
        """Queue an auto-fix task"""
        alert = ActionableAlert(
            alert_id=f"auto_{datetime.now().strftime('%H%M%S')}_{hashlib.md5(str(file_path).encode()).hexdigest()[:6]}",
            priority=AlertPriority.AUTO,
            category="auto_fix",
            title=f"Auto-Fix: {issue['type']}",
            message=f"{issue['message']} (confidence: {confidence:.1%})",
            file_path=str(file_path),
            suggested_action=f"Apply auto-fix for {issue['type']}",
            auto_fix_available=True,
            auto_fix_confidence=confidence,
        )

        self.alerts.append(alert)

        # Execute auto-fix
        await self._execute_auto_fix(alert)

    async def _create_alert(self, file_path: Path, issue: Dict, confidence: float):
        """Create an actionable alert for user"""
        alert = ActionableAlert(
            alert_id=f"alert_{datetime.now().strftime('%H%M%S')}_{hashlib.md5(str(file_path).encode()).hexdigest()[:6]}",
            priority=AlertPriority.MEDIUM,
            category="style_issue",
            title=f"Style Issue: {issue['type']}",
            message=f"{issue['message']} in {file_path.name}",
            file_path=str(file_path),
            suggested_action=f"Fix {issue['type']} (confidence: {confidence:.1%})",
            auto_fix_available=True,
            auto_fix_confidence=confidence,
        )

        self.alerts.append(alert)

        await self.knowledge.write_structured_log(
            "alert_created",
            {
                "alert_id": alert.alert_id,
                "category": alert.category,
                "priority": alert.priority.value,
                "file": str(file_path),
            }
        )

        logger.info(f"🚨 Actionable Alert: {alert.title}")

    async def _execute_auto_fix(self, alert: ActionableAlert):
        """Execute an auto-fix"""
        if not alert.file_path:
            return

        # Run auto-healing
        result = self.healing.run_auto_healing(alert.file_path)

        if result.get("fixes_applied", 0) > 0:
            alert.resolved_at = datetime.now()
            alert.resolved_by = "auto"

            await self.knowledge.write_structured_log(
                "auto_fix_applied",
                {
                    "alert_id": alert.alert_id,
                    "fixes_applied": result["fixes_applied"],
                    "file": alert.file_path,
                }
            )

            logger.info(f"🔧 Auto-fix applied: {result['fixes_applied']} fixes")

    async def _process_agent_tasks(self):
        """Process pending agent tasks"""
        tasks = self.knowledge.get_pending_tasks()

        for task in tasks:
            if task.status == "pending":
                await self._execute_agent_task(task)

    async def _execute_agent_task(self, task: AgentTask):
        """Execute a single agent task"""
        logger.info(f"🤖 Executing {task.agent_type} task: {task.task_type}")

        # Dispatch to appropriate agent
        if task.agent_type == "tester":
            await self._run_tests(task)
        elif task.agent_type == "style":
            await self._run_style_check(task)
        elif task.agent_type == "security":
            await self._run_security_scan(task)

        # Update task status
        task.status = "completed"
        task.completed_at = datetime.now()

    async def _run_tests(self, task: AgentTask):
        """Run tests for a file"""
        # This would integrate with pytest
        logger.info(f"🧪 Running tests for {task.file_path}")

    async def _run_style_check(self, task: AgentTask):
        """Run style check for a file"""
        logger.info(f"🎨 Running style check for {task.file_path}")

    async def _run_security_scan(self, task: AgentTask):
        """Run security scan for a file"""
        logger.info(f"🔒 Running security scan for {task.file_path}")

    async def _check_and_alert(self):
        """Check for conditions needing alerts"""
        # Get critical alerts
        critical_alerts = [
            a for a in self.alerts
            if a.priority in [AlertPriority.CRITICAL, AlertPriority.HIGH]
            and not a.resolved_at
        ]

        if critical_alerts:
            # Notify user about critical issues
            for alert in critical_alerts:
                if alert.category in self.alert_handlers:
                    handler = self.alert_handlers[alert.category]
                    try:
                        handler(alert)
                    except Exception as e:
                        logger.error(f"Alert handler failed: {e}")

    def get_pending_alerts(self) -> List[ActionableAlert]:
        """Get all pending alerts"""
        return [a for a in self.alerts if not a.resolved_at]

    def resolve_alert(self, alert_id: str, by: str = "user"):
        """Mark an alert as resolved"""
        for alert in self.alerts:
            if alert.alert_id == alert_id:
                alert.resolved_at = datetime.now()
                alert.resolved_by = by
                logger.info(f"✅ Alert {alert_id} resolved by {by}")
                return True
        return False

    def get_status_report(self) -> Dict:
        """Get current manager status"""
        return {
            "running": self.running,
            "total_alerts": len(self.alerts),
            "pending_alerts": len(self.get_pending_alerts()),
            "auto_fixed": len([a for a in self.alerts if a.resolved_by == "auto"]),
            "files_watched": len(self.file_hashes),
            "learning_patterns": len(self.learning.style_patterns),
            "fix_success_rate": self.learning._calculate_overall_success_rate(),
        }


# Convenience function
async def start_controlling_manager(project_root: str = ".", watch_patterns: Optional[List[str]] = None) -> ControllingManager:
    """Start the controlling manager"""
    manager = ControllingManager(project_root, watch_patterns)

    # Start in background
    asyncio.create_task(manager.start())

    return manager
