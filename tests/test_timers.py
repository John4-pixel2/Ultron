from __future__ import annotations

import json
import shutil
import sys
import tempfile
import threading
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

OPERATOR_DIR = Path(__file__).resolve().parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

import main  # noqa: E402
from core import llm_client, time_parse  # noqa: E402
from core.timer_flow import TimerFlow, _extract_message  # noqa: E402
from core.timer_manager import TimerError, TimerManager  # noqa: E402
import actions.quick_timer as quick_timer_mod  # noqa: E402


FIXED_NOW = datetime(2026, 12, 28, 21, 49, 0).astimezone()


class TimeParseTests(unittest.TestCase):
    def test_relative_durations_de_and_en(self):
        self.assertEqual(time_parse.parse_duration_seconds("in 5 Minuten"), 300)
        self.assertEqual(time_parse.parse_duration_seconds("in 2 Stunden 30 Minuten"), 9000)
        self.assertEqual(time_parse.parse_duration_seconds("set a timer for 10 minutes"), 600)
        self.assertEqual(time_parse.parse_duration_seconds("in a minute"), 60)
        self.assertEqual(time_parse.parse_duration_seconds("halbe Stunde"), 1800)
        self.assertIsNone(time_parse.parse_duration_seconds("kein Zeitausdruck"))

    def test_absolute_clock_formats(self):
        now = FIXED_NOW
        self.assertEqual(time_parse.parse_clock("22:15"), (22, 15))
        self.assertEqual(time_parse.parse_clock("22:15 Uhr"), (22, 15))
        self.assertEqual(time_parse.parse_clock("morgen um 7"), (7, 0))
        self.assertEqual(time_parse.parse_clock("10 pm"), (22, 0))
        self.assertEqual(
            time_parse.parse_when("22:15 Uhr heute", now=now),
            datetime(2026, 12, 28, 22, 15).astimezone(),
        )
        self.assertEqual(
            time_parse.parse_when("morgen um 7", now=now),
            datetime(2026, 12, 29, 7, 0).astimezone(),
        )
        self.assertEqual(
            time_parse.parse_when("in 5 Minuten", now=now),
            now + timedelta(minutes=5),
        )

    def test_past_explicit_time_raises(self):
        with self.assertRaises(time_parse.PastTimeError):
            time_parse.parse_when("heute 08:00", now=FIXED_NOW)

    def test_strip_time_leaves_message_intact(self):
        self.assertEqual(_extract_message("Erinnere mich in 10 Minuten an Milch"), "Milch")
        self.assertEqual(_extract_message("Wecker für 22:15 schlafen gehen"), "schlafen gehen")
        self.assertEqual(_extract_message("Wecker um 22:15 Uhr"), "")
        self.assertEqual(_extract_message("set a timer for 10 minutes"), "")


class TimerManagerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ultron_timers_"))
        self.store = self.tmp / "timers.json"
        self.managers: list[TimerManager] = []

    def tearDown(self):
        for m in self.managers:
            m.shutdown()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _mgr(self, now_fn=None, autostart=False):
        m = TimerManager(store_path=self.store, now_fn=now_fn, autostart=autostart)
        self.managers.append(m)
        return m

    def test_schedule_persist_cancel_and_seq(self):
        clock = [FIXED_NOW]
        m = self._mgr(now_fn=lambda: clock[0])
        rec = m.schedule(None, "Tee", duration_seconds=300)
        self.assertEqual(rec["id"], "t_1")
        self.assertEqual(rec["status"], "scheduled")
        self.assertIn("2026-12-28T21:54:00", rec["due_at"])
        self.assertEqual([r["id"] for r in m.list("scheduled")], ["t_1"])

        m.shutdown()
        m2 = self._mgr(now_fn=lambda: clock[0])
        self.assertEqual([r["id"] for r in m2.list("scheduled")], ["t_1"])
        cancelled = m2.cancel("t_1")
        self.assertEqual([c["id"] for c in cancelled], ["t_1"])
        self.assertEqual(m2.list("scheduled"), [])
        self.assertEqual(m2.get("t_1")["status"], "cancelled")

        m2.shutdown()
        m3 = self._mgr(now_fn=lambda: clock[0])
        self.assertEqual(m3.get("t_1")["status"], "cancelled")
        rec2 = m3.schedule(FIXED_NOW + timedelta(minutes=10), "Zweiter")
        self.assertEqual(rec2["id"], "t_2")

    def test_past_due_rejected(self):
        m = self._mgr(now_fn=lambda: FIXED_NOW)
        with self.assertRaises(TimerError):
            m.schedule(FIXED_NOW - timedelta(seconds=1), "zu spät")

    def test_scheduler_fires_and_notifies(self):
        spoken: list[str] = []
        done = threading.Event()
        m = self._mgr(now_fn=datetime.now().astimezone)
        m.set_callbacks(speak=lambda text: (spoken.append(text), done.set()))
        rec = m.schedule(None, "Kaffee", duration_seconds=0.15)
        self.assertTrue(done.wait(3.0), "timer did not fire in time")
        self.assertEqual(spoken, ["⏰ Wecker: Kaffee"])
        self.assertEqual(m.get(rec["id"])["status"], "fired")
        saved = json.loads(self.store.read_text(encoding="utf-8"))
        statuses = {r["id"]: r["status"] for r in saved["timers"]}
        self.assertEqual(statuses[rec["id"]], "fired")


class TimerFlowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ultron_flow_"))
        self.store = self.tmp / "timers.json"
        self.clock = [FIXED_NOW]
        self.mgr = TimerManager(
            store_path=self.store, now_fn=lambda: self.clock[0], autostart=False
        )
        self.flow = TimerFlow(self.mgr, now_fn=lambda: self.clock[0])

    def tearDown(self):
        self.mgr.shutdown()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_full_clarification_flow(self):
        self.assertIn("Zeitpunkt", self.flow.handle("kannst du einen Wecker stellen"))
        self.assertEqual(self.flow.pending["stage"], "time")
        self.assertIn("22:15", self.flow.handle("22:15 Uhr heute"))
        self.assertEqual(self.flow.pending["stage"], "message")
        reply = self.flow.handle("schlafen gehen")
        self.assertIn("Wecker t_1 gestellt", reply)
        self.assertIn("heute 22:15 Uhr", reply)
        self.assertIn("schlafen gehen", reply)
        self.assertIsNone(self.flow.pending)
        timers = self.mgr.list("scheduled")
        self.assertEqual(len(timers), 1)
        self.assertEqual(timers[0]["message"], "schlafen gehen")

    def test_status_and_cancel_use_store(self):
        self.assertIn("Kein Wecker aktiv", self.flow.handle("Hast du einen Wecker gestellt?"))
        self.flow.handle("Wecker für 22:15 schlafen gehen")
        status = self.flow.handle("Hast du einen Wecker gestellt?")
        self.assertIn("t_1", status)
        self.assertIn("schlafen gehen", status)
        cancelled = self.flow.handle("Wecker abbrechen")
        self.assertIn("Wecker abgebrochen: t_1", cancelled)
        self.assertIn("Kein Wecker aktiv", self.flow.handle("Hast du einen Wecker gestellt?"))

    def test_past_time_is_reported_not_scheduled(self):
        reply = self.flow.handle("Wecker für 08:00 heute")
        self.assertIn("vorbei", reply)
        self.assertEqual(self.mgr.list(None), [])

    def test_english_relative_timer(self):
        reply = self.flow.handle("set a timer for 10 minutes")
        self.assertIn("Timer t_1 set for today 21:59", reply)
        self.assertIn("Alarm", reply)

    def test_non_timer_utterances_return_none(self):
        for text in (
            "Test für 21:49 Uhr",
            "was wird dann passieren um 22:15 Uhr",
            "Erkläre mir den Timer im Projekt",
            "Hello Ultron can you hear me?",
        ):
            self.assertIsNone(self.flow.handle(text), text)

    def test_project_question_with_timer_word_is_not_hijacked(self):
        self.flow._pending = None
        self.assertIsNone(self.flow.handle("Wie funktioniert der Timer im Projekt?"))
        self.clock[0] = FIXED_NOW
        # A pending clarification still accepts a bare time even with no keyword.
        self.flow.handle("Erinnere mich")
        self.assertIsNotNone(self.flow.pending)
        reply = self.flow.handle("in 5 Minuten aufstehen")
        self.assertIn("Wecker t_1 gestellt", reply)
        self.assertEqual(self.mgr.list("scheduled")[0]["message"], "aufstehen")


class QuickTimerActionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ultron_qt_"))
        self.store = self.tmp / "timers.json"
        self.clock = [FIXED_NOW]
        self.mgr = TimerManager(
            store_path=self.store, now_fn=lambda: self.clock[0], autostart=False
        )
        self.patcher = mock.patch.object(
            quick_timer_mod, "get_timer_manager", return_value=self.mgr
        )
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        self.mgr.shutdown()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _call(self, **params):
        return json.loads(quick_timer_mod.quick_timer_handler(params))

    def test_set_returns_id_status_due_at(self):
        out = self._call(duration_seconds=300, message="Tee")
        self.assertEqual(out["status"], "scheduled")
        self.assertEqual(out["id"], "t_1")
        self.assertIn("due_at", out)
        self.assertEqual(out["message"], "Tee")

    def test_no_silent_default_time(self):
        out = self._call(message="irgendwas")
        self.assertEqual(out["status"], "error")
        self.assertEqual(self.mgr.list(None), [])

    def test_status_and_cancel_actions(self):
        self._call(due_at="2026-12-28T22:15:00+01:00", message="Schlafen")
        status = self._call(action="status")
        self.assertEqual(status["count"], 1)
        self.assertEqual(status["active"][0]["id"], "t_1")
        cancelled = self._call(action="cancel", timer_id="t_1")
        self.assertEqual(cancelled["count"], 1)
        self.assertEqual(self._call(action="list")["count"], 0)

    def test_past_iso_returns_error(self):
        out = self._call(due_at="2026-12-28T08:00:00+01:00")
        self.assertEqual(out["status"], "error")


class OutputFilterTests(unittest.TestCase):
    def test_sanitize_strips_thinking_blocks(self):
        self.assertEqual(
            llm_client.sanitize_llm_content("<think>plan A</think> Antwort, Boss."),
            "Antwort, Boss.",
        )
        self.assertEqual(
            llm_client.sanitize_llm_content("Vorwort <reasoning>geheim</reasoning> Ende"),
            "Vorwort  Ende",
        )
        self.assertEqual(
            llm_client.sanitize_llm_content("Antwort <thinking>nie geschlossen"),
            "Antwort",
        )
        self.assertEqual(llm_client.sanitize_llm_content("Normaler Text."), "Normaler Text.")
        fake = ("Please wait... (simulating a long, complex calculation) … Processing…\n\n"
                "Okay, I’m online. Tell me what you need.")
        self.assertEqual(
            llm_client.sanitize_llm_content(fake),
            "Okay, I’m online. Tell me what you need.",
        )
        self.assertEqual(
            llm_client.sanitize_llm_content("Bitte warte kurz, ich prüfe die Datei."),
            "Bitte warte kurz, ich prüfe die Datei.",
        )

    def test_project_question_hint_does_not_hijack_timer_tests(self):
        self.assertFalse(
            main._is_project_question("okay kannst du mir einen Test geben für 21:49 Uhr")
        )
        self.assertTrue(main._is_project_question("Wie laufen die pytest Tests?"))

    def test_quick_timer_is_core_tool(self):
        self.assertIn("quick_timer", main._CORE_TOOL_NAMES)

    def test_sommelier_ask_does_not_dump_raw_answer_to_hud(self):
        import importlib

        sommelier_ask_action = importlib.import_module("actions.sommelier_ask")
        player = mock.Mock()
        with mock.patch.object(
            sommelier_ask_action.sommelier_bridge,
            "ask_sommelier",
            return_value=(True, "ROHER_WISSENS_DUMP", "Master Sommelier Projektwissen"),
        ):
            sommelier_ask_action.sommelier_ask({"question": "Test?"}, player=player)
        logged = player.write_log.call_args[0][0]
        self.assertNotIn("ROHER_WISSENS_DUMP", logged)


if __name__ == "__main__":
    unittest.main()
