"""
Advanced Text-to-Speech System for AQUAL

Hybrid TTS implementation with multiple backends:
- Browser-based (Web Speech API) - No installation required
- Google TTS (gTTS) - Good quality, easy setup
- HuggingFace TTS - State-of-the-art quality
- Offline TTS (pyttsx3) - Works without internet
"""

import json
import logging
import os
import sys
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import streamlit as st
import streamlit.components.v1 as components

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

logger = logging.getLogger(__name__)


class TTSBackend(ABC):
    """Abstract base class for TTS backends."""

    @abstractmethod
    def speak(self, text: str, **kwargs) -> bool:
        """Speak text using this backend."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if this backend is available."""
        pass


class BrowserTTS(TTSBackend):
    """Browser-based TTS using Web Speech API."""

    def __init__(self, language: str = "de-DE"):
        self.language = language

    def is_available(self) -> bool:
        return True  # Always available in modern browsers

    def speak(self, text: str, **kwargs) -> bool:
        """Speak using browser TTS."""
        try:
            # Escape text for JavaScript
            safe_text = text.replace("'", "\\'").replace("\n", " ").replace('"', '\\"')

            tts_html = f"""
            <div id="tts-container-{hash(text)}">
                <script>
                function speakText_{hash(text)}() {{
                    const text = '{safe_text}';
                    const utterance = new SpeechSynthesisUtterance(text);
                    utterance.lang = '{self.language}';
                    utterance.rate = {kwargs.get('rate', 1.0)};
                    utterance.pitch = {kwargs.get('pitch', 1.0)};
                    utterance.volume = {kwargs.get('volume', 1.0)};

                    // Cancel any ongoing speech
                    window.speechSynthesis.cancel();
                    window.speechSynthesis.speak(utterance);
                }}

                // Auto-speak if auto_speak is true
                if ({str(kwargs.get('auto_speak', False)).lower() == 'true'}) {{
                    setTimeout(speakText_{hash(text)}, 100);
                }}
                </script>

                <button onclick="speakText_{hash(text)}()" style="
                    background: #1f77b4;
                    color: white;
                    padding: 8px 16px;
                    border: none;
                    border-radius: 5px;
                    cursor: pointer;
                    font-size: 14px;
                    margin: 5px 0;
                " title="Text vorlesen mit Browser-TTS">
                    🔊 Browser-Vorlesen
                </button>
            </div>
            """

            return tts_html
        except Exception as e:
            logger.error(f"Browser TTS error: {e}")
            return f"<span style='color: red;'>❌ TTS Fehler</span>"


class GoogleTTS(TTSBackend):
    """Google TTS using gTTS library."""

    def __init__(self, language: str = "de"):
        self.language = language
        self.temp_dir = PROJECT_ROOT / "temp" / "tts"
        self.temp_dir.mkdir(parents=True, exist_ok=True)

    def is_available(self) -> bool:
        try:
            import gtts

            return True
        except ImportError:
            return False

    def speak(self, text: str, **kwargs) -> bool:
        """Speak using Google TTS."""
        try:
            import base64
            import io

            from gtts import gTTS

            # Generate audio
            tts = gTTS(text=text, lang=self.language, slow=kwargs.get("slow", False))

            # Save to bytes buffer
            fp = io.BytesIO()
            tts.write_to_fp(fp)
            fp.seek(0)

            # Convert to base64 for HTML embedding
            audio_data = base64.b64encode(fp.read()).decode()

            audio_html = f"""
            <audio controls autoplay style="width: 100%; margin: 5px 0;">
                <source src="data:audio/mp3;base64,{audio_data}" type="audio/mpeg">
                Ihr Browser unterstützt Audio nicht.
            </audio>
            """

            return audio_html
        except Exception as e:
            logger.error(f"Google TTS error: {e}")
            return f"<span style='color: red;'>❌ Google TTS nicht verfügbar</span>"


