import asyncio
import json
import os
import sys
from datetime import datetime, timedelta, timezone

import pytest

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.core.db import Database
from src.core import metrics_manager as metrics_manager_module

TEST_METRIC = {
    "name": "test_metric",
    "value": 42.0,
    "tags": {"test": "true", "env": "testing"},
    "metadata": {"user": "test_user"},
}
TEST_ERROR = {
    "error_type": "test_error",
    "message": "This is a test error",
    "context": {"step": "testing", "data": {"key": "value"}},
}


@pytest.fixture
async def db():
    """Isolated in-memory database for integration tests."""
    Database.set_test_mode(True)
    db = Database()
    await db.connect()
    yield db
    await db.close()
    Database._instance = None


@pytest.fixture
async def manager(db):
    """Initialized global metrics manager bound to the test database."""
    manager = await metrics_manager_module.init_metrics_manager(db)
    yield manager
    await db.execute("DELETE FROM metrics WHERE name LIKE 'test_%'")
    await db.execute("DELETE FROM error_logs WHERE error_type LIKE 'test_%'")


@pytest.mark.asyncio
async def test_log_metric(manager, db):
    """Test logging a metric to the database."""
    await manager.log_metric(
        name=TEST_METRIC["name"],
        value=TEST_METRIC["value"],
        tags=TEST_METRIC["tags"],
        metadata=TEST_METRIC["metadata"],
    )
    result = await db.fetch_one(
        "SELECT * FROM metrics WHERE name = ? ORDER BY timestamp DESC LIMIT 1",
        (TEST_METRIC["name"],),
    )
    assert result is not None
    assert result["name"] == TEST_METRIC["name"]
    assert result["value"] == TEST_METRIC["value"]
    assert json.loads(result["tags"]) == TEST_METRIC["tags"]
    assert json.loads(result["metadata"]) == TEST_METRIC["metadata"]


@pytest.mark.asyncio
async def test_log_error(manager, db):
    """Test logging an error to the database."""
    await manager.log_error(
        error_type=TEST_ERROR["error_type"],
        message=TEST_ERROR["message"],
        context=TEST_ERROR["context"],
    )
    result = await db.fetch_one(
        "SELECT * FROM error_logs WHERE error_type = ? ORDER BY timestamp DESC LIMIT 1",
        (TEST_ERROR["error_type"],),
    )
    assert result is not None
    assert result["error_type"] == TEST_ERROR["error_type"]
    assert result["message"] == TEST_ERROR["message"]
    assert json.loads(result["context"]) == TEST_ERROR["context"]


@pytest.mark.asyncio
async def test_auto_healing_trigger(manager, db, monkeypatch):
    """Test that DB errors route through the connection-error handler."""
    healing_called = False

    async def mock_healing(error):
        nonlocal healing_called
        healing_called = True

    monkeypatch.setattr(manager, "_handle_db_connection_error", mock_healing)

    async def boom(*args, **kwargs):
        raise Exception("db down")

    monkeypatch.setattr(db, "execute", boom)

    with pytest.raises(Exception):
        await manager.log_error(
            error_type="database_connection_error",
            message="Connection failed",
            context={"error": "Connection refused"},
        )
    assert healing_called is True


@pytest.mark.asyncio
async def test_get_metrics(manager, db):
    """Test retrieving metrics with filters."""
    now = datetime.now(timezone.utc)
    test_metrics = [
        ("test_metric_1", 10.0, now - timedelta(minutes=5)),
        ("test_metric_1", 20.0, now - timedelta(minutes=2)),
        ("test_metric_2", 30.0, now),
    ]
    for name, value, ts in test_metrics:
        await db.execute(
            "INSERT INTO metrics (name, value, tags, metadata, timestamp) VALUES (?, ?, ?, ?, ?)",
            (name, value, "{}", "{}", ts),
        )
    results = await manager.get_metrics(name="test_metric_1", limit=10)
    assert len(results) == 2
    assert {r["value"] for r in results} == {10.0, 20.0}
    results = await manager.get_metrics(
        name="test_metric_1",
        start_time=now - timedelta(minutes=3),
        limit=10,
    )
    assert len(results) == 1
    assert results[0]["value"] == 20.0
