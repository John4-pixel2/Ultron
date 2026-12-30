"""Tests for read-only Masterschool dashboard data helpers."""

import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.masterschool import overview
from swarm.i18n import t


def _summary():
    return {
        "fetched_at": "2026-12-07T18:29:14",
        "program": "WEB",
        "overall": {"lessons_total": 40, "lessons_done": 15, "percent": 37.5},
        "units": [
            {
                "shortId": 101,
                "title": "Tech Foundations",
                "sprints": [
                    {"title": "Welcome", "completed": True, "locked": False, "lessons_total": 10, "lessons_done": 10},
                    {"title": "Fundamentals", "completed": False, "locked": False, "lessons_total": 10, "lessons_done": 5},
                ],
            },
            {
                "shortId": 102,
                "title": "Intermediate Python",
                "sprints": [
                    {"title": "Later", "completed": False, "locked": True, "lessons_total": 20, "lessons_done": 0},
                ],
            },
        ],
    }


class GoalOverviewTests(unittest.TestCase):
    def test_units_sprints_next_step_and_statuses(self):
        goals = overview.goal_overview(_summary())
        self.assertEqual(goals["program"], "WEB")
        self.assertEqual(goals["percent"], 37.5)
        self.assertEqual([u["status"] for u in goals["units"]], ["active", "locked"])
        first = goals["units"][0]
        self.assertEqual(first["lessons_done"], 15)
        self.assertEqual(first["lessons_total"], 20)
        self.assertEqual(first["percent"], 75.0)
        self.assertEqual(first["sprints"][0]["status"], "done")
        self.assertEqual(first["sprints"][1]["status"], "active")
        self.assertEqual(first["sprints"][1]["remaining"], 5)
        self.assertEqual(goals["next_step"]["sprint_title"], "Fundamentals")
        self.assertEqual(goals["next_step"]["remaining"], 5)
        self.assertEqual(goals["next_step"]["unit_short"], 101)

    def test_none_summary_returns_none(self):
        self.assertIsNone(overview.goal_overview(None))
        empty = overview.goal_overview({})
        self.assertEqual(empty["percent"], 0.0)
        self.assertEqual(empty["units"], [])
        self.assertIsNone(empty["next_step"])


class SessionAndActivityTests(unittest.TestCase):
    def test_session_status_fresh_stale_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            self.assertFalse(overview.session_status(path)["exists"])
            path.write_text("{}")
            now = datetime.now().astimezone()
            fresh = overview.session_status(path, now=now)
            self.assertTrue(fresh["exists"])
            self.assertTrue(fresh["fresh"])
            old = (now - timedelta(days=8)).timestamp()
            os.utime(path, (old, old))
            stale = overview.session_status(path, now=now)
            self.assertFalse(stale["fresh"])
            self.assertGreater(stale["age_hours"], 190)

    def test_lesson_activity_sorted_and_limited(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "lessons.json"
            path.write_text(json.dumps([
                {"lesson": {"unit": 101, "progress": 0.5}, "timestamp": "2026-12-07T10:00:00", "verification": {"verified": True}},
                {"lesson": {"unit": 102, "progress": 0.8}, "timestamp": "2026-12-08T10:00:00", "verification": {"isCompleted": True}},
                "junk",
            ]))
            rows = overview.lesson_activity(path, limit=1)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["unit"], 102)
            self.assertTrue(rows[0]["completed"])
            self.assertEqual(len(overview.lesson_activity(path)), 2)

    def test_build_overview_missing_progress_is_safe(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = overview.build_overview(
                progress_path=root / "missing.json",
                state_path=root / "state.json",
                lessons_path=root / "lessons.json",
                insights_dir=root / "insights",
            )
            self.assertIsNone(data["goals"])
            self.assertIsNone(data["summary"])
            self.assertEqual(data["activity"], [])
            self.assertEqual(data["activity_total"], 0)
            self.assertEqual(data["insights"]["count"], 0)

    def test_build_overview_combines_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            progress = root / "progress.json"
            progress.write_text(json.dumps({"summary": _summary()}))
            state = root / "state.json"
            state.write_text("{}")
            lessons = root / "lessons.json"
            lessons.write_text(json.dumps([
                {"lesson": {"unit": 101, "progress": 0.6}, "timestamp": "2026-12-07T10:00:00", "verification": {}},
            ]))
            insights = root / "insights"
            insights.mkdir()
            (insights / "note.md").write_text("# note")
            data = overview.build_overview(
                progress_path=progress,
                state_path=state,
                lessons_path=lessons,
                insights_dir=insights,
            )
            self.assertEqual(data["goals"]["program"], "WEB")
            self.assertTrue(data["session"]["exists"])
            self.assertEqual(data["activity_total"], 1)
            self.assertEqual(data["activity"][0]["unit"], 101)
            self.assertEqual(data["insights"]["latest"], "note.md")


class DashboardWiringHygieneTests(unittest.TestCase):
    def test_dashboard_has_masterschool_tab_and_translations(self):
        source = (ROOT / "scripts" / "swarm_dashboard.py").read_text(encoding="utf-8")
        self.assertIn('"masterschool": t("tabs.masterschool", language)', source)
        self.assertIn("with tab_masterschool:", source)
        self.assertIn("build_masterschool_overview", source)
        self.assertIn("audit_screenshot", source)
        self.assertIn("st.segmented_control(", source)
        self.assertIn('key="ui_language"', source)
        self.assertIn('messages_key = f"sommelier_messages_{language}"', source)
        self.assertIn('pending_key = f"sommelier_pending_prompt_{language}"', source)
        self.assertIn("language=language", source)
        for lang in ("de", "en"):
            for key in ("tabs.masterschool", "masterschool.title", "masterschool.stale_warning"):
                self.assertNotEqual(t(key, lang), key)

    def test_i18n_dict_parity_and_storage_keys(self):
        from swarm.i18n import TEXTS
        self.assertEqual(set(TEXTS["de"]), set(TEXTS["en"]))
        for key in (
            "masterschool.vision_storage_format",
            "masterschool.vision_storage_local",
            "masterschool.vision_storage_never",
            "masterschool.col_verified",
        ):
            self.assertIn(key, TEXTS["de"])
            self.assertIn(key, TEXTS["en"])

    def test_starter_has_no_hardcoded_login_token(self):
        source = (ROOT / "start_masterschool_automation.py").read_text(encoding="utf-8")
        self.assertNotIn("login-proxy/ey", source)
        self.assertIn("resolve_masterschool_login_url", source)
        self.assertIn("wait_for_browser_state", source)


if __name__ == "__main__":
    unittest.main()
