"""
📡 Event Bus — Real-time communication between Bot, Dashboard, and Lab

Simple publish/subscribe pattern for cross-pillar events:
- Bot publishes: user_query, lab_command
- Dashboard subscribes: updates metrics display
- Lab publishes: learning_progress, insight_gained

Enables reactive updates across all 3 pillars without polling.
"""

from typing import Dict, List, Callable, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import json
import asyncio
from collections import defaultdict


@dataclass
class Event:
    """Event structure for cross-pillar communication"""
    event_type: str
    source: str  # 'bot', 'dashboard', 'lab', 'system'
    data: Dict[str, Any]
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    event_id: str = field(default_factory=lambda: f"evt_{datetime.now().timestamp()}")


class EventBus:
    """
    📡 Event Bus — Publish/subscribe for Bot ↔ Dashboard ↔ Lab events
    
    Usage:
        # Get singleton instance
        bus = get_event_bus()
        
        # Subscribe to events
        bus.subscribe("lab_task_complete", on_lab_complete)
        
        # Publish events
        bus.publish("user_query", {"query": "...", "user_id": "123"})
    
    Events:
        - user_query: User sends message via Telegram
        - lab_task_start: Lab begins a task
        - lab_task_complete: Lab finishes task
        - insight_gained: Lab learned something new
        - metric_update: KPIs changed
        - decision_logged: New decision recorded
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.subscribers: Dict[str, List[Callable[[Event], None]]] = defaultdict(list)
        self.async_subscribers: Dict[str, List[Callable[[Event], Any]]] = defaultdict(list)
        self.event_history: List[Event] = []
        self.max_history = 100
        
        # Event log file for persistence
        self.event_log_file = self.workspace_path / ".ai_memory" / "aios_data" / "events.jsonl"
        self.event_log_file.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"📡 EventBus initialized")
    
    def subscribe(self, event_type: str, callback: Callable[[Event], None]):
        """Register synchronous callback for event type"""
        self.subscribers[event_type].append(callback)
    
    def subscribe_async(self, event_type: str, callback: Callable[[Event], Any]):
        """Register async callback for event type"""
        self.async_subscribers[event_type].append(callback)
    
    def unsubscribe(self, event_type: str, callback: Callable):
        """Remove callback from event type"""
        if callback in self.subscribers.get(event_type, []):
            self.subscribers[event_type].remove(callback)
        if callback in self.async_subscribers.get(event_type, []):
            self.async_subscribers[event_type].remove(callback)
    
    def publish(self, event_type: str, data: Dict[str, Any], source: str = 'system'):
        """
        Publish event to all subscribers
        
        Args:
            event_type: Type of event (e.g., 'user_query', 'lab_complete')
            data: Event data dict
            source: Which pillar published ('bot', 'dashboard', 'lab', 'system')
        """
        event = Event(event_type=event_type, source=source, data=data)
        
        # Add to history
        self.event_history.append(event)
        if len(self.event_history) > self.max_history:
            self.event_history.pop(0)
        
        # Persist to log
        self._persist_event(event)
        
        # Notify synchronous subscribers
        for callback in self.subscribers.get(event_type, []):
            try:
                callback(event)
            except Exception as e:
                print(f"⚠️ Error in event subscriber: {e}")
        
        # Notify async subscribers
        for callback in self.async_subscribers.get(event_type, []):
            try:
                if asyncio.iscoroutinefunction(callback):
                    # Schedule async callback
                    asyncio.create_task(callback(event))
                else:
                    callback(event)
            except Exception as e:
                print(f"⚠️ Error in async event subscriber: {e}")
    
    async def publish_async(self, event_type: str, data: Dict[str, Any], source: str = 'system'):
        """Async version of publish (for use in async contexts)"""
        self.publish(event_type, data, source)
    
    def _persist_event(self, event: Event):
        """Save event to log file"""
        try:
            with open(self.event_log_file, 'a') as f:
                f.write(json.dumps(event.__dict__, default=str) + '\n')
        except Exception as e:
            print(f"⚠️ Error persisting event: {e}")
    
    def get_recent_events(self, 
                         event_type: Optional[str] = None,
                         source: Optional[str] = None,
                         limit: int = 10) -> List[Event]:
        """Get recent events, optionally filtered"""
        events = []
        
        # First check in-memory history
        for event in reversed(self.event_history):
            if len(events) >= limit:
                break
            if event_type and event.event_type != event_type:
                continue
            if source and event.source != source:
                continue
            events.append(event)
        
        # If not enough, read from file
        if len(events) < limit and self.event_log_file.exists():
            try:
                with open(self.event_log_file, 'r') as f:
                    lines = f.readlines()
                    for line in reversed(lines):
                        if len(events) >= limit:
                            break
                        try:
                            data = json.loads(line.strip())
                            event = Event(**data)
                            if event_type and event.event_type != event_type:
                                continue
                            if source and event.source != source:
                                continue
                            # Avoid duplicates
                            if event.event_id not in [e.event_id for e in events]:
                                events.append(event)
                        except (json.JSONDecodeError, TypeError):
                            continue
            except Exception as e:
                print(f"⚠️ Error reading events: {e}")
        
        return list(reversed(events))  # Return oldest first
    
    def get_event_stats(self) -> Dict[str, int]:
        """Get count of events by type"""
        stats = defaultdict(int)
        for event in self.event_history:
            stats[event.event_type] += 1
        return dict(stats)


# ═══════════════════════════════════════════════════════════════════════
# Predefined Event Types (for consistency)
# ═══════════════════════════════════════════════════════════════════════

class EventTypes:
    """Standard event types used across pillars"""
    
    # Bot events
    USER_QUERY = "user_query"
    BOT_RESPONSE = "bot_response"
    BOT_COMMAND = "bot_command"
    
    # Lab events
    LAB_TASK_START = "lab_task_start"
    LAB_TASK_COMPLETE = "lab_task_complete"
    LAB_TASK_ERROR = "lab_task_error"
    INSIGHT_GAINED = "insight_gained"
    PATTERN_LEARNED = "pattern_learned"
    
    # Dashboard events
    METRIC_UPDATE = "metric_update"
    KPI_CHANGE = "kpi_change"
    
    # Decision events
    DECISION_LOGGED = "decision_logged"
    DECISION_OUTCOME = "decision_outcome"
    
    # System events
    SYSTEM_HEALTH = "system_health"
    ERROR_OCCURRED = "error_occurred"


# ═══════════════════════════════════════════════════════════════════════
# Singleton pattern
# ═══════════════════════════════════════════════════════════════════════

_event_bus_instance: Optional[EventBus] = None


def get_event_bus(workspace_path: Optional[Path] = None) -> EventBus:
    """Get or create singleton EventBus"""
    global _event_bus_instance
    if _event_bus_instance is None:
        _event_bus_instance = EventBus(workspace_path)
    return _event_bus_instance


def reset_event_bus():
    """Reset singleton (useful for testing)"""
    global _event_bus_instance
    _event_bus_instance = None


# ═══════════════════════════════════════════════════════════════════════
# Convenience functions for common operations
# ═══════════════════════════════════════════════════════════════════════

def publish_bot_command(command: str, user_id: str, args: Optional[List[str]] = None):
    """Publish bot command event"""
    bus = get_event_bus()
    bus.publish(EventTypes.BOT_COMMAND, {
        'command': command,
        'user_id': user_id,
        'args': args or []
    }, source='bot')


def publish_lab_complete(task: str, result: Dict[str, Any], duration_seconds: float):
    """Publish lab task completion"""
    bus = get_event_bus()
    bus.publish(EventTypes.LAB_TASK_COMPLETE, {
        'task': task,
        'result': result,
        'duration_seconds': duration_seconds
    }, source='lab')


def publish_insight(title: str, category: str, confidence: float, data: Optional[Dict] = None):
    """Publish insight gained from lab"""
    bus = get_event_bus()
    bus.publish(EventTypes.INSIGHT_GAINED, {
        'title': title,
        'category': category,
        'confidence': confidence,
        'data': data or {}
    }, source='lab')


def publish_metric_update(metric_name: str, old_value: Any, new_value: Any, source: str = 'system'):
    """Publish metric update"""
    bus = get_event_bus()
    bus.publish(EventTypes.METRIC_UPDATE, {
        'metric': metric_name,
        'old_value': old_value,
        'new_value': new_value,
        'delta': new_value - old_value if isinstance(old_value, (int, float)) and isinstance(new_value, (int, float)) else None
    }, source=source)


def publish_decision_logged(question: str, outcome: str, lessons: Optional[List[str]] = None):
    """Publish new decision to dashboard"""
    bus = get_event_bus()
    bus.publish(EventTypes.DECISION_LOGGED, {
        'question': question,
        'outcome': outcome,
        'lessons': lessons or []
    }, source='system')
