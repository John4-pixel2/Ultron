import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core import telegram_bot
from core.telegram_bot import TelegramBot, format_swarm_status


class FormatSwarmStatusTests(unittest.TestCase):
    def test_formats_latest_cycle_approvals_and_markers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "logs" / "swarm").mkdir(parents=True)
            (root / "data").mkdir(parents=True)
            (root / "logs" / "swarm" / "latest.json").write_text(
                json.dumps({
                    "status": "completed",
                    "started_at": "2026-12-30T12:00:00+00:00",
                    "duration_seconds": 4.2,
                    "cycle": {"improvements_made": 1},
                }),
                encoding="utf-8",
            )
            (root / "data" / "swarm_approvals.json").write_text(
                json.dumps({"items": {
                    "a": {"status": "pending"},
                    "b": {"status": "pending"},
                    "c": {"status": "rejected"},
                }}),
                encoding="utf-8",
            )
            (root / "data" / "swarm_stigmergy.json").write_text(
                json.dumps({
                    "version": 1,
                    "markers": {
                        "pattern_signal::error_prone": {
                            "id": "pattern_signal::error_prone",
                            "kind": "pattern_signal",
                            "key": "error_prone",
                            "value": {"score": 1.0, "outcome": "improved"},
                            "strength": 1.0,
                            "source": "outcomes",
                            "channel": "swarm",
                            "updated_at": "2026-12-30T12:00:00+00:00",
                            "expires_at": "2099-01-01T00:00:00+00:00",
                        }
                    },
                }),
                encoding="utf-8",
            )
            text = format_swarm_status(root)
            self.assertIn("Schwarm-Status", text)
            self.assertIn("Lauf: completed", text)
            self.assertIn("Verbesserungen: 1", text)
            self.assertIn("Offene Freigaben: 2", text)
            self.assertIn("Stigmergie-Marker: 1 aktiv", text)
            self.assertIn("pattern_signal:error_prone", text)

    def test_missing_files_are_tolerated(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = format_swarm_status(Path(tmp))
            self.assertIn("Noch kein Schwarm-Lauf protokolliert.", text)


class TelegramSwarmCommandTests(unittest.TestCase):
    def _bot(self):
        bot = TelegramBot(token="test-token", chat_id="42")
        sent = []
        bot.send_message = lambda text, target_chat_id=None: sent.append(text) or True
        return bot, sent

    def test_swarm_command_sends_summary(self):
        bot, sent = self._bot()
        with mock.patch.object(telegram_bot, "format_swarm_status", return_value="SWARM-OK"):
            bot._handle_message({"chat": {"id": 42, "first_name": "Boss"}, "text": "/swarm"})
        self.assertEqual(sent, ["SWARM-OK"])

    def test_unconfigured_chat_id_does_not_auto_pair_or_execute(self):
        bot = TelegramBot(token="test-token", chat_id="")
        sent, executed, saved = [], [], []
        bot.send_message = lambda text, target_chat_id=None: sent.append(text) or True
        bot.executor = lambda text: executed.append(text) or "ok"
        with mock.patch.object(telegram_bot, "save_telegram_config",
                               side_effect=lambda *a, **k: saved.append(a)):
            bot._handle_message(
                {"chat": {"id": 666, "first_name": "Intruder"}, "text": "/status"}
            )
        self.assertEqual(bot.chat_id, "")
        self.assertEqual(sent, [])
        self.assertEqual(executed, [])
        self.assertEqual(saved, [])

    def test_unknown_chat_id_is_denied(self):
        bot, sent = self._bot()
        executed = []
        bot.executor = lambda text: executed.append(text) or "ok"
        bot._handle_message({"chat": {"id": 99, "first_name": "X"}, "text": "/status"})
        self.assertTrue(sent and "ACCESS DENIED" in sent[0])
        self.assertEqual(executed, [])

    def test_help_lists_swarm_command(self):
        bot, sent = self._bot()
        bot._handle_message({"chat": {"id": 42, "first_name": "Boss"}, "text": "/help"})
        self.assertEqual(len(sent), 1)
        self.assertIn("/swarm", sent[0])


if __name__ == "__main__":
    unittest.main()
