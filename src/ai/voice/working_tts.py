"""
Working TTS - Direct JavaScript implementation that works like Audio Debug Tool

Uses the same approach as the working Audio Debug Tool.
"""

import hashlib
from typing import Any, Dict

import streamlit as st
import streamlit.components.v1 as components


def add_working_speech_button(text: str, key: str = None, **kwargs) -> None:
    """
    Add a working speech button using direct JavaScript (like Audio Debug Tool).

    This works because it uses the same approach as the Audio Debug Tool
    that you confirmed is working.
    """
    if not text or not text.strip():
        return

    # Generate unique ID
    unique_id = f"speech_{hash(text) % 10000}_{hash(key or '') % 10000}"

    # Create the working HTML with JavaScript (same as Audio Debug Tool)
    tts_html = f"""
    <div style="padding: 10px; border: 1px solid #ddd; border-radius: 5px; margin: 5px 0;">
        <div style="display: flex; align-items: center; gap: 10px;">
            <button onclick="speakText_{unique_id}()" style="
                background: #1f77b4;
                color: white;
                padding: 8px 16px;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                font-size: 14px;
                min-width: 80px;
            " title="Jetzt Abspielen">
                🔊 Jetzt Abspielen
            </button>

            <div style="flex: 1;">
                <div style="font-size: 14px; color: #333;">
                    {text[:100] + ('...' if len(text) > 100 else '')}
                </div>
                <div id="status_{unique_id}" style="font-size: 12px; color: #666; margin-top: 2px;">
                    ⏳ Bereit zum Abspielen
                </div>
            </div>
        </div>

        <script>
        function speakText_{unique_id}() {{
            console.log('Starting speech for: {text[:50] + ("..." if len(text) > 50 else "")}...');

            // Check if speech synthesis is available
            if ('speechSynthesis' in window) {{
                console.log('Speech synthesis available');

                const text = `{text.replace('`', '\\`').replace('"', '\\"')}`;
                const utterance = new SpeechSynthesisUtterance(text);

                // Configure utterance
                utterance.lang = 'de-DE';
                utterance.rate = {kwargs.get('rate', 1.0)};
                utterance.pitch = {kwargs.get('pitch', 1.0)};
                utterance.volume = {kwargs.get('volume', 1.0)};

                // Event listeners
                utterance.onstart = function(event) {{
                    console.log('Speech started');
                    document.getElementById('status_{unique_id}').innerHTML = '🔊 Spreche...';
                    document.getElementById('status_{unique_id}').style.color = '#1f77b4';
                }};

                utterance.onend = function(event) {{
                    console.log('Speech ended');
                    document.getElementById('status_{unique_id}').innerHTML = '✅ Fertig';
                    document.getElementById('status_{unique_id}').style.color = '#28a745';
                }};

                utterance.onerror = function(event) {{
                    console.error('Speech error:', event);
                    document.getElementById('status_{unique_id}').innerHTML = '❌ Fehler: ' + event.error;
                    document.getElementById('status_{unique_id}').style.color = '#dc3545';
                }};

                // Cancel any ongoing speech
                window.speechSynthesis.cancel();

                // Start speaking
                window.speechSynthesis.speak(utterance);

            }} else {{
                console.error('Speech synthesis not available');
                document.getElementById('status_{unique_id}').innerHTML = '❌ Sprachsynthese nicht verfügbar';
                document.getElementById('status_{unique_id}').style.color = '#dc3545';
            }}
        }}

        // Load voices when ready
        if ('speechSynthesis' in window) {{
            window.speechSynthesis.onvoiceschanged = function() {{
                console.log('Voices loaded for {unique_id}');
            }};
        }}
        </script>
    </div>
    """

    # Render the HTML
    components.html(tts_html, height=80)


