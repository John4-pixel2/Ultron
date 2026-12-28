"""Tests for core.lazy — lazy module proxies used by action modules."""
from __future__ import annotations

import importlib
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

from core.lazy import lazy_module, module_available


class LazyModuleTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        Path(self._tmp.name, "_ultron_lazy_probe.py").write_text(
            textwrap.dedent(
                """
                PAUSE = 0

                def read_pause():
                    return PAUSE

                def post():
                    return "real"
                """
            ),
            encoding="utf-8",
        )
        sys.path.insert(0, self._tmp.name)
        self.addCleanup(lambda: sys.path.remove(self._tmp.name))
        self.addCleanup(lambda: sys.modules.pop("_ultron_lazy_probe", None))
        importlib.invalidate_caches()

    def test_import_is_deferred_until_first_attribute(self):
        proxy = lazy_module("_ultron_lazy_probe")
        self.assertNotIn("_ultron_lazy_probe", sys.modules)
        self.assertEqual(proxy.post(), "real")
        self.assertIn("_ultron_lazy_probe", sys.modules)

    def test_pending_module_level_assignment_is_replayed(self):
        proxy = lazy_module("_ultron_lazy_probe")
        proxy.PAUSE = 0.5
        self.assertNotIn("_ultron_lazy_probe", sys.modules)
        self.assertEqual(proxy.read_pause(), 0.5)

    def test_module_available_without_importing(self):
        self.assertTrue(module_available("_ultron_lazy_probe"))
        self.assertNotIn("_ultron_lazy_probe", sys.modules)
        self.assertFalse(module_available("_definitely_missing_ultron_mod_xyz"))

    def test_mock_patch_object_on_proxy_restores_original(self):
        proxy = lazy_module("_ultron_lazy_probe")
        with mock.patch.object(proxy, "post", return_value="mocked"):
            self.assertEqual(proxy.post(), "mocked")
        self.assertEqual(proxy.post(), "real")


if __name__ == "__main__":
    unittest.main()
