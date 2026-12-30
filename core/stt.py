"""
Speech-to-Text engines for MARK XL.

Whisper  – offline transcription via faster-whisper (VAD-buffered)
Vosk     – offline streaming transcription (lighter)
"""
import json
import re
import numpy as np

# Domain vocabulary used as Whisper's initial prompt. Greedy decoding at
# beam_size=1 otherwise mishears product/domain words ("screen" -> "scream",
# "Ultron" -> "ultra") often enough to break tool routing.
STT_DOMAIN_PROMPT = (
    "Ultron, Master Sommelier, Bildschirm, Screen, Repository, GitHub, "
    "Projekt, Freigabe, Timer, Kamera, Screenshot."
)

_VISION_VERBS_RE = re.compile(
    r"\b(recognize|recognise|see|view|read|check|look\s+at|show|describe)\b", re.I
)
_SCREAM_RE = re.compile(r"\b(scream|screams)\b", re.I)


def normalize_transcript(text: str) -> str:
    """Targeted post-correction for known domain mis-transcriptions.

    Deliberately conservative: only rewrites words when the surrounding words
    make the intended meaning unambiguous. Unknown garbled input is left alone
    and handled by the clarification rule in the prompt.
    """
    out = " ".join(str(text or "").split())
    if not out:
        return ""
    # "hello ultra can you ..." / "hey ultra ..." -> Ultron
    out = re.sub(r"(?i)\b(hello|hey|hi|hallo)\s+ultra\b", r"\1 Ultron", out)
    out = re.sub(r"(?i)^ultra\s+(?=(?:can|could|please|kannst)\b)", "Ultron ", out)
    # "can you recognize my scream" -> screen (only with a vision verb).
    if _VISION_VERBS_RE.search(out) and _SCREAM_RE.search(out):
        out = _SCREAM_RE.sub("screen", out)
    return out.strip()


class WhisperSTT:
    """Offline transcription using faster-whisper."""

    def __init__(self, model_name: str = "base", language: str | None = None):
        import os
        from faster_whisper import WhisperModel
        print(f"[STT] Loading Whisper '{model_name}'…")
        try:
            import torch
            cuda = torch.cuda.is_available()
        except Exception:
            cuda = False

        def _build(dev: str, ctype: str):
            try:
                return WhisperModel(model_name, device=dev, compute_type=ctype)
            except Exception as _first_err:
                # Offline flag set but model not cached yet → clear flags and download once.
                # Keywords cover multiple huggingface_hub error message variants across versions.
                _e = str(_first_err).lower()
                _offline_keywords = (
                    "offline", "not found", "cache", "localentry",
                    "does not exist", "outgoing", "local_files_only",
                )
                if any(k in _e for k in _offline_keywords):
                    print(f"[STT] Whisper '{model_name}' not in local cache — downloading (one-time, internet required)…")
                    os.environ.pop("HF_HUB_OFFLINE",      None)
                    os.environ.pop("TRANSFORMERS_OFFLINE", None)
                    os.environ.pop("HF_DATASETS_OFFLINE",  None)
                    try:
                        return WhisperModel(model_name, device=dev, compute_type=ctype)
                    except Exception as _dl_err:
                        raise RuntimeError(
                            f"Whisper '{model_name}' model download failed.\n"
                            f"Internet access is required the first time to download the speech model (~75–290 MB).\n"
                            f"After the first download it runs fully offline.\n"
                            f"Details: {_dl_err}"
                        ) from _dl_err
                raise

        device, compute = ("cuda", "float16") if cuda else ("cpu", "int8")
        self._model = _build(device, compute)

        self._language = None if (not language or language.strip().lower() == "auto") else language.strip().lower()
        print(f"[STT] Whisper '{model_name}' ready ({device})")

    def transcribe(self, audio: np.ndarray) -> str:
        """Transcribe a float32 mono 16 kHz numpy array. Returns transcript string."""
        try:
            segments, _ = self._model.transcribe(
                audio,
                language=self._language,
                beam_size=1,                       # greedy — 2-3x faster
                best_of=1,
                condition_on_previous_text=False,  # no hallucinations, faster
                without_timestamps=True,
                vad_filter=False,                  # caller already VAD-segments the audio
                initial_prompt=STT_DOMAIN_PROMPT,
            )
            return " ".join(s.text for s in segments).strip()
        except Exception as e:
            print(f"[STT] Transcription error: {e}")
            raise


class VoskSTT:
    """Streaming transcription using Vosk."""

    def __init__(self, model_path: str | None = None, language: str = "en-us"):
        from vosk import Model, KaldiRecognizer
        print("[STT] Loading Vosk model…")
        if model_path:
            model = Model(model_path)
        else:
            lang  = language.strip().lower() if language and language.strip().lower() != "auto" else "en-us"
            model = Model(lang=lang)
        self._rec = KaldiRecognizer(model, 16000)
        print("[STT] Vosk ready.")

    def process_chunk(self, audio_bytes: bytes) -> tuple[str, bool]:
        """Feed raw int16 LE PCM bytes. Returns (text, is_final)."""
        if self._rec.AcceptWaveform(audio_bytes):
            result = json.loads(self._rec.Result())
            return result.get("text", ""), True
        partial = json.loads(self._rec.PartialResult())
        return partial.get("partial", ""), False
