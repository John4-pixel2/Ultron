"""Regression tests for warnings seen during end-to-end benchmarks."""

import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock

from src.core.learning_module import LearningModule
from src.core.metrics_manager import MetricsManager


class TestZeroPainWarnings(unittest.IsolatedAsyncioTestCase):
    async def test_sync_metric_registration_awaits_async_collection(self):
        manager = MetricsManager.__new__(MetricsManager)
        manager.metrics = {}
        manager.metadata = {}
        manager.collect_metric = AsyncMock()

        manager.register_metric(
            "benchmark.metric",
            "Benchmark metric",
            "gauge",
            default_value=1,
        )
        await asyncio.sleep(0)

        manager.collect_metric.assert_awaited_once()

    async def test_default_database_connection_is_initialized(self):
        class FakeDatabase:
            def __init__(self):
                self.connected = False
                self.executed = []

            async def connect(self):
                self.connected = True
                self.conn = object()

            async def execute(self, query, params=()):
                self.executed.append(query)

        db = FakeDatabase()
        manager = MetricsManager.__new__(MetricsManager)
        manager.db = db
        manager._tables_ready = False
        manager._initialize_tables = AsyncMock()

        await manager._ensure_tables()

        self.assertTrue(db.connected)
        manager._initialize_tables.assert_awaited_once()

    def test_learning_module_saves_and_loads_knowledge(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            persistence_path = Path(temp_dir) / "knowledge.json"
            learning = LearningModule(persistence_path=persistence_path)
            learning.record_success({"type": "benchmark"}, 0.1)

            learning.save_knowledge()
            loaded = LearningModule(persistence_path=persistence_path)

            self.assertEqual(loaded.knowledge["benchmark"].success_count, 1)


if __name__ == "__main__":
    unittest.main()
