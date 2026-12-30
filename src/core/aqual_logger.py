"""
AQUAL-Compliant Structured Logger

This module provides a unified, structured logging system that replaces
the inconsistent logging patterns throughout the codebase.

AQUAL-Principles:
- Structured: JSON-formatted logs for easy parsing
- Observable: Trace IDs for distributed tracing
- Consistent: Single logging interface for entire system
- Resilient: Graceful fallback if logging fails
"""
import json
import sys
import threading
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, Optional


class LogLevel(Enum):
    """Log levels with semantic meaning."""
    DEBUG = 'debug'
    INFO = 'info'
    WARNING = 'warning'
    ERROR = 'error'
    CRITICAL = 'critical'
    SUCCESS = 'success'
    TASK = 'task'

@dataclass
class StructuredLogEntry:
    """Structured log entry for better observability."""
    timestamp: str
    level: LogLevel
    component: str
    message: str
    context: Dict[str, Any]
    trace_id: Optional[str] = None
    span_id: Optional[str] = None
    thread_id: Optional[int] = None

    def to_json(self) -> str:
        """Convert to JSON for structured logging."""
        data = asdict(self)
        data['level'] = self.level.value
        return json.dumps(data, default=str)

    def to_human_readable(self) -> str:
        """Convert to human-readable format for console."""
        emoji = {LogLevel.DEBUG: '🔍', LogLevel.INFO: 'ℹ️', LogLevel.WARNING: '⚠️', LogLevel.ERROR: '🔴', LogLevel.CRITICAL: '💥', LogLevel.SUCCESS: '✅', LogLevel.TASK: '🎯'}
        timestamp = datetime.fromisoformat(self.timestamp).strftime('%H:%M:%S')
        icon = emoji.get(self.level, '📝')
        msg = f'[{timestamp}][{self.component}] {icon} {self.message}'
        if self.context:
            context_str = ', '.join((f'{k}={v}' for k, v in self.context.items()))
            msg += f' ({context_str})'
        return msg

class AQUALLogger:
    """
    AQUAL-compliant structured logger.

    Features:
    - Structured JSON logs for machine parsing
    - Human-readable console output
    - Trace IDs for distributed tracing
    - Thread-safe logging
    - Graceful fallback on errors

    Usage:
        logger = AQUALLogger("MyComponent")
        logger.info("Task started", task_id="123", priority="HIGH")
        logger.success("Task completed", duration_ms=1234)
    """
    _lock = threading.Lock()
    _trace_id = None

    def __init__(self, component: str):
        """
        Initialize logger for a component.

        Args:
            component: Name of the component (e.g., "Supervisor", "AgentFactory")
        """
        self.component = component
        self.trace_id = self._get_or_create_trace_id()
        self._ensure_log_dirs()

    @classmethod
    def _get_or_create_trace_id(cls) -> str:
        """Get or create a trace ID for this execution."""
        if cls._trace_id is None:
            cls._trace_id = str(uuid.uuid4())[:8]
        return cls._trace_id

    def _ensure_log_dirs(self):
        """Ensure log directories exist."""
        try:
            Path('logs/structured').mkdir(parents=True, exist_ok=True)
            Path('logs/application').mkdir(parents=True, exist_ok=True)
        except Exception:
            pass

    def log(self, level: LogLevel, message: str, **context):
        """
        Log a structured message.

        Args:
            level: Log level
            message: Human-readable message
            **context: Additional context as key-value pairs
        """
        entry = StructuredLogEntry(timestamp=datetime.now().isoformat(), level=level, component=self.component, message=message, context=context, trace_id=self.trace_id, span_id=str(uuid.uuid4())[:8], thread_id=threading.get_ident())
        self._write_structured_log(entry)
        self._write_console_log(entry)

    def _write_structured_log(self, entry: StructuredLogEntry):
        """Write structured JSON log to file."""
        try:
            log_dir = Path('logs/structured')
            log_file = log_dir / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
            with self._lock:
                with open(log_file, 'a', encoding='utf-8') as f:
                    f.write(entry.to_json() + '\n')
        except Exception as e:
            print(f'Failed to write structured log: {e}', file=sys.stderr)

    def _write_console_log(self, entry: StructuredLogEntry):
        """Write human-readable log to console."""
        try:
            print(entry.to_human_readable())
        except Exception:
            print(f'[{self.component}] {entry.message}')

    def debug(self, message: str, **context):
        """Log a debug message."""
        self.log(LogLevel.DEBUG, message, **context)

    def info(self, message: str, **context):
        """Log an info message."""
        self.log(LogLevel.INFO, message, **context)

    def warning(self, message: str, **context):
        """Log a warning message."""
        self.log(LogLevel.WARNING, message, **context)

    def error(self, message: str, **context):
        """Log an error message."""
        self.log(LogLevel.ERROR, message, **context)

    def critical(self, message: str, **context):
        """Log a critical message."""
        self.log(LogLevel.CRITICAL, message, **context)

    def success(self, message: str, **context):
        """Log a success message."""
        self.log(LogLevel.SUCCESS, message, **context)

    def task(self, message: str, **context):
        """Log a task-related message."""
        self.log(LogLevel.TASK, message, **context)
_loggers: Dict[str, AQUALLogger] = {}
_logger_lock = threading.Lock()

def get_logger(component: str) -> AQUALLogger:
    """
    Get or create a logger for a component.

    This is the recommended way to get a logger instance.

    Args:
        component: Name of the component

    Returns:
        AQUALLogger instance for the component

    Example:
        logger = get_logger("Supervisor")
        logger.info("Starting task execution")
    """
    with _logger_lock:
        if component not in _loggers:
            _loggers[component] = AQUALLogger(component)
        return _loggers[component]

def log(component: str, message: str, level: str='info', **context):
    """
    Legacy log function for backward compatibility.

    This maintains compatibility with existing code that uses:
        from src.utils.agent_log import log
        log("Component", "Message", level='info')

    New code should use:
        from src.core.aqual_logger import get_logger
        logger = get_logger("Component")
        logger.info("Message")
    """
    logger = get_logger(component)
    level_map = {'debug': LogLevel.DEBUG, 'info': LogLevel.INFO, 'warning': LogLevel.WARNING, 'error': LogLevel.ERROR, 'critical': LogLevel.CRITICAL, 'success': LogLevel.SUCCESS, 'task': LogLevel.TASK}
    log_level = level_map.get(level.lower(), LogLevel.INFO)
    logger.log(log_level, message, **context)
if __name__ == '__main__':
    '\n    AQUAL-Healthcheck: Verify logger functionality.\n    '
    print('=== AQUAL Logger Health Check ===\n')
    logger = get_logger('HealthCheck')
    logger.debug('Debug message', test_param='value1')
    logger.info('Info message', test_param='value2')
    logger.warning('Warning message', test_param='value3')
    logger.error('Error message', test_param='value4')
    logger.success('Success message', test_param='value5')
    logger.task('Task message', task_id='test_123')
    log_file = Path('logs/structured') / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    if log_file.exists():
        print(f'\n✅ Structured log file created: {log_file}')
        with open(log_file, 'r') as f:
            lines = f.readlines()
            last_line = lines[-1]
            try:
                entry = json.loads(last_line)
                print(f'✅ Valid JSON log entry: {entry['message']}')
            except json.JSONDecodeError:
                print('🔴 Invalid JSON in log file')
    else:
        print('🔴 Structured log file not created')
    log('LegacyComponent', 'Legacy log message', level='info', legacy_param='test')
    print('\n✅ Backward compatibility maintained')
    print('\n=== Health Check Complete ===')
