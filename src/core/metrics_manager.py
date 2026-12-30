"""
Enhanced Metrics Collection System with Database Backend

This module provides a centralized system for collecting, aggregating, and analyzing
system metrics with support for different metric types and real-time analysis.
"""
import asyncio
import json
import logging
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Tuple, Union

from .db import Database

logger = logging.getLogger(__name__)

_background_tasks: Set[asyncio.Task] = set()


def _track_background_task(coroutine) -> asyncio.Task:
    """Track an async metric task so callers can await it during cleanup."""
    task = asyncio.get_running_loop().create_task(coroutine)
    _background_tasks.add(task)
    task.add_done_callback(_background_tasks.discard)
    return task


async def wait_for_background_tasks() -> None:
    """Wait for pending metric initialization and collection tasks."""
    await asyncio.sleep(0)
    while _background_tasks:
        pending = list(_background_tasks)
        await asyncio.gather(*pending, return_exceptions=True)
        await asyncio.sleep(0)


class MetricType:
    """Supported metric types."""
    COUNTER = 'counter'
    GAUGE = 'gauge'
    HISTOGRAM = 'histogram'
    SUMMARY = 'summary'

@dataclass
class Metric:
    """Represents a single metric measurement with enhanced metadata."""
    name: str
    value: Any
    metric_type: str = MetricType.GAUGE
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    tags: Dict[str, str] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert metric to dictionary for serialization."""
        return {'name': self.name, 'value': self.value, 'type': self.metric_type, 'timestamp': self.timestamp.isoformat(), 'tags': self.tags, 'metadata': self.metadata}

class MetricsManager:
    """
    Enhanced metrics collection and analysis system with database backend.

    Features:
    - Multiple metric types (counters, gauges, histograms, summaries)
    - Tag-based filtering and aggregation
    - Automatic aggregation and rollup
    - Alerting on metric thresholds
    - Database persistence with SQLite/PostgreSQL support
    - Caching for improved performance
    """

    def __init__(self, db: Optional[Database]=None, retention_period: timedelta=timedelta(days=7)):
        if db is None:
            from .db import db as default_db
            db = default_db
        self.db = db
        self.metrics: Dict[str, List[Metric]] = {}
        self.metadata: Dict[str, Dict[str, Any]] = {}
        self.retention_period = retention_period
        self.alert_rules: Dict[str, Dict] = {}
        self.alert_handlers: Dict[str, Callable] = {}
        self._last_cleanup = datetime.now(timezone.utc)
        self._metrics_cache: Dict[str, List[Dict[str, Any]]] = {}
        self._error_cache: List[Dict[str, Any]] = []
        self._tables_ready = False
        self._init_task: Optional[asyncio.Task] = None
        try:
            self._init_task = _track_background_task(self._ensure_tables())
        except RuntimeError:
            pass  # no running loop — tables init lazily on first async use

    async def _ensure_tables(self) -> None:
        """Initialize tables once, lazily if no event loop was running at init."""
        if not self._tables_ready:
            if not hasattr(self.db, "conn") and hasattr(self.db, "connect"):
                await self.db.connect()
            await self._initialize_tables()
            self._tables_ready = True

    def _schedule_metric_collection(
        self,
        name: str,
        value: Any,
        metric_type: str,
        tags: Optional[Dict[str, str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Schedule async metric collection from synchronous methods."""
        coroutine = self.collect_metric(
            name=name,
            value=value,
            metric_type=metric_type,
            tags=tags,
            metadata=metadata,
        )
        try:
            _track_background_task(coroutine)
        except RuntimeError:
            asyncio.run(coroutine)

    async def _initialize_tables(self) -> None:
        """Initialize database tables if they don't exist."""
        try:
            await self.db.execute('\n                CREATE TABLE IF NOT EXISTS metrics (\n                    id INTEGER PRIMARY KEY AUTOINCREMENT,\n                    name TEXT NOT NULL,\n                    value REAL NOT NULL,\n                    tags TEXT,\n                    metadata TEXT,\n                    timestamp TIMESTAMP NOT NULL\n                )\n            ')
            await self.db.execute('\n                CREATE TABLE IF NOT EXISTS error_logs (\n                    id INTEGER PRIMARY KEY AUTOINCREMENT,\n                    error_type TEXT NOT NULL,\n                    message TEXT NOT NULL,\n                    context TEXT,\n                    timestamp TIMESTAMP NOT NULL\n                )\n            ')
            await self.db.execute('CREATE INDEX IF NOT EXISTS idx_metrics_name ON metrics(name)')
            await self.db.execute('CREATE INDEX IF NOT EXISTS idx_metrics_timestamp ON metrics(timestamp)')
            await self.db.execute('CREATE INDEX IF NOT EXISTS idx_error_logs_timestamp ON error_logs(timestamp)')
            logger.info('Database tables initialized successfully')
        except Exception as e:
            logger.error(f'Failed to initialize database tables: {e}')
            raise

    async def _cleanup_old_metrics(self) -> None:
        """Remove metrics older than the retention period."""
        now = datetime.now(timezone.utc)
        if now - self._last_cleanup < timedelta(hours=1):
            return
        try:
            cutoff = now - self.retention_period
            await self.db.execute('DELETE FROM metrics WHERE timestamp < ?', (cutoff,))
            self._last_cleanup = now
            logger.info(f'Cleaned up metrics older than {cutoff}')
        except Exception as e:
            logger.error(f'Failed to clean up old metrics: {e}')
            raise

    def _check_alerts(self, metric: Metric) -> None:
        """Check if the metric triggers any alert rules."""
        if metric.name not in self.alert_rules:
            return
        rule = self.alert_rules[metric.name]
        condition = rule.get('condition')
        threshold = rule.get('threshold')
        if condition == 'gt' and metric.value > threshold:
            self._trigger_alert(metric, rule)
        elif condition == 'lt' and metric.value < threshold:
            self._trigger_alert(metric, rule)
        elif condition == 'eq' and metric.value == threshold:
            self._trigger_alert(metric, rule)

    def _trigger_alert(self, metric: Metric, rule: Dict) -> None:
        """Trigger an alert for the given metric and rule."""
        alert_name = f'{metric.name}.alert'
        alert_message = f"Alert '{rule.get('name', 'unnamed')}': {metric.name} = {metric.value} {rule['condition']} {rule['threshold']}"
        logger.warning(alert_message)
        if alert_name in self.alert_handlers:
            try:
                self.alert_handlers[alert_name](metric, rule)
            except Exception as e:
                logger.error(f'Error in alert handler for {alert_name}: {e}')

    async def log_metric(self, name: str, value: float, tags: Optional[Dict[str, str]]=None, metadata: Optional[Dict[str, Any]]=None) -> None:
        """
        Log a metric to the database.

        Args:
            name: Metric name
            value: Numeric value of the metric
            tags: Optional key-value pairs for filtering/grouping
            metadata: Additional context about the metric
        """
        await self._ensure_tables()
        try:
            timestamp = datetime.now(timezone.utc)
            tags_json = json.dumps(tags) if tags else None
            metadata_json = json.dumps(metadata) if metadata else None
            await self.db.execute('\n                INSERT INTO metrics (name, value, tags, metadata, timestamp)\n                VALUES (?, ?, ?, ?, ?)\n                ', (name, float(value), tags_json, metadata_json, timestamp))
            if name not in self._metrics_cache:
                self._metrics_cache[name] = []
            self._metrics_cache[name].append({'value': value, 'tags': tags, 'metadata': metadata, 'timestamp': timestamp})
            if len(self._metrics_cache[name]) > 1000:
                self._metrics_cache[name] = self._metrics_cache[name][-1000:]
            logger.debug(f'Logged metric: {name}={value}')
            if datetime.now(timezone.utc) - self._last_cleanup > timedelta(hours=1):
                await self._cleanup_old_metrics()
        except Exception as e:
            logger.error(f'Failed to log metric: {e}')
            await self._handle_db_connection_error(e)
            raise

    async def log_error(self, error_type: str, message: str, context: Optional[Dict[str, Any]]=None) -> None:
        """
        Log an error to the database.

        Args:
            error_type: Type/category of the error
            message: Error message
            context: Additional context about the error
        """
        await self._ensure_tables()
        try:
            context_json = json.dumps(context) if context else None
            timestamp = datetime.now(timezone.utc)
            await self.db.execute('\n                INSERT INTO error_logs (error_type, message, context, timestamp)\n                VALUES (?, ?, ?, ?)\n                ', (error_type, message, context_json, timestamp))
            self._error_cache.append({'error_type': error_type, 'message': message, 'context': context, 'timestamp': timestamp})
            if len(self._error_cache) > 1000:
                self._error_cache = self._error_cache[-1000:]
            logger.debug(f'Logged error: {error_type} - {message}')
        except Exception as e:
            logger.error(f'Failed to log error: {e}')
            await self._handle_db_connection_error(e)
            raise

    async def get_metrics(self, name: Optional[str]=None, start_time: Optional[datetime]=None, end_time: Optional[datetime]=None, limit: int=100) -> List[Dict[str, Any]]:
        """
        Retrieve metrics with optional filters.

        Args:
            name: Filter by metric name
            start_time: Include only metrics after this time
            end_time: Include only metrics before this time
            limit: Maximum number of results to return

        Returns:
            List of metric records as dictionaries
        """
        await self._ensure_tables()
        try:
            query = 'SELECT * FROM metrics WHERE 1=1'
            params = []
            if name:
                query += ' AND name = ?'
                params.append(name)
            if start_time:
                query += ' AND timestamp >= ?'
                params.append(start_time)
            if end_time:
                query += ' AND timestamp <= ?'
                params.append(end_time)
            query += ' ORDER BY timestamp DESC LIMIT ?'
            params.append(limit)
            results = await self.db.fetch_all(query, tuple(params))
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f'Failed to get metrics: {e}')
            await self._handle_db_connection_error(e)
            raise

    async def _handle_db_connection_error(self, error: Exception) -> None:
        """
        Handle database connection errors and attempt to recover.

        Args:
            error: The exception that was raised
        """
        logger.error(f'Database connection error: {error}')
        error_context = {'error_type': 'database_connection_error', 'message': str(error), 'timestamp': datetime.now(timezone.utc).isoformat()}
        logger.error(f'Database error context: {error_context}')

    async def collect_metric(self, name: str, value: Any, metric_type: str=MetricType.GAUGE, tags: Optional[Dict[str, str]]=None, metadata: Optional[Dict[str, Any]]=None) -> Dict[str, Any]:
        """
        Backward-compatible method to collect a metric.

        Args:
            name: Metric name (e.g., 'http_requests_total')
            value: Metric value (numeric for most types)
            metric_type: Type of metric (counter, gauge, histogram, summary)
            tags: Key-value pairs for filtering/grouping
            metadata: Additional context about the metric

        Returns:
            Dictionary representation of the logged metric
        """
        await self.log_metric(name=name, value=float(value) if value is not None else 0.0, tags=tags, metadata={'type': metric_type, **(metadata or {})})
        metric = {'name': name, 'value': value, 'type': metric_type, 'timestamp': datetime.now(timezone.utc).isoformat(), 'tags': tags or {}, 'metadata': metadata or {}}
        if name not in self.metrics:
            self.metrics[name] = []
        self.metrics[name].append(metric)
        return metric

    def register_metric(self, name: str, description: str, metric_type: str=MetricType.GAUGE, default_value: Any=0, tags: Optional[Dict[str, str]]=None) -> None:
        """
        Register a new metric with the given name and type.

        Args:
            name: Name of the metric
            description: Human-readable description
            metric_type: Type of metric (counter, gauge, histogram, summary)
            default_value: Initial value for the metric
            tags: Optional tags for the metric
        """
        if name not in self.metrics:
            self.metrics[name] = []
            self.metadata[name] = {'description': description, 'type': metric_type, 'created_at': datetime.now(timezone.utc), 'tags': tags or {}}
            if default_value is not None:
                self._schedule_metric_collection(
                    name=name,
                    value=default_value,
                    metric_type=metric_type,
                    tags=tags,
                )
        logger.debug(f'Registered metric: {name} (type: {metric_type})')

    def increment_counter(self, name: str, value: int=1, tags: Optional[Dict[str, str]]=None, metadata: Optional[Dict[str, Any]]=None) -> None:
        """
        Increment a counter metric.

        Args:
            name: Name of the counter (will be prefixed with 'counter.')
            value: Value to increment by (default: 1)
            tags: Optional tags for filtering/grouping
            metadata: Additional context about the metric
        """
        full_name = f'counter.{name}'
        self._schedule_metric_collection(
            name=full_name,
            value=value,
            metric_type=MetricType.COUNTER,
            tags=tags,
            metadata=metadata or {},
        )

    def set_gauge(self, name: str, value: float, tags: Optional[Dict[str, str]]=None, metadata: Optional[Dict[str, Any]]=None) -> None:
        """Set a gauge metric value."""
        self._schedule_metric_collection(
            name=f'gauge.{name}',
            value=float(value),
            metric_type=MetricType.GAUGE,
            tags=tags,
            metadata=metadata or {},
        )

    def observe_histogram(self, name: str, value: float, buckets: Optional[List[float]]=None, tags: Optional[Dict[str, str]]=None, metadata: Optional[Dict[str, Any]]=None) -> None:
        """Observe a value in a histogram."""
        if buckets is None:
            buckets = [0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10]
        metadata = metadata or {}
        metadata['buckets'] = buckets
        self._schedule_metric_collection(
            name=f'histogram.{name}',
            value=float(value),
            metric_type=MetricType.HISTOGRAM,
            tags=tags,
            metadata=metadata,
        )
        for bucket in sorted(buckets):
            if value <= bucket:
                self.increment_counter(f'histogram_{name}_bucket', tags={'le': str(bucket), **(tags or {})}, metadata=metadata)
        self.increment_counter(f'histogram_{name}_count', tags=tags)
        self._schedule_metric_collection(
            name=f'histogram_{name}_sum',
            value=float(value),
            metric_type=MetricType.COUNTER,
            tags=tags,
            metadata=metadata,
        )

    def record_summary(self, name: str, value: float, quantiles: Optional[List[float]]=None, tags: Optional[Dict[str, str]]=None, metadata: Optional[Dict[str, Any]]=None) -> None:
        """Record a value in a summary (for quantile calculations)."""
        if quantiles is None:
            quantiles = [0.5, 0.9, 0.95, 0.99]
        metadata = metadata or {}
        metadata['quantiles'] = quantiles
        self._schedule_metric_collection(
            name=f'summary.{name}',
            value=float(value),
            metric_type=MetricType.SUMMARY,
            tags=tags,
            metadata=metadata,
        )

    def time_it(self, name: str, tags: Optional[Dict[str, str]]=None):
        """Context manager for timing code blocks."""
        return TimerContext(self, name, tags)

    def register_alert(self, name: str, condition: Callable[['Metric'], bool], handler: Callable[['Metric'], None], severity: str='warning') -> None:
        """Register an alert rule."""
        self.alert_rules[name] = {'condition': condition, 'severity': severity}
        self.alert_handlers[name] = handler

    def _check_alerts(self, metric: Metric) -> None:
        """Check if any alert conditions are met."""
        for alert_name, rule in self.alert_rules.items():
            try:
                if rule['condition'](metric):
                    self.alert_handlers[alert_name](metric)
            except Exception as e:
                logger.error(f'Error in alert handler {alert_name}: {e}', exc_info=True)

    def get_metric(self, name: str) -> List[Metric]:
        """Get all measurements for a metric."""
        return self.metrics.get(name, [])

    def query(self, name: str, start_time: Optional[datetime]=None, end_time: Optional[datetime]=None, tags: Optional[Dict[str, str]]=None, agg: Optional[str]=None) -> List[Dict[str, Any]]:
        """
        Query metrics with filtering and aggregation.

        Args:
            name: Metric name to query
            start_time: Include metrics after this time
            end_time: Include metrics before this time
            tags: Filter by tag values
            agg: Aggregation function (sum, avg, min, max, count)

        Returns:
            List of matching metric values with timestamps
        """
        if name not in self.metrics:
            return []
        metrics = self.metrics[name]
        if start_time:
            metrics = [m for m in metrics if m.timestamp >= start_time]
        if end_time:
            metrics = [m for m in metrics if m.timestamp <= end_time]
        if tags:
            metrics = [m for m in metrics if all((m.tags.get(k) == v for k, v in tags.items()))]
        if agg and metrics:
            values = [m.value for m in metrics]
            if agg == 'sum':
                return [{'value': sum(values), 'timestamp': metrics[-1].timestamp}]
            elif agg == 'avg':
                return [{'value': sum(values) / len(values), 'timestamp': metrics[-1].timestamp}]
            elif agg == 'min':
                return [{'value': min(values), 'timestamp': metrics[-1].timestamp}]
            elif agg == 'max':
                return [{'value': max(values), 'timestamp': metrics[-1].timestamp}]
            elif agg == 'count':
                return [{'value': len(values), 'timestamp': metrics[-1].timestamp}]
        return [{'value': m.value, 'timestamp': m.timestamp, 'tags': m.tags, 'metadata': m.metadata} for m in metrics]

    def save_to_file(self, filepath: Union[str, Path]) -> None:
        """Save metrics to a JSON file."""
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {'metrics': {name: [m.to_dict() for m in metrics] for name, metrics in self.metrics.items()}, 'timestamp': datetime.now(timezone.utc).isoformat()}
        with open(path, 'w') as f:
            json.dump(data, f, indent=2, default=str)

    @classmethod
    def load_from_file(cls, filepath: Union[str, Path]) -> 'MetricsManager':
        """Load metrics from a JSON file."""
        path = Path(filepath)
        if not path.exists():
            return cls()
        with open(path, 'r') as f:
            data = json.load(f)
        manager = cls()
        for name, metrics_data in data.get('metrics', {}).items():
            manager.metrics[name] = [Metric(name=m['name'], value=m['value'], metric_type=m.get('type', MetricType.GAUGE), timestamp=datetime.fromisoformat(m['timestamp']), tags=m.get('tags', {}), metadata=m.get('metadata', {})) for m in metrics_data]
        return manager