class HuggingFaceTTS(TTSBackend):
    """HuggingFace TTS using transformer models."""

    def __init__(self, model_name: str = "facebook/mms-tts-deu"):
        self.model_name = model_name
        self.temp_dir = PROJECT_ROOT / "temp" / "tts"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self._model = None
        self._tokenizer = None

    def is_available(self) -> bool:
        try:
            import torch
            import transformers

            return True
        except ImportError:
            return False

    def _load_model(self):
        """Load TTS model on demand."""
        if self._model is None:
            try:
                import torch
                from transformers import AutoTokenizer, VitsModel

                logger.info(f"Loading HuggingFace TTS model: {self.model_name}")
                self._model = VitsModel.from_pretrained(self.model_name)
                self._tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            except Exception as e:
                logger.error(f"Failed to load HuggingFace model: {e}")
                return False
        return True

    def speak(self, text: str, **kwargs) -> bool:
        """Speak using HuggingFace TTS."""
        try:
            if not self._load_model():
                return f"<span style='color: red;'>❌ Modell konnte nicht geladen werden</span>"

            import soundfile as sf
            import torch

            # Generate audio
            inputs = self._tokenizer(text, return_tensors="pt")

            with torch.no_grad():
                output = self._model(**inputs).waveform

            # Save audio
            audio_path = self.temp_dir / f"hf_tts_{hash(text)}.wav"
            sf.write(str(audio_path), output.squeeze().cpu().numpy(), 16000)

            # Convert to base64 for HTML embedding
            import base64

            with open(audio_path, "rb") as f:
                audio_data = base64.b64encode(f.read()).decode()

            audio_html = f"""
            <audio controls autoplay style="width: 100%; margin: 5px 0;">
                <source src="data:audio/wav;base64,{audio_data}" type="audio/wav">
                Ihr Browser unterstützt Audio nicht.
            </audio>
            """

            # Clean up temp file
            audio_path.unlink(missing_ok=True)

            return audio_html
        except Exception as e:
            logger.error(f"HuggingFace TTS error: {e}")
            return f"<span style='color: red;'>❌ HuggingFace TTS Fehler</span>"


class OfflineTTS(TTSBackend):
    """Offline TTS using pyttsx3."""

    def __init__(self, voice_config: Dict[str, Any] = None):
        self.voice_config = voice_config or {}
        self._engine = None

    def is_available(self) -> bool:
        try:
            import pyttsx3

            return True
        except ImportError:
            return False

    def _init_engine(self):
        """Initialize TTS engine."""
        if self._engine is None:
            try:
                import pyttsx3

                self._engine = pyttsx3.init()

                # Configure voice
                voices = self._engine.getProperty("voices")

                # Try to find German voice
                for voice in voices:
                    if any(
                        keyword in voice.name.lower()
                        for keyword in ["german", "deutsch", "de"]
                    ):
                        self._engine.setProperty("voice", voice.id)
                        break

                # Set properties
                self._engine.setProperty("rate", self.voice_config.get("rate", 150))
                self._engine.setProperty("volume", self.voice_config.get("volume", 1.0))

            except Exception as e:
                logger.error(f"Failed to initialize offline TTS: {e}")
                return False
        return True

    def speak(self, text: str, **kwargs) -> bool:
        """Speak using offline TTS."""
        try:
            if not self._init_engine():
                return f"<span style='color: red;'>❌ Offline TTS Fehler</span>"

            # Speak in background thread
            import threading

            def speak_thread():
                self._engine.say(text)
                self._engine.runAndWait()

            thread = threading.Thread(target=speak_thread)
            thread.daemon = True
            thread.start()

            return f"<span style='color: green;'>🔊 Offline TTS aktiv</span>"
        except Exception as e:
            logger.error(f"Offline TTS error: {e}")
            return f"<span style='color: red;'>❌ Offline TTS Fehler</span>"


