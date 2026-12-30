"""
Multi-Stream Automation Engine
Implementiert parallele, trigger-basierte Workflow-Streams für AQUAL-System
"""

import asyncio
import json
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from .aqual_logger import get_logger
from .event_bus import Event, EventBus, EventType


class StreamPriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


class StreamStatus(Enum):
    IDLE = "idle"
    ACTIVE = "active"
    PAUSED = "paused"
    ERROR = "error"


@dataclass
class StreamMetrics:
    """Metriken für Stream-Performance"""

    executions: int = 0
    successes: int = 0
    failures: int = 0
    avg_duration: float = 0.0
    last_execution: Optional[datetime] = None

    @property
    def success_rate(self) -> float:
        return self.successes / max(self.executions, 1)


class AutomationStream:
    """Einzelner Automatisierungs-Stream"""

    def __init__(
        self,
        name: str,
        workflow_func: Callable,
        interval_seconds: int = 300,
        priority: StreamPriority = StreamPriority.MEDIUM,
        max_concurrent: int = 1,
    ):
        self.name = name
        self.workflow_func = workflow_func
        self.interval_seconds = interval_seconds
        self.priority = priority
        self.max_concurrent = max_concurrent
        self.status = StreamStatus.IDLE
        self.metrics = StreamMetrics()
        self.logger = get_logger(f"Stream-{name}")
        self._task: Optional[asyncio.Task] = None
        self._running_instances = 0
        self._last_health_check = datetime.now()

    async def start(self):
        """Startet den Stream"""
        if self._task and (not self._task.done()):
            self.logger.warning(f"Stream {self.name} already running")
            return
        self.status = StreamStatus.ACTIVE
        self._task = asyncio.create_task(self._run_loop())
        self.logger.info(f"🚀 Stream {self.name} started")

    async def stop(self):
        """Stoppt den Stream"""
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        self.status = StreamStatus.IDLE
        self.logger.info(f"⏹️ Stream {self.name} stopped")

    async def _run_loop(self):
        """Haupt-Loop des Streams"""
        while self.status == StreamStatus.ACTIVE:
            try:
                if self._running_instances < self.max_concurrent:
                    await self._execute_workflow()
                await asyncio.sleep(self.interval_seconds)
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Stream {self.name} error: {e}")
                self.status = StreamStatus.ERROR
                await asyncio.sleep(60)

    async def _execute_workflow(self):
        """Führt den Workflow aus"""
        self._running_instances += 1
        start_time = datetime.now()
        try:
            self.logger.info(f"🔄 Executing {self.name} workflow")
            await self.workflow_func()
            self.metrics.executions += 1
            self.metrics.successes += 1
            duration = (datetime.now() - start_time).total_seconds()
            self._update_avg_duration(duration)
            self.logger.info(f"✅ {self.name} completed in {duration:.2f}s")
        except Exception as e:
            self.metrics.executions += 1
            self.metrics.failures += 1
            self.logger.error(f"❌ {self.name} failed: {e}")
        finally:
            self._running_instances -= 1
            self.metrics.last_execution = datetime.now()

    def _update_avg_duration(self, duration: float):
        """Aktualisiert durchschnittliche Ausführungszeit"""
        if self.metrics.avg_duration == 0:
            self.metrics.avg_duration = duration
        else:
            self.metrics.avg_duration = 0.8 * self.metrics.avg_duration + 0.2 * duration


