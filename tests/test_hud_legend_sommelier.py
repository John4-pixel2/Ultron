from __future__ import annotations

import os
import sys
import time
import types
import unittest
from pathlib import Path

OPERATOR_DIR = Path(__file__).resolve().parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PyQt6.QtWidgets import QApplication, QCheckBox, QLineEdit
except Exception as exc:  # pragma: no cover - Qt optional in some envs
    QApplication = None  # type: ignore[assignment]
    _QT_ERR = exc
else:
    _QT_ERR = None


@unittest.skipIf(QApplication is None, f"PyQt6 unavailable: {_QT_ERR}")
class HudLegendCheckboxTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        import ui  # noqa: E402

        cls.ui = ui

    def test_legend_overlay_contains_full_legend(self):
        ov = self.ui.CommandLegendOverlay(self.ui.legend_qt_html())
        body = ov._scroll.widget().text()
        for needle in ("BEFEHLSLEGENDE", "Tool-Katalog", "sommelier_ask", "Sicherheitsregeln"):
            self.assertIn(needle, body)

    def test_command_input_checkbox_is_functional(self):
        stub = types.SimpleNamespace()
        chk = self.ui.MainWindow._build_sommelier_toggle(stub)
        self.assertIsInstance(chk, QCheckBox)
        self.assertFalse(chk.isChecked())
        chk.setChecked(True)
        self.assertTrue(chk.isChecked())

        captured = []
        stub._input = QLineEdit("Nur eine Testfrage ohne Projektbezug")
        logs = []
        stub._log = types.SimpleNamespace(append_log=logs.append)
        stub.on_text_command = lambda text, forced: captured.append((text, forced))
        self.ui.MainWindow._send(stub)
        for _ in range(50):
            if captured:
                break
            time.sleep(0.02)
        self.assertEqual(captured, [("Nur eine Testfrage ohne Projektbezug", True)])
        self.assertIn("Master Sommelier", logs[-1])


if __name__ == "__main__":
    unittest.main()