class SmartTTS:
    """
    Smart Text-to-Speech System with multiple backends.

    Automatically selects the best available backend:
    1. Browser TTS (always available, no installation)
    2. Google TTS (good quality, requires gtts)
    3. HuggingFace TTS (best quality, requires transformers)
    4. Offline TTS (works offline, requires pyttsx3)
    """

    def __init__(self, preferred_backend: str = "auto"):
        self.preferred_backend = preferred_backend
        self.backends = {}
        self._initialize_backends()

    def _initialize_backends(self):
        """Initialize all available backends."""
        # Browser TTS (always available)
        self.backends["browser"] = BrowserTTS()

        # Google TTS
        self.backends["google"] = GoogleTTS()
        if not self.backends["google"].is_available():
            logger.warning("Google TTS not available - install with: pip install gtts")

        # HuggingFace TTS
        self.backends["huggingface"] = HuggingFaceTTS()
        if not self.backends["huggingface"].is_available():
            logger.warning(
                "HuggingFace TTS not available - install with: pip install transformers torch soundfile"
            )

        # Offline TTS
        self.backends["offline"] = OfflineTTS()
        if not self.backends["offline"].is_available():
            logger.warning(
                "Offline TTS not available - install with: pip install pyttsx3"
            )

    def get_available_backends(self) -> Dict[str, bool]:
        """Get status of all backends."""
        return {name: backend.is_available() for name, backend in self.backends.items()}

    def get_best_backend(self) -> str:
        """Get the best available backend."""
        if (
            self.preferred_backend != "auto"
            and self.backends.get(self.preferred_backend, {}).is_available()
        ):
            return self.preferred_backend

        # Priority order
        priority = ["browser", "google", "huggingface", "offline"]
        for backend_name in priority:
            if self.backends[backend_name].is_available():
                return backend_name

        return "browser"  # Fallback

    def speak(self, text: str, backend: str = None, **kwargs) -> str:
        """
        Speak text using specified or best backend.

        Args:
            text: Text to speak
            backend: Specific backend to use (optional)
            **kwargs: Additional parameters for TTS

        Returns:
            HTML string for rendering
        """
        if not text or not text.strip():
            return ""

        # Select backend
        if backend and backend in self.backends:
            selected_backend = backend
        else:
            selected_backend = self.get_best_backend()

        # Speak using selected backend
        return self.backends[selected_backend].speak(text, **kwargs)

    def add_speech_button(self, text: str, key: str = None, **kwargs) -> None:
        """
        Add a speech button to Streamlit interface.

        Args:
            text: Text to speak
            key: Unique key for Streamlit
            **kwargs: Additional TTS parameters
        """
        if not text or not text.strip():
            return

        # Get best backend
        backend = self.get_best_backend()

        # Create columns for button and status
        col1, col2, col3 = st.columns([1, 2, 1])

        with col1:
            # Speech button
            button_key = (
                f"tts_{key}_{hash(text) % 10000}"
                if key
                else f"tts_{hash(text) % 10000}"
            )

            if st.button("🔊", key=button_key, help=f"Vorlesen mit {backend} TTS"):
                st.session_state[f"tts_playing_{button_key}"] = True

        with col2:
            # Display text
            st.write(text[:100] + "..." if len(text) > 100 else text)

        with col3:
            # Backend status
            backend_status = self.get_available_backends()
            available_count = sum(backend_status.values())
            st.caption(f"TTS: {available_count}/{len(backend_status)} verfügbar")

        # Auto-play if enabled
        if kwargs.get("auto_speak", False) or st.session_state.get(
            f"tts_playing_{button_key}", False
        ):
            tts_html = self.speak(text, backend=backend, **kwargs)
            st.markdown(tts_html, unsafe_allow_html=True)

            # Reset playing state
            if f"tts_playing_{button_key}" in st.session_state:
                del st.session_state[f"tts_playing_{button_key}"]

    def add_speech_selector(self, text: str, key: str = None) -> None:
        """
        Add speech button with backend selector.
        """
        if not text or not text.strip():
            return

        # Backend selection
        available_backends = self.get_available_backends()
        available_names = [
            name for name, available in available_backends.items() if available
        ]

        col1, col2 = st.columns([3, 1])

        with col1:
            selected_backend = st.selectbox(
                "TTS Backend:",
                options=available_names,
                index=0,
                key=f"tts_backend_{key}" if key else "tts_backend_default",
            )

        with col2:
            if st.button("🔊", key=f"tts_btn_{key}" if key else "tts_btn_default"):
                tts_html = self.speak(text, backend=selected_backend)
                st.markdown(tts_html, unsafe_allow_html=True)

        # Show text
        st.info(text)

    def get_status_display(self) -> None:
        """Display TTS backend status."""
        with st.expander("🔊 TTS Backend Status", expanded=False):
            backend_status = self.get_available_backends()

            for backend_name, available in backend_status.items():
                status_icon = "✅" if available else "❌"
                status_text = "Verfügbar" if available else "Nicht verfügbar"

                st.write(f"{status_icon} **{backend_name.title()}**: {status_text}")

            # Installation instructions
            st.markdown("### 💡 Installation:")
            st.markdown(
                """
            - **Google TTS**: `pip install gtts`
            - **HuggingFace TTS**: `pip install transformers torch soundfile`
            - **Offline TTS**: `pip install pyttsx3`
            - **Browser TTS**: Keine Installation nötig
            """
            )


