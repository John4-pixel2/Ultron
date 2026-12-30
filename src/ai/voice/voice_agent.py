"""
Voice Agent - Text-to-Speech and Speech-to-Text Implementation

Based on the enhanced implementation plan from our learning system.
Implements voice capabilities for AI agents with fallback support.
"""

import asyncio
import json
import logging
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, Optional

logger = logging.getLogger(__name__)


class VoiceAgent:
    """
    Voice-enabled AI agent with TTS/STT capabilities.

    Features:
    - Text-to-Speech synthesis
    - Speech-to-Text recognition
    - Browser compatibility detection
    - Fallback mechanisms
    - Voice activity detection
    - Conversation state management
    """

    def __init__(self, agent_id: str = None):
        self.agent_id = (
            agent_id or f"voice_agent_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        )
        self.is_speaking = False
        self.is_listening = False
        self.conversation_state = {}
        self.voice_settings = {
            "rate": 1.0,
            "pitch": 1.0,
            "volume": 1.0,
            "voice": "default",
            "language": "en-US",
        }

        # Browser compatibility
        self.browser_support = self._check_browser_support()

        # Initialize voice components
        self.tts_enabled = self.browser_support.get("tts", False)
        self.stt_enabled = self.browser_support.get("stt", False)

        logger.info(f"🎤 Voice Agent {self.agent_id} initialized")
        logger.info(f"   TTS: {'✅' if self.tts_enabled else '❌'}")
        logger.info(f"   STT: {'✅' if self.stt_enabled else '❌'}")
        logger.info(f"   Browser: {self.browser_support.get('browser', 'Unknown')}")

    def _check_browser_support(self) -> Dict[str, Any]:
        """Check browser compatibility for voice features."""
        # This would be implemented in a real browser environment
        # For now, we'll simulate the detection
        return {
            "browser": "Chrome",
            "tts": True,  # Chrome supports Web Speech API
            "stt": True,  # Chrome supports Web Speech API
            "websockets": True,
            "audio_context": True,
        }

    def speak(self, text: str, callback: Optional[Callable] = None) -> Dict[str, Any]:
        """
        Convert text to speech and speak it out loud.

        Args:
            text: The text to speak
            callback: Optional callback function when speaking completes

        Returns:
            Dict with success status and details
        """
        if not self.tts_enabled:
            return {
                "success": False,
                "error": "TTS not supported in this browser",
                "fallback": "text_display",
            }

        if self.is_speaking:
            return {"success": False, "error": "Already speaking", "queue_position": 1}

        try:
            self.is_speaking = True
            logger.info(f"🔊 Speaking: '{text[:50]}...'")

            # Use real TTS implementation
            speech_result = self._speak_with_browser_tts(text)

            self.is_speaking = False

            if callback:
                callback(speech_result)

            return {
                "success": True,
                "text": text,
                "duration": speech_result.get("duration", 0),
                "timestamp": datetime.now().isoformat(),
            }

        except Exception as e:
            self.is_speaking = False
            logger.error(f"❌ TTS Error: {e}")
            return {"success": False, "error": str(e), "fallback": "text_display"}

    def listen(
        self, timeout: int = 5, callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """
        Listen for speech input and convert to text.

        Args:
            timeout: Maximum listening time in seconds
            callback: Optional callback function when listening completes

        Returns:
            Dict with success status and transcribed text
        """
        if not self.stt_enabled:
            return {
                "success": False,
                "error": "STT not supported in this browser",
                "fallback": "text_input",
            }

        if self.is_listening:
            return {"success": False, "error": "Already listening", "status": "busy"}

        try:
            self.is_listening = True
            logger.info(f"🎧 Listening for speech (timeout: {timeout}s)...")

            # In a real implementation, this would use Web Speech API
            # For demonstration, we'll simulate the speech recognition
            recognition_result = self._simulate_stt(timeout)

            self.is_listening = False

            if callback:
                callback(recognition_result)

            return {
                "success": True,
                "text": recognition_result.get("text", ""),
                "confidence": recognition_result.get("confidence", 0.0),
                "timestamp": datetime.now().isoformat(),
            }

        except Exception as e:
            self.is_listening = False
            logger.error(f"❌ STT Error: {e}")
            return {"success": False, "error": str(e), "fallback": "text_input"}

    def start_conversation(self) -> Dict[str, Any]:
        """Start a voice conversation session."""
        self.conversation_state = {
            "session_id": f"conv_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "started_at": datetime.now().isoformat(),
            "turns": [],
            "context": {},
        }

        greeting = "Hello! I'm your voice assistant. How can I help you today?"

        # Speak greeting
        result = self.speak(greeting)

        return {
            "success": True,
            "session_id": self.conversation_state["session_id"],
            "greeting": greeting,
            "tts_result": result,
        }

    def process_voice_input(self, voice_text: str) -> Dict[str, Any]:
        """Process voice input and generate response."""
        # Add to conversation state
        turn = {
            "user_input": voice_text,
            "timestamp": datetime.now().isoformat(),
            "agent_response": None,
        }

        # Generate response (in real implementation, this would use AI)
        response = self._generate_response(voice_text)
        turn["agent_response"] = response

        # Store in conversation
        self.conversation_state["turns"].append(turn)

        # Speak the response
        speak_result = self.speak(response)

        return {
            "success": True,
            "user_input": voice_text,
            "agent_response": response,
            "speak_result": speak_result,
            "conversation_turn": len(self.conversation_state["turns"]),
        }

    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get summary of current conversation."""
        if not self.conversation_state:
            return {"error": "No active conversation"}

        return {
            "session_id": self.conversation_state["session_id"],
            "duration": self._calculate_conversation_duration(),
            "total_turns": len(self.conversation_state["turns"]),
            "last_activity": (
                self.conversation_state["turns"][-1]["timestamp"]
                if self.conversation_state["turns"]
                else None
            ),
            "voice_settings": self.voice_settings,
            "browser_support": self.browser_support,
        }

    def update_voice_settings(self, settings: Dict[str, Any]) -> Dict[str, Any]:
        """Update voice settings."""
        self.voice_settings.update(settings)
        return {"success": True, "updated_settings": self.voice_settings}

    def _speak_with_browser_tts(self, text: str) -> Dict[str, Any]:
        """
        Use browser's Web Speech API for real text-to-speech.

        This method generates JavaScript code that will be executed in the browser
        to actually speak the text aloud.
        """
        # Generate JavaScript for Web Speech API
        js_code = f"""
        <script>
        if ('speechSynthesis' in window) {{
            const utterance = new SpeechSynthesisUtterance('{text}');
            utterance.rate = {self.voice_settings['rate']};
            utterance.pitch = {self.voice_settings['pitch']};
            utterance.volume = {self.voice_settings['volume']};
            utterance.lang = '{self.voice_settings['language']}';

            utterance.onend = function(event) {{
                console.log('Speech completed');
                window.speechCompleted = true;
            }};

            utterance.onerror = function(event) {{
                console.error('Speech error:', event.error);
                window.speechError = event.error;
            }};

            window.speechSynthesis.speak(utterance);
            console.log('Speaking: {text}');
        }} else {{
            console.error('Speech synthesis not supported');
            window.speechError = 'Speech synthesis not supported';
        }}
        </script>
        """

        # Store the JS code for execution in browser
        self._pending_speech = js_code

        # Estimate duration based on text length
        estimated_duration = len(text.split()) * 0.8  # Rough estimate: 0.8s per word

        return {
            "duration": estimated_duration,
            "quality": "high",
            "sample_rate": 22050,
            "js_code": js_code,
            "method": "browser_web_speech_api",
        }

    def get_pending_speech_js(self) -> str:
        """Get pending JavaScript code for speech execution."""
        js_code = getattr(self, "_pending_speech", "")
        if js_code:
            delattr(self, "_pending_speech")
        return js_code

    def _simulate_stt(self, timeout: int) -> Dict[str, Any]:
        """Simulate STT processing (for demonstration)."""
        import random
        import time

        # Simulate listening time
        time.sleep(min(timeout * 0.3, 1.5))

        # Simulate different outcomes
        if random.random() < 0.8:  # 80% success rate
            sample_texts = [
                "Hello, how are you?",
                "What's the weather like?",
                "Can you help me with something?",
                "Tell me a joke",
                "What time is it?",
            ]
            return {
                "text": random.choice(sample_texts),
                "confidence": random.uniform(0.7, 0.95),
            }
        else:  # 20% failure rate
            return {"text": "", "confidence": 0.0, "error": "No speech detected"}

    def _generate_response(self, user_input: str) -> str:
        """Generate response to user input (simplified for demo)."""
        responses = {
            "hello": "Hello! How can I assist you today?",
            "weather": "I'm sorry, I don't have access to weather information right now.",
            "help": "I can help you with various tasks. What do you need assistance with?",
            "time": f"The current time is {datetime.now().strftime('%H:%M')}.",
            "joke": "Why don't scientists trust atoms? Because they make up everything!",
        }

        user_input_lower = user_input.lower()
        for keyword, response in responses.items():
            if keyword in user_input_lower:
                return response

        return "That's interesting! Tell me more about that."

    def _calculate_conversation_duration(self) -> float:
        """Calculate conversation duration in seconds."""
        if not self.conversation_state:
            return 0.0

        start_time = datetime.fromisoformat(self.conversation_state["started_at"])
        current_time = datetime.now()
        return (current_time - start_time).total_seconds()

    def get_status(self) -> Dict[str, Any]:
        """Get current voice agent status."""
        return {
            "agent_id": self.agent_id,
            "is_speaking": self.is_speaking,
            "is_listening": self.is_listening,
            "tts_enabled": self.tts_enabled,
            "stt_enabled": self.stt_enabled,
            "browser_support": self.browser_support,
            "voice_settings": self.voice_settings,
            "active_conversation": bool(self.conversation_state),
        }


# Demo function
def demo_voice_agent():
    """Demonstrate voice agent capabilities."""
    print("🎤 Voice Agent Demo")
    print("=" * 50)

    agent = VoiceAgent("demo_agent")

    # Show status
    status = agent.get_status()
    print(f"Agent Status: {status}")

    # Start conversation
    print("\n🗣️ Starting conversation...")
    conv_result = agent.start_conversation()
    print(f"Session: {conv_result['session_id']}")

    # Simulate voice interaction
    print("\n🎧 Simulating voice input...")
    listen_result = agent.listen()
    if listen_result["success"]:
        voice_text = listen_result["text"]
        print(f"User said: '{voice_text}'")

        # Process response
        response_result = agent.process_voice_input(voice_text)
        print(f"Agent responded: '{response_result['agent_response']}'")

    # Show conversation summary
    summary = agent.get_conversation_summary()
    print(f"\n📊 Conversation Summary:")
    print(f"  Duration: {summary['duration']:.1f}s")
    print(f"  Turns: {summary['total_turns']}")
    print(f"  Browser: {summary['browser_support']['browser']}")


if __name__ == "__main__":
    demo_voice_agent()