class TimerContext:
    """Context manager for timing code blocks."""

    def __init__(self, manager: MetricsManager, name: str, tags: Optional[Dict[str, str]]=None):
        self.manager = manager
        self.name = name
        self.tags = tags or {}
        self.start_time = None

    def __enter__(self):
        self.start_time = time.time()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time
        self.manager.observe_histogram(f'{self.name}_duration_seconds', duration, tags=self.tags)
        if exc_type is not None:
            self.manager.increment_counter(f'{self.name}_errors', tags={'error': exc_type.__name__, **self.tags})
        return False

    def get_counter_value(self, name: str) -> int:
        """
        Gets the current value of a counter.

        Args:
            name: Name of the counter

        Returns:
            The current value of the counter (sum of all increments)
        """
        counter_name = f'counter.{name}'
        if counter_name not in self.metrics:
            return 0
        return sum((metric.value for metric in self.metrics[counter_name]))

    def get_metric(self, name: str) -> List[Metric]:
        """
        Retrieves all measurements for a given metric.
        """
        return self.metrics.get(name, [])

    def register_metric(self, name: str, description: str, metric_type: str, default_value: Any=0, tags: Optional[Dict[str, str]]=None) -> None:
        """
        Register a new metric with the given name and type.

        Args:
            name: Name of the metric
            description: Human-readable description
            metric_type: Type of metric (counter, gauge, histogram, summary)
            default_value: Initial value for the metric
            tags: Optional tags for the metric
        """
        if name not in self.metrics:
            self.metrics[name] = []
            self.metadata[name] = {'description': description, 'type': metric_type, 'created_at': datetime.now(timezone.utc), 'tags': tags or {}}
            self.record(name, default_value, tags=tags)

    def register_metric(self, name: str, description: str, metric_type: str, default_value: Any=0, tags: Optional[Dict[str, str]]=None) -> None:
        """
        Register a new metric with the given name and type.

        Args:
            name: Name of the metric
            description: Human-readable description
            metric_type: Type of metric (counter, gauge, histogram, summary)
            default_value: Initial value for the metric
            tags: Optional tags for the metric
        """
        if name not in self.metrics:
            self.metrics[name] = []
            self.metadata[name] = {'description': description, 'type': metric_type, 'created_at': datetime.now(timezone.utc), 'tags': tags or {}}
            self.record(name, default_value, tags=tags)