# Global TTS instance
smart_tts = SmartTTS()


# Streamlit shorthand functions
def speak(text: str, backend: str = None, **kwargs) -> str:
    """Speak text using smart TTS."""
    return smart_tts.speak(text, backend=backend, **kwargs)


def add_speech_button(text: str, key: str = None, **kwargs) -> None:
    """Add speech button to Streamlit."""
    smart_tts.add_speech_button(text, key=key, **kwargs)


def add_speech_selector(text: str, key: str = None) -> None:
    """Add speech button with backend selector."""
    smart_tts.add_speech_selector(text, key=key)


def show_tts_status() -> None:
    """Show TTS backend status."""
    smart_tts.get_status_display()


# Voice command integration
class VoiceCommands:
    """Voice command system for AQUAL."""

    def __init__(self):
        self.commands = {
            "harvest": {
                "keywords": ["harvest", "ernte", "sammle", "knowledge"],
                "action": self._handle_harvest_command,
            },
            "agents": {
                "keywords": ["agents", "agenten", "ki", "status"],
                "action": self._handle_agents_command,
            },
            "help": {
                "keywords": ["hilfe", "help", "hilfe", "anleitung"],
                "action": self._handle_help_command,
            },
            "docs": {
                "keywords": ["dokumentation", "docs", "handbuch", "manual"],
                "action": self._handle_docs_command,
            },
        }

    def process_command(self, text: str) -> Optional[Dict[str, Any]]:
        """Process voice command and return action."""
        text_lower = text.lower()

        for command_name, command_info in self.commands.items():
            if any(keyword in text_lower for keyword in command_info["keywords"]):
                return {
                    "command": command_name,
                    "action": command_info["action"],
                    "text": text,
                }

        return None

    def _handle_harvest_command(self, text: str) -> Dict[str, Any]:
        """Handle harvest command."""
        # Extract URL from text
        import re

        urls = re.findall(r"https?://[^\s]+", text)

        if urls:
            return {
                "type": "harvest_url",
                "url": urls[0],
                "message": f"Ernte Knowledge von: {urls[0]}",
            }
        else:
            return {
                "type": "harvest_prompt",
                "message": "Welche URL soll ich ernten? Bitte nennen Sie eine GitHub-Repository oder Webseite.",
            }

    def _handle_agents_command(self, text: str) -> Dict[str, Any]:
        """Handle agents command."""
        return {
            "type": "agents_status",
            "message": "Agenten-Status wird abgerufen...",
            "action": "show_agents_dashboard",
        }

    def _handle_help_command(self, text: str) -> Dict[str, Any]:
        """Handle help command."""
        return {
            "type": "help_request",
            "message": "Hilfe wird geladen...",
            "action": "show_documentation",
        }

    def _handle_docs_command(self, text: str) -> Dict[str, Any]:
        """Handle documentation command."""
        return {
            "type": "documentation_request",
            "message": "Dokumentation wird geöffnet...",
            "action": "show_manuals",
        }


# Global voice commands instance
voice_commands = VoiceCommands()


def process_voice_command(text: str) -> Optional[Dict[str, Any]]:
    """Process voice command."""
    return voice_commands.process_command(text)
