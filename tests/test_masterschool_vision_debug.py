"""Tests for local Masterschool vision/state diagnostics."""

import os
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import masterschool_vision_debug as mvd


class ClassifyPageStateTests(unittest.TestCase):
    def test_login_proxy_is_login_not_dashboard(self):
        result = mvd.classify_page_state(
            url="https://app.masterschool.com/campus/login-proxy/eyJabc.def.ghi/false",
            title="Masterschool",
            text="Sign in with your email address and password",
        )
        self.assertEqual(result["state"], "login_required")
        self.assertGreaterEqual(result["confidence"], 0.9)
        self.assertTrue(any(e.startswith("url:") for e in result["evidence"]))

    def test_dashboard_course_quiz_email_error_states(self):
        cases = {
            "dashboard": {
                "url": "https://app.masterschool.com/campus",
                "text": "Dashboard My courses Continue learning",
            },
            "course": {
                "url": "https://app.masterschool.com/learn/unit/1",
                "text": "Lesson 1 video lesson mark as complete next lesson",
            },
            "quiz": {
                "url": "https://app.masterschool.com/quiz/1",
                "text": "Question 1 Select the correct answer and submit answer",
            },
            "email_verification": {
                "url": "https://app.masterschool.com/verify",
                "text": "Check your email for the verification code",
            },
            "error": {
                "url": "https://app.masterschool.com/403",
                "text": "Access denied. Session expired",
            },
            "loading": {
                "url": "https://app.masterschool.com/campus",
                "text": "Loading...",
            },
        }
        for expected, kwargs in cases.items():
            with self.subTest(expected=expected):
                result = mvd.classify_page_state(**kwargs)
                self.assertEqual(result["state"], expected)
                self.assertGreater(result["confidence"], 0.4)

    def test_unknown_without_signals(self):
        result = mvd.classify_page_state(url="https://example.com/", text="hello world")
        self.assertEqual(result["state"], "unknown")
        self.assertEqual(result["confidence"], 0.2)


class UrlSanitizationTests(unittest.TestCase):
    def test_sanitize_url_masks_jwt_and_proxy_token(self):
        raw = "https://app.masterschool.com/campus/login-proxy/eyJhbGciOi.eyJzdWIiOi.abc/false"
        safe = mvd.sanitize_url(raw)
        self.assertNotIn("eyJhbGciOi", safe)
        self.assertIn("login-proxy/<redacted>", safe)

    def test_sanitize_url_masks_bare_jwt(self):
        raw = "https://example.com/foo?token=eyJhbGciOi.eyJzdWIiOi.abc"
        safe = mvd.sanitize_url(raw)
        self.assertNotIn("eyJhbGciOi", safe)
        self.assertIn("<redacted>", safe)


class DiagnosePageTests(unittest.TestCase):
    def test_diagnose_text_only(self):
        result = mvd.diagnose_page(url="https://app.masterschool.com/campus", text="Dashboard My courses")
        self.assertEqual(result["state"], "dashboard")
        self.assertEqual(result["url"], "https://app.masterschool.com/campus")
        self.assertIn("elapsed_ms", result)

    def test_image_facts_missing_file(self):
        result = mvd.image_facts("does-not-exist.png")
        self.assertIn("error", result)

    def test_diagnose_with_screenshot_uses_ocr_state(self):
        fake_facts = {
            "meta": {"width": 100, "height": 100, "name": "x.png"},
            "ocr_text": "Sign in with your email and password",
            "ocr_excerpt": "Sign in with your email and password",
            "labels": [],
            "faces": 0,
            "colors": [],
            "style": {},
            "layout": {},
            "engines": ["Mock"],
        }
        with mock.patch.object(mvd, "image_facts", return_value=fake_facts):
            result = mvd.diagnose_page(screenshot="x.png")
        self.assertEqual(result["state"], "login_required")
        self.assertEqual(result["image"]["engines"], ["Mock"])
        self.assertIn("ocr_text", result["image"])


class WaitForStateTests(unittest.TestCase):
    def test_polls_until_settled_state(self):
        sequence = [
            {"url": "https://app.masterschool.com/campus", "title": "", "text": "Loading...", "ready": "interactive"},
            {"url": "https://app.masterschool.com/campus", "title": "", "text": "Loading...", "ready": "complete"},
            {"url": "https://app.masterschool.com/campus", "title": "", "text": "Dashboard My courses", "ready": "complete"},
        ]
        idx = {"i": 0}
        def probe():
            item = sequence[min(idx["i"], len(sequence) - 1)]
            idx["i"] += 1
            return item
        result = mvd.wait_for_state(probe, timeout=1.0, poll=0.001)
        self.assertEqual(result["state"], "dashboard")
        self.assertFalse(result["timed_out"])
        self.assertEqual(result["polls"], 3)
        self.assertEqual(result["url"], "https://app.masterschool.com/campus")

    def test_times_out_on_loading(self):
        result = mvd.wait_for_state(
            lambda: {"url": "https://app.masterschool.com/campus", "title": "", "text": "Loading...", "ready": "complete"},
            timeout=0.03,
            poll=0.005,
        )
        self.assertTrue(result["timed_out"])
        self.assertEqual(result["state"], "loading")
        self.assertGreater(result["polls"], 1)

    def test_require_change_detects_stale_page(self):
        base = {"url": "https://app.masterschool.com/learn/unit/1", "title": "", "text": "Lesson 1", "ready": "complete"}
        stale = mvd.wait_for_state(lambda: dict(base), timeout=0.03, poll=0.005, require_change_from=base)
        self.assertTrue(stale["timed_out"])
        self.assertFalse(stale["changed"])

        calls = {"n": 0}
        def probe():
            calls["n"] += 1
            if calls["n"] == 1:
                return dict(base)
            return {"url": "https://app.masterschool.com/learn/unit/2", "title": "", "text": "Lesson 2", "ready": "complete"}
        changed = mvd.wait_for_state(probe, timeout=0.5, poll=0.001, require_change_from=base)
        self.assertFalse(changed["timed_out"])
        self.assertTrue(changed["changed"])
        self.assertEqual(changed["url"], "https://app.masterschool.com/learn/unit/2")

    def test_read_browser_state_uses_script_and_sanitizes_wait_result(self):
        class FakeDriver:
            current_url = "https://ignored.example/"
            title = "ignored"
            def execute_script(self, _script):
                return {
                    "url": "https://app.masterschool.com/campus/login-proxy/eyJabc.def.ghi/false",
                    "title": "Masterschool",
                    "text": "Sign in with email and password",
                    "ready": "complete",
                }
        state = mvd.read_browser_state(FakeDriver())
        self.assertEqual(state["ready"], "complete")
        self.assertIn("Sign in", state["text"])
        result = mvd.wait_for_browser_state(FakeDriver(), timeout=0.5, poll=0.001)
        self.assertEqual(result["state"], "login_required")
        self.assertNotIn("eyJabc", result["url"])
        self.assertIn("<redacted>", result["url"])


