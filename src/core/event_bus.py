"""
AQUAL Event Bus - Event-Driven Architecture

This module implements a central event bus for system-wide communication,
replacing polling-based architectures with reactive event handling.

AQUAL-Principles:
- Reactive: Components react to events instead of polling
- Decoupled: Components don't need to know about each other
- Observable: All events are logged and traceable
- Resilient: Failed handlers don't crash the system
"""

import asyncio
import sys
import threading
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from pathlib import Path
from typing import Any, Awaitable, Callable, Dict, List, Optional

PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.core.aqual_logger import get_logger

logger = get_logger("EventBus")


class EventType(Enum):
    """System-wide event types."""

    TASK_CREATED = auto()
    TASK_STARTED = auto()
    TASK_COMPLETED = auto()
    TASK_FAILED = auto()
    TASK_CANCELLED = auto()
    AGENT_INITIALIZED = auto()
    AGENT_HEALTH_CHANGED = auto()
    AGENT_FAILED = auto()
    CODE_CHANGED = auto()
    CODE_ANALYZED = auto()
    CODE_REFACTORED = auto()
    TEST_STARTED = auto()
    TEST_PASSED = auto()
    TEST_FAILED = auto()
    TEST_SKIPPED = auto()
    SYSTEM_STARTED = auto()
    SYSTEM_SHUTDOWN = auto()
    HEALTH_CHECK_COMPLETED = auto()
    ERROR_DETECTED = auto()
    HEALING_STARTED = auto()
    HEALING_COMPLETED = auto()
    HEALING_FAILED = auto()


