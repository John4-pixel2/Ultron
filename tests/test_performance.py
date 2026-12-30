from __future__ import annotations

import asyncio
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

OPERATOR_DIR = Path(__file__).resolve().parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

import main  # noqa: E402
from core import llm_client  # noqa: E402
from core.stt import WhisperSTT, normalize_transcript  # noqa: E402


class _FakeResponse:
    status_code = 200

    def __init__(self, data):
        self._data = data
        self.text = "{}"

    def raise_for_status(self):
        return None

    def json(self):
        return self._data


class PerformanceTests(unittest.TestCase):
    def test_drain_queue_discards_stale_audio(self):
        async def _run():
            q = asyncio.Queue(maxsize=5)
            q.put_nowait(b"old-1")
            q.put_nowait(b"old-2")
            main._drain_queue(q)
            self.assertTrue(q.empty())
            main._drain_queue(q)  # empty queue is harmless

        asyncio.run(_run())

    def test_briefing_cache_invalidates_on_file_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "core" / "context").mkdir(parents=True)
            briefing = root / "core" / "project_briefing.md"
            briefing.write_text("A", encoding="utf-8")
            topic = root / "core" / "context" / "topic.md"
            topic.write_text("B", encoding="utf-8")
            with mock.patch.object(main, "BASE_DIR", root), \
                    mock.patch.object(main, "BRIEFING_PATH", briefing):
                main._BRIEFING_CACHE.update(key=None, text="")
                self.assertEqual(main._load_project_briefing(), "A\n\nB")
                briefing.write_text("C", encoding="utf-8")
                st = briefing.stat()
                os.utime(briefing, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000_000))
                self.assertEqual(main._load_project_briefing(), "C\n\nB")
            main._BRIEFING_CACHE.update(key=None, text="")

    def test_openrouter_payload_has_bounded_output_and_fallback_budget(self):
        with mock.patch("memory.config_manager.get_provider_key", return_value="k"), \
                mock.patch("memory.config_manager.get_provider_url", return_value=""), \
                mock.patch("memory.config_manager.get_ai_provider", return_value="openrouter"), \
                mock.patch("memory.config_manager.get_ai_model", return_value="primary"), \
                mock.patch("memory.config_manager.load_api_keys", return_value={}), \
                mock.patch.object(
                    llm_client.requests, "post",
                    return_value=_FakeResponse({"choices": [{"message": {"content": "ok"}}]}),
                ) as post:
            res = llm_client._call_unified_once("hi", provider="openrouter", model="primary", timeout=5)
        self.assertEqual(res["content"], "ok")
        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["max_tokens"], llm_client._MAX_OUTPUT_TOKENS)

        with mock.patch("memory.config_manager.get_provider_key", return_value=""), \
                mock.patch("memory.config_manager.get_provider_url", return_value="http://ollama"), \
                mock.patch("memory.config_manager.get_ai_provider", return_value="ollama"), \
                mock.patch("memory.config_manager.get_ai_model", return_value="gemma3:1b"), \
                mock.patch.object(
                    llm_client.requests, "post",
                    return_value=_FakeResponse({"message": {"content": "lokal"}}),
                ) as post:
            res = llm_client._call_unified_once("hi", provider="ollama", model="gemma3:1b", timeout=5)
        self.assertEqual(res["content"], "lokal")
        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["options"]["num_predict"], llm_client._MAX_OUTPUT_TOKENS)

        calls = []

        def _fail(prompt_or_messages, **kwargs):
            calls.append((kwargs["provider"], kwargs["timeout"]))
            raise RuntimeError("route down")

        with mock.patch("memory.config_manager.get_ai_provider", return_value="openrouter"), \
                mock.patch("memory.config_manager.get_ai_model", return_value="primary"), \
                mock.patch("memory.config_manager.load_api_keys", return_value={}), \
                mock.patch.object(llm_client, "_call_unified_once", side_effect=_fail):
            llm_client._last_working_model.clear()
            llm_client._cooldown_until.clear()
            with self.assertRaises(RuntimeError):
                llm_client.call_unified("hi", provider="openrouter", model="primary", timeout=35)
        remote = [t for cp, t in calls if cp == "openrouter"]
        self.assertTrue(remote)
        self.assertTrue(all(t <= int(llm_client._REMOTE_ATTEMPT_TIMEOUT) for t in remote))
        self.assertIn("ollama", [cp for cp, _t in calls])

    def test_whisper_transcribe_skips_redundant_vad(self):
        stt = object.__new__(WhisperSTT)
        stt._language = None
        stt._model = mock.Mock()
        stt._model.transcribe.return_value = ([mock.Mock(text="hallo")], None)
        self.assertEqual(stt.transcribe(np.zeros(16, dtype=np.float32)), "hallo")
        self.assertFalse(stt._model.transcribe.call_args.kwargs["vad_filter"])
        self.assertIn("Ultron", stt._model.transcribe.call_args.kwargs["initial_prompt"])

    def test_normalize_transcript_repairs_domain_mishearings(self):
        self.assertEqual(
            normalize_transcript("hello ultra can you recognize my scream"),
            "hello Ultron can you recognize my screen",
        )
        self.assertEqual(
            normalize_transcript("Kannst du meinen Bildschirm erkennen?"),
            "Kannst du meinen Bildschirm erkennen?",
        )
        # Ordinary uses of "scream" without a vision verb stay untouched.
        self.assertEqual(normalize_transcript("why did you scream"), "why did you scream")

    def test_ollama_keep_alive_is_bounded_and_configurable(self):
        with mock.patch.object(llm_client, "_load_config", return_value={}), \
                mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("ULTRON_LLM_KEEP_ALIVE", None)
            self.assertEqual(llm_client._ollama_keep_alive(), llm_client._DEFAULT_KEEP_ALIVE)
        with mock.patch.object(llm_client, "_load_config", return_value={"llm_keep_alive": "30m"}):
            os.environ.pop("ULTRON_LLM_KEEP_ALIVE", None)
            self.assertEqual(llm_client._ollama_keep_alive(), "30m")
        with mock.patch.dict(os.environ, {"ULTRON_LLM_KEEP_ALIVE": "120"}):
            self.assertEqual(llm_client._ollama_keep_alive(), 120)
        self.assertNotEqual(llm_client._DEFAULT_KEEP_ALIVE, -1)

    def test_system_monitor_probes_give_up_after_failure(self):
        from actions import system_monitor as sm

        with mock.patch.object(sm, "_pynvml_ok", None), \
                mock.patch.object(sm, "_pynvml_h", None), \
                mock.patch.object(sm, "_nvml_ok", False):
            with mock.patch.dict(sys.modules, {"pynvml": None}):
                self.assertEqual(sm._get_gpu_usage(), -1.0)
            self.assertIs(sm._pynvml_ok, False)
            with mock.patch.dict(sys.modules, {"pynvml": None}):
                self.assertEqual(sm._get_gpu_usage(), -1.0)  # cached, no retry


if __name__ == "__main__":
    unittest.main()