class WaitForPlaywrightStateTests(unittest.IsolatedAsyncioTestCase):
    async def test_polls_until_dashboard(self):
        sequence = [
            {"url": "https://app.masterschool.com/campus", "title": "Masterschool",
             "text": "Loading...", "ready": "interactive"},
            {"url": "https://app.masterschool.com/campus", "title": "Masterschool",
             "text": "Dashboard My courses", "ready": "complete"},
        ]
        calls = {"n": 0}

        class FakePage:
            @property
            def url(self):
                return sequence[min(calls["n"], len(sequence) - 1)]["url"]

            async def title(self):
                return sequence[min(calls["n"], len(sequence) - 1)]["title"]

            async def evaluate(self, _script):
                item = sequence[min(calls["n"], len(sequence) - 1)]
                calls["n"] += 1
                return item

        result = await mvd.wait_for_playwright_state(FakePage(), timeout=0.5, poll=0.001)
        self.assertEqual(result["state"], "dashboard")
        self.assertFalse(result["timed_out"])
        self.assertEqual(result["polls"], 2)

    async def test_require_change_times_out_on_stale_page(self):
        class StalePage:
            url = "https://app.masterschool.com/learn/unit/1"

            async def title(self):
                return "Lesson"

            async def evaluate(self, _script):
                return {"url": self.url, "title": "Lesson", "text": "Lesson 1", "ready": "complete"}

        base = await mvd.read_playwright_state(StalePage())
        result = await mvd.wait_for_playwright_state(
            StalePage(), timeout=0.03, poll=0.005, require_change_from=base
        )
        self.assertTrue(result["timed_out"])
        self.assertFalse(result["changed"])

    async def test_screenshot_path_attaches_vision(self):
        class FakePage:
            url = "https://app.masterschool.com/campus"

            async def title(self):
                return "Campus"

            async def evaluate(self, _script):
                return {"url": self.url, "title": "Campus", "text": "", "ready": "complete"}

            async def screenshot(self, path):
                Path(path).write_bytes(b"png")

        fake_vision = {"state": "dashboard", "confidence": 0.8, "evidence": ["ocr:dashboard"]}
        with mock.patch.object(mvd, "diagnose_page", return_value=fake_vision):
            result = await mvd.wait_for_playwright_state(
                FakePage(), timeout=0.5, poll=0.001, screenshot_path="/tmp/_mvd_test.png"
            )
        self.assertEqual(result["state"], "dashboard")
        self.assertEqual(result["vision"], fake_vision)
        Path("/tmp/_mvd_test.png").unlink(missing_ok=True)


class LoginUrlResolutionTests(unittest.TestCase):
    def test_env_takes_priority_and_manager_used_without_env(self):
        old = os.environ.pop("MASTERSCHOOL_LOGIN_URL", None)
        try:
            fake_manager = mock.Mock()
            fake_manager.get_login_url.return_value = "https://example.test/proxy/token/false"
            os.environ["MASTERSCHOOL_LOGIN_URL"] = "https://env.test/login"
            self.assertEqual(mvd.resolve_masterschool_login_url(fake_manager), "https://env.test/login")
            del os.environ["MASTERSCHOOL_LOGIN_URL"]
            self.assertEqual(mvd.resolve_masterschool_login_url(fake_manager), "https://example.test/proxy/token/false")
            fake_manager.get_login_url.return_value = None
            self.assertIsNone(mvd.resolve_masterschool_login_url(fake_manager))
        finally:
            os.environ.pop("MASTERSCHOOL_LOGIN_URL", None)
            if old is not None:
                os.environ["MASTERSCHOOL_LOGIN_URL"] = old


class MasterschoolScriptHygieneTests(unittest.TestCase):
    def test_no_hardcoded_login_tokens_or_raw_url_prints(self):
        for name in ("screenshot_analyzer.py", "stable_masterschool_workflow.py"):
            text = (ROOT / name).read_text(encoding="utf-8")
            with self.subTest(script=name):
                self.assertNotIn("login-proxy/ey", text)
                self.assertNotIn('print(f"🔗 URL: {self.login_proxy_url}")', text)
                self.assertIn("wait_for_browser_state", text)
        self.assertIn("MASTERSCHOOL_LOGIN_URL", (ROOT / "masterschool_vision_debug.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
