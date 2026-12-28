from __future__ import annotations

import asyncio
import os
import sys
import threading
import unittest
from pathlib import Path
from unittest import mock

OPERATOR_DIR = Path(__file__).resolve().parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PyQt6.QtWidgets import QApplication
except Exception as exc:  # pragma: no cover - Qt optional in some envs
    QApplication = None  # type: ignore[assignment]
    _QT_ERR = exc
else:
    _QT_ERR = None


class LinkRenderingTests(unittest.TestCase):
    def test_url_spans_trim_trailing_punctuation(self):
        import ui

        text = "Siehe https://example.com/path, und (http://127.0.0.1:8010/health)."
        spans = ui._url_spans(text)
        urls = [text[a:b] for a, b in spans]
        self.assertEqual(urls, ["https://example.com/path", "http://127.0.0.1:8010/health"])

    def test_portal_markdown_autolinks_https_but_not_code(self):
        import mentor_portal

        html = mentor_portal.render_markdown(
            "Portal: https://macbook-air-von-johannes.tailac9062.ts.net/mentor."
        )
        self.assertIn(
            '<a href="https://macbook-air-von-johannes.tailac9062.ts.net/mentor" '
            'target="_blank" rel="noopener noreferrer">', html
        )
        self.assertIn("</a>.", html)

        code = mentor_portal.render_markdown("`https://example.com/x`")
        self.assertIn("<code>https://example.com/x</code>", code)
        self.assertNotIn("<a href", code)

    def test_chat_js_and_prompt_support_links(self):
        import gateway
        import mentor_portal

        self.assertIn("createElement('a')", mentor_portal._mentor_chat_js(mentor_portal._I18N["de"]))
        self.assertIn("createElement('a')", gateway._PAGE)
        prompt = (OPERATOR_DIR / "core" / "prompt.txt").read_text(encoding="utf-8")
        self.assertIn("click https links", prompt.lower())


@unittest.skipIf(QApplication is None, f"PyQt6 unavailable: {_QT_ERR}")
class HudLinkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        import ui

        cls.ui = ui

    def test_logwidget_is_textbrowser_with_external_links(self):
        from PyQt6.QtWidgets import QTextBrowser

        lw = self.ui.LogWidget()
        self.assertIsInstance(lw, QTextBrowser)
        self.assertTrue(lw.openExternalLinks())

    def test_logwidget_inserts_anchor_for_https_url(self):
        ui = self.ui
        lw = ui.LogWidget()
        lw._text = "Portal: https://example.com/portal, fertig."
        lw._url_spans = ui._url_spans(lw._text)
        cur = lw.textCursor()
        cur.movePosition(cur.MoveOperation.End)
        lw._insert_linked(cur, 0, len(lw._text), ui.qcol(ui.C.WHITE))
        lw.setTextCursor(cur)
        html = lw.toHtml()
        self.assertIn('href="https://example.com/portal"', html)
        self.assertIn("Portal:", html)


class TtsUrlTests(unittest.TestCase):
    def test_play_tts_removes_urls_from_spoken_text(self):
        import main

        live = object.__new__(main.JarvisLive)
        live.ui = mock.Mock()
        live._active_tts_lock = threading.Lock()
        live._active_tts_player = None
        live._note_tts_output = lambda *a, **k: None
        player = mock.Mock()
        with mock.patch("core.tts.create_tts_player", return_value=player) as factory:
            asyncio.run(live._play_tts("Hier ist das Portal: https://example.com/mentor"))
        factory.assert_called_once()
        spoken = player.speak.call_args.args[0]
        self.assertNotIn("https://", spoken)
        self.assertIn("Hier ist das Portal:", spoken)


if __name__ == "__main__":
    unittest.main()
