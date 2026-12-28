from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

OPERATOR_DIR = Path(__file__).resolve().parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

from core.audio_gate import VoiceGate  # noqa: E402


class VoiceGateTests(unittest.TestCase):
    def test_silence_is_not_voiced_and_passthrough_length_preserved(self):
        gate = VoiceGate(16000, enabled=True)
        pcm = np.zeros(1024, dtype=np.int16).tobytes()
        out, voiced = gate.process(pcm)
        self.assertEqual(len(out), len(pcm))
        self.assertFalse(voiced)

    def test_highpass_removes_dc_offset(self):
        gate = VoiceGate(16000, highpass=True, enabled=False)
        pcm = np.full(1024, 1000, dtype=np.int16).tobytes()
        out, voiced = gate.process(pcm)
        samples = np.frombuffer(out, dtype=np.int16).astype(np.float32)
        self.assertLess(abs(float(samples.mean())), 100.0)
        self.assertTrue(voiced)  # VAD disabled -> fail-open

    def test_disabled_gate_passes_audio_through(self):
        gate = VoiceGate(16000, highpass=False, enabled=False)
        pcm = np.full(1024, 500, dtype=np.int16).tobytes()
        out, voiced = gate.process(pcm)
        self.assertEqual(out, pcm)
        self.assertTrue(voiced)

    def test_missing_webrtcvad_falls_back_open(self):
        with mock.patch.dict(sys.modules, {"webrtcvad": None}):
            gate = VoiceGate(16000, enabled=True)
        self.assertFalse(gate.vad_available)
        pcm = np.full(1024, 300, dtype=np.int16).tobytes()
        out, voiced = gate.process(pcm)
        self.assertEqual(len(out), len(pcm))
        self.assertTrue(voiced)

    def test_empty_chunk(self):
        gate = VoiceGate(16000, enabled=True)
        out, voiced = gate.process(b"")
        self.assertEqual(out, b"")
        self.assertFalse(voiced)


if __name__ == "__main__":
    unittest.main()
