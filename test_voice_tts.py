#!/usr/bin/env python3
"""
Simple Voice TTS Test - Test Text-to-Speech in Browser

This script creates a minimal Streamlit app to test if the TTS actually works.
Run this with: streamlit run test_voice_tts.py
"""

import streamlit as st
import streamlit.components.v1 as components


def speak_text(text: str, rate: float = 1.0, pitch: float = 1.0, volume: float = 1.0):
    """
    Use browser's Web Speech API to speak text.
    """
    js_code = f"""
    <script>
        if ('speechSynthesis' in window) {{
            console.log('Speech synthesis supported!');

            // Cancel any previous speech
            window.speechSynthesis.cancel();

            var utterance = new SpeechSynthesisUtterance("{text}");
            utterance.rate = {rate};
            utterance.pitch = {pitch};
            utterance.volume = {volume};
            utterance.lang = 'en-US';

            utterance.onstart = function(event) {{
                console.log('Speech started');
                document.getElementById('speech-status').innerText = '🔊 Speaking...';
            }};

            utterance.onend = function(event) {{
                console.log('Speech ended');
                document.getElementById('speech-status').innerText = '✅ Speech completed';
            }};

            utterance.onerror = function(event) {{
                console.error('Speech error:', event.error);
                document.getElementById('speech-status').innerText = '❌ Speech error: ' + event.error;
            }};

            window.speechSynthesis.speak(utterance);
        }} else {{
            console.error('Speech synthesis not supported');
            document.getElementById('speech-status').innerText = '❌ Speech synthesis not supported in this browser';
        }}
    </script>
    """

    components.html(js_code, height=0)


def main():
    st.set_page_config(page_title="Voice TTS Test", page_icon="🎤")

    st.title("🎤 Voice TTS Test")
    st.markdown("Test if Text-to-Speech actually works in your browser")

    # Status display
    st.markdown(
        '<div id="speech-status">🔇 Ready to speak</div>', unsafe_allow_html=True
    )

    # Text input
    text_to_speak = st.text_input(
        "Enter text to speak:",
        "Hello! This is a test of the voice synthesis system. You should be able to hear this text being spoken aloud.",
    )

    # Voice settings
    col1, col2, col3 = st.columns(3)
    with col1:
        rate = st.slider("Speech Rate", 0.5, 2.0, 1.0, 0.1)
    with col2:
        pitch = st.slider("Pitch", 0.5, 2.0, 1.0, 0.1)
    with col3:
        volume = st.slider("Volume", 0.0, 1.0, 1.0, 0.1)

    # Speak button
    if st.button("🔊 Speak Now", type="primary"):
        if text_to_speak:
            st.info("🎧 Listen carefully... You should hear the text being spoken!")
            speak_text(text_to_speak, rate, pitch, volume)
        else:
            st.error("Please enter some text to speak")

    # Test phrases
    st.subheader("📋 Quick Test Phrases")

    test_phrases = [
        "Hello, I am your AI assistant.",
        "The current time is now.",
        "This is a test of the emergency broadcast system.",
        "Voice synthesis is working perfectly!",
        "Thank you for testing the voice system.",
    ]

    for phrase in test_phrases:
        if st.button(f"🔊 '{phrase}'"):
            speak_text(phrase, rate, pitch, volume)
            st.success(f"Speaking: '{phrase}'")

    # Browser compatibility info
    st.subheader("🌐 Browser Compatibility")
    st.markdown(
        """
    **Supported Browsers:**
    - ✅ Chrome (full support)
    - ✅ Safari (partial support)
    - ✅ Firefox (full support)
    - ✅ Edge (full support)

    **If you can't hear anything:**
    1. Check your browser's audio/microphone permissions
    2. Make sure your speakers are working
    3. Try refreshing the page
    4. Check browser console for errors
    """
    )

    # Manual JavaScript test
    st.subheader("🔧 Manual JavaScript Test")
    st.code(
        """
    // Test in browser console:
    const utterance = new SpeechSynthesisUtterance("Hello from console!");
    window.speechSynthesis.speak(utterance);
    """,
        language="javascript",
    )


if __name__ == "__main__":
    main()
