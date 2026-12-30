"""
Tests for the MetricsManager class.

This module contains unit and integration tests for the MetricsManager class,
ensuring that metrics and errors are properly logged, retrieved, and managed.
"""

import asyncio
import json
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from src.core.db import Database
from src.core.metrics_manager import Metric, MetricsManager, MetricType

TEST_METRIC = {
    "name": "test_metric",
    "value": 42.0,
    "tags": {"test": "true", "env": "testing"},
    "metadata": {"user": "test_user"},
}
TEST_ERROR = {
    "error_type": "test_error",
    "message": "Test error message",
    "context": {"step": "testing", "data": {"key": "value"}},
}


@pytest.fixture
async def db():
    """Fixture providing an isolated in-memory database for testing."""
    Database.set_test_mode(True)
    db = Database()
    await db.connect()
    yield db
    await db.close()
    Database._instance = None


@pytest.fixture
async def metrics_manager(db):
    """Fixture providing a MetricsManager instance for testing."""
    manager = MetricsManager(db)
    await manager._initialize_tables()
    yield manager
    await db.execute("DELETE FROM metrics WHERE name LIKE 'test_%'")
    await db.execute("DELETE FROM error_logs WHERE error_type LIKE 'test_%'")


@pytest.mark.asyncio
async def test_log_metric(metrics_manager, db):
    """Test logging a metric to the database."""
    await metrics_manager.log_metric(
        name=TEST_METRIC["name"],
        value=TEST_METRIC["value"],
        tags=TEST_METRIC["tags"],
        metadata=TEST_METRIC["metadata"],
    )
    result = await db.fetch_one(
        "SELECT * FROM metrics WHERE name = ?", (TEST_METRIC["name"],)
    )
    assert result is not None
    assert result["name"] == TEST_METRIC["name"]
    assert result["value"] == TEST_METRIC["value"]
    assert json.loads(result["tags"]) == TEST_METRIC["tags"]
    assert json.loads(result["metadata"]) == TEST_METRIC["metadata"]
    ts = result["timestamp"]
    if isinstance(ts, str):
        ts = datetime.fromisoformat(ts)
    assert isinstance(ts, datetime)


@pytest.mark.asyncio
async def test_log_error(metrics_manager, db):
    """Test logging an error to the database."""
    await metrics_manager.log_error(
        error_type=TEST_ERROR["error_type"],
        message=TEST_ERROR["message"],
        context=TEST_ERROR["context"],
    )
    result = await db.fetch_one(
        "SELECT * FROM error_logs WHERE error_type = ?", (TEST_ERROR["error_type"],)
    )
    assert result is not None
    assert result["error_type"] == TEST_ERROR["error_type"]
    assert result["message"] == TEST_ERROR["message"]
    assert json.loads(result["context"]) == TEST_ERROR["context"]
    ts = result["timestamp"]
    if isinstance(ts, str):
        ts = datetime.fromisoformat(ts)
    assert isinstance(ts, datetime)


@pytest.mark.asyncio
async def test_get_metrics(metrics_manager, db):
    """Test retrieving metrics with filters."""
    now = datetime.now(timezone.utc)
    metrics_data = [
        ("test_metric_1", 10.0, now - timedelta(minutes=5)),
        ("test_metric_1", 20.0, now - timedelta(minutes=4)),
        ("test_metric_2", 30.0, now - timedelta(minutes=3)),
    ]
    for name, value, timestamp in metrics_data:
        await db.execute(
            "INSERT INTO metrics (name, value, tags, metadata, timestamp) VALUES (?, ?, ?, ?, ?)",
            (name, value, "{}", "{}", timestamp),
        )
    all_metrics = await metrics_manager.get_metrics(limit=10)
    assert len(all_metrics) == 3
    filtered_metrics = await metrics_manager.get_metrics(name="test_metric_1", limit=10)
    assert len(filtered_metrics) == 2
    assert all((m["name"] == "test_metric_1" for m in filtered_metrics))
    time_filtered = await metrics_manager.get_metrics(
        start_time=now - timedelta(minutes=4),
        end_time=now - timedelta(minutes=2),
        limit=10,
    )
    assert len(time_filtered) == 2
    timestamps = []
    for m in time_filtered:
        ts = m["timestamp"]
        if isinstance(ts, str):
            ts = datetime.fromisoformat(ts)
        timestamps.append(ts)
    assert all(
        (
            now - timedelta(minutes=4) <= ts <= now - timedelta(minutes=2)
            for ts in timestamps
        )
    )


