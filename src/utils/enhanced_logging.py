"""
Enhanced logging configuration with JSON formatting and rotation.
"""

import json
import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any, Dict, Optional

from pythonjsonlogger import jsonlogger


class RequestIdFilter(logging.Filter):
    """Add request_id to log records if available in the context."""

    def filter(self, record):
        from flask import has_request_context, request

        if has_request_context() and hasattr(request, "request_id"):
            record.request_id = request.request_id
        return True


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter with additional context support."""

    def add_fields(
        self,
        log_record: Dict[str, Any],
        record: logging.LogRecord,
        message_dict: Dict[str, Any],
    ):
        super().add_fields(log_record, record, message_dict)
        log_record["timestamp"] = self.formatTime(record, self.datefmt)
        log_record["level"] = record.levelname
        log_record["logger"] = record.name
        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)
        if hasattr(record, "context") and isinstance(record.context, dict):
            log_record.update(record.context)


def setup_logging(
    log_level: str = "INFO",
    log_file: Optional[str] = None,
    max_bytes: int = 10 * 1024 * 1024,
    backup_count: int = 5,
    enable_console: bool = True,
) -> logging.Logger:
    """
    Set up enhanced logging with JSON formatting.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file (if None, file logging is disabled)
        max_bytes: Maximum log file size before rotation
        backup_count: Number of backup logs to keep
        enable_console: Whether to enable console logging

    Returns:
        Configured root logger
    """
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
    formatter = CustomJsonFormatter(
        "%(timestamp)s %(level)s %(name)s %(message)s", timestamp=True
    )
    handlers = []
    if enable_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        console_handler.addFilter(RequestIdFilter())
        handlers.append(console_handler)
    if log_file:
        file_handler = RotatingFileHandler(
            log_file, maxBytes=max_bytes, backupCount=backup_count, encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        file_handler.addFilter(RequestIdFilter())
        handlers.append(file_handler)
    logger = logging.getLogger()
    logger.setLevel(log_level)
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    for handler in handlers:
        logger.addHandler(handler)
    logging.basicConfig(handlers=handlers, level=log_level)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)
    return logger


def log_with_context(
    logger: logging.Logger,
    level: str,
    message: str,
    context: Optional[Dict[str, Any]] = None,
    exc_info: bool = False,
) -> None:
    """
    Log a message with additional context.

    Args:
        logger: Logger instance
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        message: Log message
        context: Additional context as key-value pairs
        exc_info: Whether to include exception info
    """
    log_method = getattr(logger, level.lower(), logger.info)
    extra = {"context": context} if context else {}
    log_method(message, extra=extra, exc_info=exc_info)


if __name__ == "__main__":
    logger = setup_logging(log_level="DEBUG", log_file="logs/application.log")
    log_with_context(
        logger,
        "info",
        "Application started",
        context={"version": "1.0.0", "environment": "development"},
    )
