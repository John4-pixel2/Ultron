from __future__ import annotations

import asyncio
import sys
import threading
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

OPERATOR_DIR = Path(__file__).resolve().parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

import main  # noqa: E402
from core import tts  # noqa: E402


class _StopAwareEngine:
    def __init__(self):
        self.player = None
        self.seen_stop = None

    def speak(self, text, on_level=None, should_stop=None, on_reference=None):
        self.seen_stop = should_stop()
        if self.player is not None:
            self.player.stop()
        self.seen_stop_after = should_stop()


class InterruptTests(unittest.TestCase):
    def _bare_live(self):
        live = object.__new__(main.JarvisLive)
        live._loop = None
        live._interrupt_epoch = 0
        live._barge_run = 0
        live._unified_task = None
        live._active_tts_player = None
        live._active_tts_lock = threading.Lock()
        live.audio_in_queue = asyncio.Queue()
        live._speaking_lock = threading.Lock()
        live._is_speaking = False
        live._tail_until = 0.0
        live._out_latency = 0.2
        live._out_level = 0.0
        live._echo = mock.Mock()
        live._echo.required_blocks = 2
        live._visemes = mock.Mock()
        live._play_cursor = 0.0
        live._turn_done_event = mock.Mock()
        live.ui = mock.Mock()
        live.ui.muted = False
        live.session = None
        return live

    def test_tts_player_stop_cancels_engine_and_playback(self):
        engine = _StopAwareEngine()
        player = tts.TTSPlayer(engine)
        engine.player = player
        player.speak("hello", on_level=lambda _lvl: None)
        self.assertFalse(engine.seen_stop)
        self.assertTrue(engine.seen_stop_after)
        self.assertFalse(player.is_playing)

    def test_tts_player_stopped_before_speak_skips_engine(self):
        engine = mock.Mock()
        player = tts.TTSPlayer(engine)
        player.stop()
        player.speak("hello")
        engine.speak.assert_not_called()

    def test_play_audio_bytes_aborts_when_stop_requested(self):
        import types

        stop = False
        fake_miniaudio = types.SimpleNamespace(
            SampleFormat=types.SimpleNamespace(FLOAT32=1),
            decode=lambda data, output_format=None, nchannels=1: types.SimpleNamespace(
                samples=[0.1] * 4096, sample_rate=16000
            ),
        )

        class _FakeStream:
            def __init__(self, **kwargs):
                self.cb = kwargs["callback"]

            def __enter__(self):
                nonlocal stop
                out = np.zeros((1024, 1), dtype=np.float32)
                self.cb(out, 1024, None, None)
                stop = True
                return self

            def __exit__(self, *args):
                return False

        levels = []
        with mock.patch.dict(sys.modules, {"miniaudio": fake_miniaudio}), \
                mock.patch.object(tts.sd, "OutputStream", _FakeStream), \
                mock.patch("memory.config_manager.get_ultron_voice_warp", return_value=False), \
                mock.patch("memory.config_manager.get_output_device", return_value=""), \
                mock.patch("core.audio_devices.resolve", return_value=None):
            tts._play_audio_bytes(
                b"fake", on_level=levels.append, should_stop=lambda: stop
            )
        self.assertTrue(stop)
        self.assertEqual(levels[-1], 0.0)

    def test_edge_tts_skips_synthesis_when_already_stopped(self):
        engine = object.__new__(tts.EdgeTTSEngine)
        self.assertIsNone(engine.speak("hello", should_stop=lambda: True))

    def test_interrupt_cancels_task_stops_tts_and_drains_audio(self):
        live = self._bare_live()
        task = mock.Mock()
        task.done.return_value = False
        live._unified_task = task
        live._barge_run = 3
        player = mock.Mock()
        live._active_tts_player = player
        live.audio_in_queue.put_nowait(b"chunk-1")
        live.audio_in_queue.put_nowait(b"chunk-2")
        live._is_speaking = True

        with mock.patch.object(main.sd, "stop") as sd_stop:
            live._interrupt_now()

        self.assertEqual(live._interrupt_epoch, 1)
        self.assertEqual(live._barge_run, 0)
        task.cancel.assert_called_once()
        player.stop.assert_called_once()
        sd_stop.assert_called_once()
        self.assertTrue(live.audio_in_queue.empty())
        self.assertFalse(live._is_speaking)
        live._visemes.reset.assert_called_once()
        live._turn_done_event.clear.assert_called_once()
        live.ui.write_log.assert_called_with("SYS: Interrupted — listening...")

    def test_interrupt_from_foreign_thread_is_marshalled_to_loop(self):
        live = self._bare_live()
        scheduled = []

        class _FakeLoop:
            def is_closed(self):
                return False

            def call_soon_threadsafe(self, cb):
                scheduled.append(cb)

        live._loop = _FakeLoop()
        live.interrupt()
        self.assertEqual(len(scheduled), 1)
        self.assertEqual(live._interrupt_epoch, 0)
        scheduled[0]()
        self.assertEqual(live._interrupt_epoch, 1)

    def test_barge_in_requires_sustained_voice_blocks(self):
        live = self._bare_live()
        live._echo.is_user_speech.return_value = True
        block = np.zeros(32, dtype=np.int16)
        self.assertFalse(live._barge_in_block(block))
        self.assertTrue(live._barge_in_block(block))

        live._echo.is_user_speech.return_value = False
        self.assertFalse(live._barge_in_block(block))
        live._echo.is_user_speech.return_value = True
        self.assertFalse(live._barge_in_block(block))

    def test_await_unified_command_cleans_up_on_cancel(self):
        async def _run():
            live = self._bare_live()
            live.out_queue = asyncio.Queue()
            live.out_queue.put_nowait(b"stale")

            async def slow(text, source="hud"):
                await asyncio.sleep(10)

            live._handle_unified_text_command = slow
            outer = asyncio.create_task(live._await_unified_command("hi"))
            await asyncio.sleep(0)
            inner = live._unified_task
            self.assertIsNot(inner, outer)
            inner.cancel()
            await outer
            self.assertFalse(outer.cancelled())
            self.assertIsNone(live._unified_task)
            self.assertTrue(live.out_queue.empty())
            live.ui.clear_active_task.assert_called_once_with(success=False)
            live.ui.set_state.assert_called()

        asyncio.run(_run())

    def test_play_tts_tracks_active_player_and_reference_callback(self):
        async def _run():
            live = self._bare_live()
            live.ui.set_audio_level = mock.Mock()
            player = mock.Mock()

            def speak(text, on_level=None, on_reference=None):
                self.assertIs(live._active_tts_player, player)
                self.assertIsNotNone(on_reference)
                on_reference(np.zeros(8, dtype=np.float32), 16000, 0.2)

            player.speak.side_effect = speak
            with mock.patch("core.tts.create_tts_player", return_value=player):
                await live._play_tts("antwort")
            self.assertIsNone(live._active_tts_player)
            self.assertEqual(live._echo.note_output.call_count, 1)

        asyncio.run(_run())


if __name__ == "__main__":
    unittest.main()