@dataclass
class Event:
    """
    Immutable event object.

    Attributes:
        type: Type of event
        data: Event payload
        timestamp: When the event occurred
        source: Component that emitted the event
        trace_id: For distributed tracing
        metadata: Additional metadata
    """

    type: EventType
    data: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)
    source: str = "Unknown"
    trace_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary for serialization."""
        return {
            "type": self.type.name,
            "data": self.data,
            "timestamp": self.timestamp.isoformat(),
            "source": self.source,
            "trace_id": self.trace_id,
            "metadata": self.metadata,
        }


class EventBus:
    """
    Central event bus for system-wide communication.

    Features:
    - Async event processing
    - Multiple subscribers per event type
    - Error isolation (failed handlers don't affect others)
    - Event history for debugging
    - Graceful shutdown

    Usage:
        bus = EventBus()

        # Subscribe to events
        @bus.subscribe(EventType.TASK_COMPLETED)
        async def on_task_complete(event: Event):
            print(f"Task {event.data['task_id']} completed!")

        # Publish events
        await bus.publish(Event(
            type=EventType.TASK_COMPLETED,
            data={"task_id": "123"},
            source="Supervisor"
        ))

        # Start processing
        await bus.start()
    """

    def __init__(self, max_history: int = 1000):
        """
        Initialize event bus.

        Args:
            max_history: Maximum number of events to keep in history
        """
        self._subscribers: Dict[EventType, List[Callable]] = defaultdict(list)
        self._event_queue: Optional[asyncio.Queue] = None  # lazy: bound to the loop of start()
        self._running = False
        self._processor_task: Optional[asyncio.Task] = None
        self._event_history: List[Event] = []
        self._max_history = max_history
        self._lock = threading.Lock()
        self._processor_errors = 0
        self._stats = {
            "events_published": 0,
            "events_processed": 0,
            "handler_errors": 0,
        }
        logger.info("EventBus initialized", max_history=max_history)

    def subscribe(self, event_type: EventType, handler: Optional[Callable] = None):
        """
        Subscribe to an event type.

        Can be used as a decorator or called directly:

        As decorator:
            @bus.subscribe(EventType.TASK_COMPLETED)
            async def handler(event):
                pass

        Direct call:
            bus.subscribe(EventType.TASK_COMPLETED, handler)

        Args:
            event_type: Type of event to subscribe to
            handler: Handler function (optional if used as decorator)

        Returns:
            Handler function (for decorator pattern)
        """

        def decorator(func: Callable) -> Callable:
            self._subscribers[event_type].append(func)
            logger.debug(
                "Handler subscribed", event_type=event_type.name, handler=func.__name__
            )
            return func

        if handler is None:
            return decorator
        else:
            return decorator(handler)

    def unsubscribe(self, event_type: EventType, handler: Callable):
        """
        Unsubscribe a handler from an event type.

        Args:
            event_type: Type of event
            handler: Handler function to remove
        """
        if handler in self._subscribers[event_type]:
            self._subscribers[event_type].remove(handler)
            logger.debug(
                "Handler unsubscribed",
                event_type=event_type.name,
                handler=handler.__name__,
            )

    async def publish(self, event: Event):
        """
        Publish an event to all subscribers.

        Args:
            event: Event to publish
        """
        await self._q().put(event)
        with self._lock:
            self._stats["events_published"] += 1
            self._event_history.append(event)
            if len(self._event_history) > self._max_history:
                self._event_history = self._event_history[-self._max_history :]
        logger.debug(
            "Event published",
            event_type=event.type.name,
            source=event.source,
            trace_id=event.trace_id,
        )


    def _q(self) -> "asyncio.Queue":
        """Return the queue, creating it lazily on the current running loop."""
        if self._event_queue is None:
            self._event_queue = asyncio.Queue()
        return self._event_queue

    async def start(self):
        """Start processing events."""
        if self._running:
            logger.warning("EventBus already running")
            return
        self._running = True
        old_task = self._processor_task
        if old_task is not None and not old_task.done():
            try:
                old_task.cancel()
            except Exception:
                pass
        self._processor_task = asyncio.create_task(self._process_events())
        logger.info("EventBus started")

    async def stop(self):
        """Stop processing events gracefully."""
        if not self._running:
            return
        logger.info("EventBus stopping...")
        self._running = False
        if self._processor_task:
            self._processor_task.cancel()
            try:
                await self._processor_task
            except asyncio.CancelledError:
                pass
        self._event_queue = None  # reset queue to allow loop reuse
        logger.info("EventBus stopped", stats=self._stats)

    async def _process_events(self):
        """Process events from the queue."""
        logger.info("Event processor started")
        while self._running:
            try:
                event = await asyncio.wait_for(self._q().get(), timeout=0.1)
                await self._handle_event(event)
                with self._lock:
                    self._stats["events_processed"] += 1
            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                raise
            except Exception as e:
                self._processor_errors += 1
                if self._processor_errors == 1:
                    logger.error("Error in event processor (suppressing repeats)", error=str(e))
                if self._processor_errors >= 3:
                    logger.error("EventBus processor stopped after repeated errors", errors=self._processor_errors)
                    self._running = False
                await asyncio.sleep(0.1)

    async def _handle_event(self, event: Event):
        """
        Handle an event by calling all subscribers.

        Args:
            event: Event to handle
        """
        handlers = self._subscribers.get(event.type, [])
        if not handlers:
            logger.debug("No handlers for event", event_type=event.type.name)
            return
        logger.debug(
            "Handling event", event_type=event.type.name, handler_count=len(handlers)
        )
        for handler in handlers:
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(event)
                else:
                    await asyncio.get_event_loop().run_in_executor(None, handler, event)
            except Exception as e:
                with self._lock:
                    self._stats["handler_errors"] += 1
                logger.error(
                    "Handler failed",
                    handler=handler.__name__,
                    event_type=event.type.name,
                    error=str(e),
                )

    def get_stats(self) -> Dict[str, Any]:
        """Get event bus statistics."""
        with self._lock:
            return {
                **self._stats,
                "queue_size": self._q().qsize(),
                "subscriber_count": sum(
                    (len(handlers) for handlers in self._subscribers.values())
                ),
                "history_size": len(self._event_history),
            }

    def get_history(
        self, event_type: Optional[EventType] = None, limit: int = 100
    ) -> List[Event]:
        """
        Get event history.

        Args:
            event_type: Filter by event type (optional)
            limit: Maximum number of events to return

        Returns:
            List of events
        """
        with self._lock:
            events = self._event_history
            if event_type:
                events = [e for e in events if e.type == event_type]
            return events[-limit:]

    async def wait_for_event(
        self, event_type: EventType, timeout: float = 10.0
    ) -> Optional[Event]:
        """
        Wait for a specific event type.

        Useful for testing or synchronization.

        Args:
            event_type: Type of event to wait for
            timeout: Maximum time to wait in seconds

        Returns:
            Event if received, None if timeout
        """
        future = asyncio.Future()

        async def handler(event: Event):
            if not future.done():
                future.set_result(event)

        self.subscribe(event_type, handler)
        try:
            event = await asyncio.wait_for(future, timeout=timeout)
            return event
        except asyncio.TimeoutError:
            return None
        finally:
            self.unsubscribe(event_type, handler)


_event_bus: Optional[EventBus] = None
_bus_lock = threading.Lock()


def get_event_bus() -> EventBus:
    """
    Get the global event bus instance.

    Returns:
        Global EventBus instance
    """
    global _event_bus
    with _bus_lock:
        if _event_bus is None:
            _event_bus = EventBus()
        return _event_bus


if __name__ == "__main__":
    "\n    AQUAL-Healthcheck: Verify event bus functionality.\n"
    import asyncio

    print("=== EventBus Health Check ===\n")

    async def test_event_bus():
        bus = EventBus()
        events_received = []

        @bus.subscribe(EventType.TASK_COMPLETED)
        async def handler(event: Event):
            events_received.append(event)
            print(f"✅ Received event: {event.type.name}")

        await bus.start()
        await bus.publish(
            Event(
                type=EventType.TASK_COMPLETED,
                data={"task_id": "test_123"},
                source="HealthCheck",
            )
        )
        await asyncio.sleep(0.2)
        assert len(events_received) == 1, "Event not received"
        print("✅ Event published and received")
        stats = bus.get_stats()
        print(f"✅ Stats: {stats}")
        history = bus.get_history()
        assert len(history) == 1, "Event not in history"
        print("✅ Event history working")
        await bus.stop()
        print("✅ Bus stopped gracefully")
        print("\n=== Health Check Complete ===")

    asyncio.run(test_event_bus())