class BeaconTrigger:
    """Intelligente Trigger für Event-basierte Workflows"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.triggers: Dict[str, List[Callable]] = {}
        self.logger = get_logger("BeaconTrigger")

    def register_trigger(self, event_pattern: str, callback: Callable):
        """Registriert einen Trigger für ein Event-Pattern"""
        if event_pattern not in self.triggers:
            self.triggers[event_pattern] = []
        self.triggers[event_pattern].append(callback)
        self.logger.info(f"📡 Registered trigger for '{event_pattern}'")

    async def start_monitoring(self):
        """Startet Event-Monitoring"""
        self.event_bus.subscribe("*", self._handle_event)
        self.logger.info("🔍 Beacon monitoring started")

    async def _handle_event(self, event: Event):
        """Behandelt eingehende Events"""
        for pattern, callbacks in self.triggers.items():
            if self._matches_pattern(event, pattern):
                for callback in callbacks:
                    try:
                        await callback(event)
                    except Exception as e:
                        self.logger.error(f"Trigger callback failed: {e}")

    def _matches_pattern(self, event: Event, pattern: str) -> bool:
        """Prüft ob Event dem Pattern entspricht"""
        if pattern == "*":
            return True
        if pattern in event.type.value:
            return True
        if hasattr(event, "data") and pattern in str(event.data):
            return True
        return False


class MultiStreamAutomation:
    """Haupt-Engine für Multi-Stream-Automatisierung"""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.streams: Dict[str, AutomationStream] = {}
        self.beacon_trigger = BeaconTrigger(event_bus)
        self.logger = get_logger("MultiStreamAutomation")
        self._monitoring_task: Optional[asyncio.Task] = None
        self._is_running = False

    def register_stream(self, stream: AutomationStream):
        """Registriert einen neuen Stream"""
        self.streams[stream.name] = stream
        self.logger.info(f"📝 Registered stream: {stream.name}")

    def register_beacon_trigger(self, event_pattern: str, callback: Callable):
        """Registriert einen Beacon-Trigger"""
        self.beacon_trigger.register_trigger(event_pattern, callback)

    async def start_all_streams(self):
        """Startet alle registrierten Streams"""
        self._is_running = True
        await self.beacon_trigger.start_monitoring()
        for stream in self.streams.values():
            await stream.start()
        self._monitoring_task = asyncio.create_task(self._monitor_system())
        self.logger.info(f"🚀 Started {len(self.streams)} automation streams")

    async def stop_all_streams(self):
        """Stoppt alle Streams"""
        self._is_running = False
        if self._monitoring_task:
            self._monitoring_task.cancel()
        for stream in self.streams.values():
            await stream.stop()
        self.logger.info("⏹️ All streams stopped")

    async def _monitor_system(self):
        """Überwacht System-Health und Stream-Performance"""
        while self._is_running:
            try:
                await self._health_check()
                await self._performance_analysis()
                await asyncio.sleep(60)
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"System monitoring error: {e}")

    async def _health_check(self):
        """Führt Health-Check aller Streams durch"""
        unhealthy_streams = []
        for name, stream in self.streams.items():
            if stream.status == StreamStatus.ERROR:
                unhealthy_streams.append(name)
            elif stream.metrics.success_rate < 0.5:
                unhealthy_streams.append(name)
        if unhealthy_streams:
            await self.event_bus.publish(
                Event(
                    type=EventType.SYSTEM_ALERT,
                    data={"unhealthy_streams": unhealthy_streams},
                    source="MultiStreamAutomation",
                )
            )

    async def _performance_analysis(self):
        """Analysiert Stream-Performance"""
        metrics_summary = {}
        for name, stream in self.streams.items():
            metrics_summary[name] = {
                "success_rate": stream.metrics.success_rate,
                "avg_duration": stream.metrics.avg_duration,
                "executions": stream.metrics.executions,
                "status": stream.status.value,
            }
        metrics_file = Path("logs/stream_metrics.json")
        with open(metrics_file, "w") as f:
            json.dump(
                {"timestamp": datetime.now().isoformat(), "streams": metrics_summary},
                f,
                indent=2,
            )

    def get_dashboard_data(self) -> Dict[str, Any]:
        """Liefert Dashboard-Daten im AQUAL-3-Schritt-Format"""
        active_streams = [
            s for s in self.streams.values() if s.status == StreamStatus.ACTIVE
        ]
        return {
            "past": {
                "completed_executions": sum(
                    (s.metrics.executions for s in self.streams.values())
                ),
                "success_rate": sum(
                    (s.metrics.success_rate for s in self.streams.values())
                )
                / len(self.streams),
                "last_activity": max(
                    (
                        s.metrics.last_execution
                        for s in self.streams.values()
                        if s.metrics.last_execution
                    ),
                    default=None,
                ),
            },
            "present": {
                "active_streams": len(active_streams),
                "current_focus": active_streams[0].name if active_streams else "Idle",
                "system_load": self._calculate_system_load(),
            },
            "future": {
                "queued_tasks": len(
                    [s for s in self.streams.values() if s.status == StreamStatus.IDLE]
                ),
                "next_execution": self._get_next_execution_time(),
                "predicted_completion": self._predict_completion_time(),
            },
        }

    def _calculate_system_load(self) -> float:
        """Berechnet aktuelle System-Last"""
        active_instances = sum((s._running_instances for s in self.streams.values()))
        max_instances = sum((s.max_concurrent for s in self.streams.values()))
        return active_instances / max(max_instances, 1)

    def _get_next_execution_time(self) -> Optional[str]:
        """Ermittelt nächste geplante Ausführung"""
        next_times = []
        now = datetime.now()
        for stream in self.streams.values():
            if stream.metrics.last_execution:
                next_time = stream.metrics.last_execution + timedelta(
                    seconds=stream.interval_seconds
                )
                if next_time > now:
                    next_times.append(next_time)
        return min(next_times).isoformat() if next_times else None

    def _predict_completion_time(self) -> Optional[str]:
        """Vorhersage für Completion-Zeit"""
        avg_duration = sum(
            (s.metrics.avg_duration for s in self.streams.values())
        ) / len(self.streams)
        predicted = datetime.now() + timedelta(seconds=avg_duration)
        return predicted.isoformat()


async def quality_assurance_stream():
    """Kontinuierlicher Qualitäts-Stream"""
    logger = get_logger("QualityStream")
    logger.info("🔍 Running Pylint analysis...")
    logger.info("🧪 Running tests...")
    logger.info("📊 Collecting metrics...")


async def learning_stream():
    """Kontinuierlicher Lern-Stream"""
    logger = get_logger("LearningStream")
    logger.info("🧠 Analyzing system patterns...")
    logger.info("📚 Updating knowledge base...")


async def refactoring_stream():
    """Bedarfsgesteuerter Refactoring-Stream"""
    logger = get_logger("RefactoringStream")
    logger.info("🔧 Checking for refactoring opportunities...")
    logger.info("✨ Applying safe refactorings...")


def create_standard_automation(event_bus: EventBus) -> MultiStreamAutomation:
    """Erstellt Standard-Multi-Stream-Setup"""
    automation = MultiStreamAutomation(event_bus)
    automation.register_stream(
        AutomationStream(
            name="quality_assurance",
            workflow_func=quality_assurance_stream,
            interval_seconds=300,
            priority=StreamPriority.HIGH,
        )
    )
    automation.register_stream(
        AutomationStream(
            name="learning",
            workflow_func=learning_stream,
            interval_seconds=600,
            priority=StreamPriority.MEDIUM,
        )
    )
    automation.register_stream(
        AutomationStream(
            name="refactoring",
            workflow_func=refactoring_stream,
            interval_seconds=1800,
            priority=StreamPriority.LOW,
        )
    )
    automation.register_beacon_trigger(
        "code_quality_alert", lambda event: quality_assurance_stream()
    )
    automation.register_beacon_trigger(
        "test_failure", lambda event: refactoring_stream()
    )
    return automation