metrics_manager: Optional[MetricsManager] = None

async def init_metrics_manager(db: Database) -> MetricsManager:
    """Initialize the global metrics manager with a database connection."""
    global metrics_manager
    metrics_manager = MetricsManager(db)
    if metrics_manager._init_task is not None:
        await asyncio.gather(metrics_manager._init_task, return_exceptions=True)
    if not metrics_manager._tables_ready:
        await metrics_manager._ensure_tables()
    return metrics_manager
if __name__ == '__main__':
    import asyncio

    async def example():
        db = Database()
        await db.connect()
        manager = await init_metrics_manager(db)
        await manager.log_metric('cpu_usage', 75.5, {'host': 'server1'})
        await manager.log_metric('memory_usage', 45.2, {'host': 'server1'})
        try:
            1 / 0
        except Exception as e:
            await manager.log_error('division_error', str(e), {'operation': 'division'})
        metrics = await manager.get_metrics(limit=5)
        print('Recent metrics:')
        for m in metrics:
            print(f'- {m['name']}: {m['value']} at {m['timestamp']}')
        await db.close()
    asyncio.run(example())
    metrics_manager.collect_metric('database.latency', 120, tags={'db': 'supabase'})
    metrics_manager.collect_metric('database.latency', 150, tags={'db': 'supabase'})
    db_latency = metrics_manager.get_metric('database.latency')
    print(f"Collected {len(db_latency)} measurements for 'database.latency':")
    for metric in db_latency:
        print(f'- Value: {metric.value}, Tags: {metric.tags}, Timestamp: {metric.timestamp}')