@pytest.mark.asyncio
async def test_cleanup_old_metrics(metrics_manager, db):
    """Test that old metrics are cleaned up."""
    old_timestamp = datetime.now(timezone.utc) - timedelta(days=60)
    await db.execute(
        "\n        INSERT INTO metrics (name, value, tags, metadata, timestamp)\n        VALUES (?, ?, ?, ?, ?)\n        ",
        ("old_metric", 1.0, "{}", "{}", old_timestamp),
    )
    await metrics_manager.log_metric("recent_metric", 2.0)
    metrics_manager._last_cleanup = datetime.min.replace(tzinfo=timezone.utc)
    await metrics_manager._cleanup_old_metrics()
    old_metric = await db.fetch_one(
        "SELECT * FROM metrics WHERE name = ?", ("old_metric",)
    )
    recent_metric = await db.fetch_one(
        "SELECT * FROM metrics WHERE name = ?", ("recent_metric",)
    )
    assert old_metric is None
    assert recent_metric is not None


@pytest.mark.asyncio
async def test_handle_db_connection_error(metrics_manager, caplog):
    """Test database connection error handling."""
    test_error = Exception("Test connection error")
    await metrics_manager._handle_db_connection_error(test_error)
    assert "Database connection error" in caplog.text
    assert "Test connection error" in caplog.text


@pytest.mark.asyncio
async def test_backward_compatibility(metrics_manager, db):
    """Test backward compatibility with collect_metric method."""
    metric = await metrics_manager.collect_metric(
        name="legacy_metric",
        value=100.0,
        metric_type=MetricType.COUNTER,
        tags={"legacy": "true"},
        metadata={"source": "legacy_system"},
    )
    result = await db.fetch_one(
        "SELECT * FROM metrics WHERE name = ?", ("legacy_metric",)
    )
    assert result is not None
    assert result["name"] == "legacy_metric"
    assert result["value"] == 100.0
    assert "legacy_metric" in metrics_manager.metrics
    assert len(metrics_manager.metrics["legacy_metric"]) > 0
    assert metrics_manager.metrics["legacy_metric"][0]["value"] == 100.0


@pytest.mark.asyncio
async def test_metric_aggregation(metrics_manager):
    """Test that metrics are properly aggregated in memory."""
    for i in range(5):
        await metrics_manager.log_metric(
            name="counter_metric", value=float(i + 1), tags={"type": "counter"}
        )
    assert "counter_metric" in metrics_manager._metrics_cache
    assert len(metrics_manager._metrics_cache["counter_metric"]) == 5
    values = [m["value"] for m in metrics_manager._metrics_cache["counter_metric"]]
    assert values == [1.0, 2.0, 3.0, 4.0, 5.0]


@pytest.mark.asyncio
async def test_error_logging_without_context(metrics_manager, db):
    """Test logging an error without context."""
    await metrics_manager.log_error(
        error_type="simple_error", message="A simple error occurred"
    )
    result = await db.fetch_one(
        "SELECT * FROM error_logs WHERE error_type = ?", ("simple_error",)
    )
    assert result is not None
    assert result["context"] is None


@pytest.mark.asyncio
async def test_global_metrics_manager(db):
    """Test the global metrics manager initialization."""
    from src.core import metrics_manager as metrics_manager_module

    manager = await metrics_manager_module.init_metrics_manager(db)
    await manager.log_metric("global_test_metric", 123.45)
    assert metrics_manager_module.metrics_manager is not None
    assert metrics_manager_module.metrics_manager is manager
    await db.execute("DELETE FROM metrics WHERE name = ?", ("global_test_metric",))