def add_simple_speech_button(text: str, key: str = None) -> None:
    """
    Add a simple speech button (minimal version).
    """
    if not text or not text.strip():
        return

    # Generate unique ID
    unique_id = f"simple_{hash(text) % 10000}_{hash(key or '') % 10000}"

    # Simple HTML with JavaScript
    tts_html = f"""
    <div style="margin: 5px 0;">
        <button onclick="speakSimple_{unique_id}()" style="
            background: #28a745;
            color: white;
            padding: 6px 12px;
            border: none;
            border-radius: 3px;
            cursor: pointer;
            font-size: 12px;
        ">
            🔊 {text[:30] + ('...' if len(text) > 30 else '')}
        </button>

        <script>
        function speakSimple_{unique_id}() {{
            if ('speechSynthesis' in window) {{
                const utterance = new SpeechSynthesisUtterance("{text.replace('`', '\\`').replace('"', '\\"')}");
                utterance.lang = 'de-DE';
                window.speechSynthesis.speak(utterance);
            }}
        }}
        </script>
    </div>
    """

    components.html(tts_html, height=40)


def add_status_speech_button(text: str, status_id: str = None, key: str = None) -> None:
    """
    Add speech button with external status display.
    """
    if not text or not text.strip():
        return

    # Generate unique ID
    unique_id = f"status_{hash(text) % 10000}_{hash(key or '') % 10000}"
    status_element = status_id or f"status_{unique_id}"

    # HTML with external status
    tts_html = f"""
    <div style="margin: 5px 0;">
        <button onclick="speakStatus_{unique_id}()" style="
            background: #007bff;
            color: white;
            padding: 8px 16px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 14px;
        ">
            🔊 Abspielen
        </button>

        <script>
        function speakStatus_{unique_id}() {{
            if ('speechSynthesis' in window) {{
                // Update status if element exists
                const statusEl = document.getElementById('{status_element}');
                if (statusEl) {{
                    statusEl.innerHTML = '🔊 Spreche...';
                    statusEl.style.color = '#007bff';
                }}

                const utterance = new SpeechSynthesisUtterance("{text.replace('`', '\\`').replace('"', '\\"')}");
                utterance.lang = 'de-DE';

                utterance.onend = function() {{
                    if (statusEl) {{
                        statusEl.innerHTML = '✅ Fertig';
                        statusEl.style.color = '#28a745';
                    }}
                }};

                utterance.onerror = function(event) {{
                    if (statusEl) {{
                        statusEl.innerHTML = '❌ Fehler: ' + event.error;
                        statusEl.style.color = '#dc3545';
                    }}
                }};

                window.speechSynthesis.speak(utterance);
            }}
        }}
        </script>
    </div>
    """

    components.html(tts_html, height=40)


# Convenience functions
def working_speak(text: str, **kwargs) -> str:
    """Generate working TTS HTML."""
    unique_id = f"speak_{hash(text) % 10000}"

    tts_html = f"""
    <div style="padding: 10px; border: 1px solid #ddd; border-radius: 5px;">
        <button onclick="speakText_{unique_id}()" style="
            background: #1f77b4;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
        ">
            🔊 Jetzt Abspielen
        </button>

        <div id="status_{unique_id}" style="margin-top: 10px; padding: 5px; background: #f8f9fa; border-radius: 3px;">
            ⏳ Bereit zum Abspielen
        </div>

        <script>
        function speakText_{unique_id}() {{
            if ('speechSynthesis' in window) {{
                const utterance = new SpeechSynthesisUtterance("{text.replace('`', '\\`').replace('"', '\\"')}");
                utterance.lang = 'de-DE';
                utterance.rate = {kwargs.get('rate', 1.0)};
                utterance.pitch = {kwargs.get('pitch', 1.0)};
                utterance.volume = {kwargs.get('volume', 1.0)};

                utterance.onstart = function() {{
                    document.getElementById('status_{unique_id}').innerHTML = '🔊 Spreche...';
                }};

                utterance.onend = function() {{
                    document.getElementById('status_{unique_id}').innerHTML = '✅ Fertig';
                }};

                utterance.onerror = function(event) {{
                    document.getElementById('status_{unique_id}').innerHTML = '❌ Fehler: ' + event.error;
                }};

                window.speechSynthesis.speak(utterance);
            }}
        }}
        </script>
    </div>
    """

    return tts_html
