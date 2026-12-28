"""Lightweight microphone front-end for Ultron's STT.

Two cheap stages, both optional and fail-open:

* a one-pole high-pass (~100 Hz) that strips DC offset, handling rumble and
  low-frequency fan hum before RMS / VAD / STT see the signal;
* a WebRTC VAD gate (``webrtcvad``, small C extension) that tells the STT
  worker whether a 64 ms chunk plausibly contains voice. The worker ANDs it
  with its RMS threshold, so keyboard clatter, clicks and steady broadband
  noise no longer start a transcription round-trip that Google will reject
  anyway.

If ``webrtcvad`` is missing the gate degrades to pass-through and the old
RMS-only behaviour stays intact.
"""

from __future__ import annotations

import math
import os

import numpy as np

_DEFAULT_SR = 16000
_DEFAULT_FRAME_MS = 30
_HIGHPASS_HZ = 100.0


def _env_flag(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() not in ("0", "false", "off", "no", "")


class VoiceGate:
    """Band-limit a PCM stream and report whether a chunk contains voice."""

    def __init__(
        self,
        sample_rate: int = _DEFAULT_SR,
        frame_ms: int = _DEFAULT_FRAME_MS,
        aggressiveness: int = 2,
        highpass: bool = True,
        enabled: bool = True,
    ) -> None:
        self.sample_rate = int(sample_rate)
        self.frame_ms = int(frame_ms)
        self.aggressiveness = max(0, min(3, int(aggressiveness)))
        self.highpass_enabled = bool(highpass)
        self._vad = None
        self.vad_available = False
        if enabled:
            try:
                import webrtcvad  # type: ignore

                self._vad = webrtcvad.Vad(self.aggressiveness)
                self.vad_available = True
            except Exception:
                self._vad = None
        # One-pole high-pass state (float samples, 0..32768 scale).
        self._hp_a = 1.0 / (1.0 + 2.0 * math.pi * _HIGHPASS_HZ / self.sample_rate)
        self._hp_prev_x = 0.0
        self._hp_prev_y = 0.0
        self._frame_samples = max(1, self.sample_rate * self.frame_ms // 1000)
        self._remainder = np.zeros(0, dtype=np.int16)

    @classmethod
    def from_env(cls, sample_rate: int = _DEFAULT_SR) -> "VoiceGate":
        enabled = _env_flag("ULTRON_STT_VAD", True)
        highpass = _env_flag("ULTRON_STT_HIGHPASS", True)
        try:
            aggr = int(os.environ.get("ULTRON_STT_VAD_AGGR", "2"))
        except ValueError:
            aggr = 2
        return cls(
            sample_rate=sample_rate,
            aggressiveness=aggr,
            highpass=highpass,
            enabled=enabled,
        )

    def _highpass(self, x: np.ndarray) -> np.ndarray:
        """Apply a one-pole high-pass in place-safe fashion."""
        if not self.highpass_enabled or x.size == 0:
            return x
        a = self._hp_a
        px, py = self._hp_prev_x, self._hp_prev_y
        out = np.empty_like(x)
        # Python loop over 1024 samples per 64 ms chunk is well under a
        # millisecond here; a stateful filter matches across chunk borders.
        xl = x.tolist()
        outl = [0.0] * len(xl)
        for i, xi in enumerate(xl):
            yi = a * (py + xi - px)
            outl[i] = yi
            px = xi
            py = yi
        self._hp_prev_x, self._hp_prev_y = px, py
        out[:] = outl
        return out

    def _vad_voiced(self, pcm_int16: np.ndarray) -> bool:
        if self._vad is None:
            return True  # fail-open: fall back to RMS-only gating
        if self._remainder.size:
            data = np.concatenate((self._remainder, pcm_int16))
        else:
            data = pcm_int16
        n = self._frame_samples
        start = 0
        voiced = False
        while data.size - start >= n:
            frame = data[start:start + n]
            start += n
            try:
                if self._vad.is_speech(frame.tobytes(), self.sample_rate):
                    voiced = True
            except Exception:
                # malformed frame / extension hiccup: never block STT
                voiced = True
        self._remainder = data[start:].copy() if start < data.size else np.zeros(0, dtype=np.int16)
        return voiced

    def process(self, pcm: bytes) -> tuple[bytes, bool]:
        """Return ``(filtered_pcm_bytes, voiced)`` for one PCM-16 mono chunk."""
        if not pcm:
            return pcm, False
        try:
            samples = np.frombuffer(pcm, dtype=np.int16).astype(np.float32)
        except Exception:
            return pcm, True
        if samples.size == 0:
            return pcm, False
        try:
            filtered = self._highpass(samples)
            clipped = np.clip(filtered, -32768.0, 32767.0).astype(np.int16)
            voiced = self._vad_voiced(clipped)
            return clipped.tobytes(), voiced
        except Exception:
            return pcm, True
