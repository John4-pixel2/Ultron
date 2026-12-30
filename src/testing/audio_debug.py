"""
Audio Debug Tool - Diagnose TTS playback issues

Simple tool to test audio playback and identify problems.
"""

import sys
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


def test_browser_tts():
    """Test browser TTS with minimal JavaScript."""
    st.header("🔊 Browser TTS Test")

    # Simple test
    test_text = "Hallo, dies ist ein Test der Browser Sprachausgabe"

    st.write(f"**Test Text:** {test_text}")

    # Minimal JavaScript TTS
    tts_html = f"""
    <div style="padding: 20px; border: 2px solid #1f77b4; border-radius: 10px; margin: 10px 0;">
        <h3>🔊 Browser TTS Test</h3>
        <p>Text: {test_text}</p>

        <button onclick="testSpeech()" style="
            background: #1f77b4;
            color: white;
            padding: 15px 30px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            margin: 10px 0;
        ">
            🔊 Jetzt Abspielen
        </button>

        <script>
        function testSpeech() {{
            console.log('Starting speech test...');

            // Check if speech synthesis is available
            if ('speechSynthesis' in window) {{
                console.log('Speech synthesis available');

                const text = '{test_text}';
                const utterance = new SpeechSynthesisUtterance(text);

                // Configure utterance
                utterance.lang = 'de-DE';
                utterance.rate = 1.0;
                utterance.pitch = 1.0;
                utterance.volume = 1.0;

                // Event listeners
                utterance.onstart = function(event) {{
                    console.log('Speech started');
                    document.getElementById('status').innerHTML = '🔊 Spreche...';
                }};

                utterance.onend = function(event) {{
                    console.log('Speech ended');
                    document.getElementById('status').innerHTML = '✅ Fertig';
                }};

                utterance.onerror = function(event) {{
                    console.error('Speech error:', event);
                    document.getElementById('status').innerHTML = '❌ Fehler: ' + event.error;
                }};

                // Cancel any ongoing speech
                window.speechSynthesis.cancel();

                // Start speaking
                window.speechSynthesis.speak(utterance);

            }} else {{
                console.error('Speech synthesis not available');
                document.getElementById('status').innerHTML = '❌ Sprachsynthese nicht verfügbar';
            }}
        }}
        </script>

        <div id="status" style="padding: 10px; background: #f0f0f0; border-radius: 5px; margin: 10px 0;">
            ⏳ Bereit zum Testen
        </div>
    </div>
    """

    components.html(tts_html, height=200)

    # Manual test button
    if st.button("🔊 Streamlit Test Button"):
        st.info("Klicke auf den 'Jetzt Abspielen' Button oben für den Test")


def test_audio_permissions():
    """Test audio permissions and browser capabilities."""
    st.header("🛡️ Audio Permissions Test")

    # JavaScript for audio context test
    audio_test_html = """
    <div style="padding: 20px; border: 2px solid #28a745; border-radius: 10px; margin: 10px 0;">
        <h3>🔍 Audio System Check</h3>

        <button onclick="checkAudio()" style="
            background: #28a745;
            color: white;
            padding: 15px 30px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            margin: 10px 0;
        ">
            🔍 Audio System Prüfen
        </button>

        <script>
        function checkAudio() {
            const results = document.getElementById('audioResults');
            results.innerHTML = '<p>🔍 Prüfe Audio System...</p>';

            // Check Web Audio API
            if (window.AudioContext || window.webkitAudioContext) {
                results.innerHTML += '<p>✅ Web Audio API verfügbar</p>';
            } else {
                results.innerHTML += '<p>❌ Web Audio API nicht verfügbar</p>';
            }

            // Check speech synthesis
            if ('speechSynthesis' in window) {
                results.innerHTML += '<p>✅ Speech Synthesis verfügbar</p>';

                // Get available voices
                const voices = window.speechSynthesis.getVoices();
                results.innerHTML += `<p>📢 ${voices.length} Stimmen verfügbar</p>`;

                // List German voices
                const germanVoices = voices.filter(voice =>
                    voice.lang.startsWith('de') || voice.name.includes('German')
                );

                if (germanVoices.length > 0) {
                    results.innerHTML += '<p>🇩🇪 Deutsche Stimmen verfügbar:</p><ul>';
                    germanVoices.forEach(voice => {
                        results.innerHTML += `<li>${voice.name} (${voice.lang})</li>`;
                    });
                    results.innerHTML += '</ul>';
                } else {
                    results.innerHTML += '<p>⚠️ Keine deutschen Stimmen gefunden</p>';
                }

            } else {
                results.innerHTML += '<p>❌ Speech Synthesis nicht verfügbar</p>';
            }

            // Check audio permissions
            if (navigator.permissions) {
                navigator.permissions.query({name: 'microphone'}).then(result => {
                    if (result.state === 'granted') {
                        results.innerHTML += '<p>✅ Mikrofon Berechtigung erteilt</p>';
                    } else {
                        results.innerHTML += '<p>⚠️ Mikrofon Berechtigung nicht erteilt (für TTS nicht benötigt)</p>';
                    }
                });
            }

            results.innerHTML += '<p>✅ Prüfung abgeschlossen</p>';
        }

        // Load voices when ready
        if ('speechSynthesis' in window) {
            window.speechSynthesis.onvoiceschanged = function() {
                console.log('Voices loaded:', window.speechSynthesis.getVoices().length);
            };
        }
        </script>

        <div id="audioResults" style="padding: 10px; background: #f8f9fa; border-radius: 5px; margin: 10px 0;">
            ⏳ Bereit zur Prüfung
        </div>
    </div>
    """

    components.html(audio_test_html, height=300)


def test_alternative_tts():
    """Test alternative TTS methods."""
    st.header("🔄 Alternative TTS Methoden")

    # Method 1: Direct HTML5 Audio
    st.subheader("📻 HTML5 Audio Test")

    # Create a simple beep sound using Web Audio API
    beep_html = """
    <div style="padding: 20px; border: 2px solid #ffc107; border-radius: 10px; margin: 10px 0;">
        <h3>🔊 Audio Test (Beep)</h3>

        <button onclick="playBeep()" style="
            background: #ffc107;
            color: black;
            padding: 15px 30px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            margin: 10px 0;
        ">
            🔊 Beep Abspielen
        </button>

        <script>
        function playBeep() {
            const audioContext = new (window.AudioContext || window.webkitAudioContext)();
            const oscillator = audioContext.createOscillator();
            const gainNode = audioContext.createGain();

            oscillator.connect(gainNode);
            gainNode.connect(audioContext.destination);

            oscillator.frequency.value = 440; // A4 note
            oscillator.type = 'sine';

            gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
            gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);

            oscillator.start(audioContext.currentTime);
            oscillator.stop(audioContext.currentTime + 0.5);

            document.getElementById('beepStatus').innerHTML = '✅ Beep gespielt';
        }
        </script>

        <div id="beepStatus" style="padding: 10px; background: #fff3cd; border-radius: 5px; margin: 10px 0;">
            ⏳ Bereit für Beep Test
        </div>
    </div>
    """

    components.html(beep_html, height=200)

    # Method 2: Try to install and test gTTS
    st.subheader("🌐 Google TTS Test")

    try:
        import base64
        import io

        from gtts import gTTS

        if st.button("🔊 Test Google TTS"):
            with st.spinner("Generiere Audio..."):
                tts = gTTS(text="Google TTS Test erfolgreich", lang="de")
                fp = io.BytesIO()
                tts.write_to_fp(fp)
                fp.seek(0)

                audio_data = base64.b64encode(fp.read()).decode()

                audio_html = f"""
                <audio controls autoplay style="width: 100%; margin: 10px 0;">
                    <source src="data:audio/mp3;base64,{audio_data}" type="audio/mpeg">
                    Ihr Browser unterstützt Audio nicht.
                </audio>
                """

                st.markdown(audio_html, unsafe_allow_html=True)
                st.success("✅ Google TTS Audio sollte spielen")

        st.success("✅ Google TTS verfügbar")

    except ImportError:
        st.error("❌ Google TTS nicht installiert")
        st.code("pip install gtts")

    # Method 3: Try offline TTS
    st.subheader("💻 Offline TTS Test")

    try:
        import pyttsx3

        if st.button("🔊 Test Offline TTS"):
            try:
                engine = pyttsx3.init()
                engine.say("Offline TTS Test erfolgreich")
                engine.runAndWait()
                st.success("✅ Offline TTS sollte spielen")
            except Exception as e:
                st.error(f"❌ Offline TTS Fehler: {e}")

        st.success("✅ Offline TTS verfügbar")

    except ImportError:
        st.error("❌ Offline TTS nicht installiert")
        st.code("pip install pyttsx3")


def troubleshooting_guide():
    """Show troubleshooting guide."""
    st.header("🛠️ Fehlerbehehung")

    with st.expander("🔧 Häufige Probleme und Lösungen", expanded=True):
        st.markdown(
            """
        ### **Problem: Kein Ton beim Klick auf 🔊**

        **Mögliche Ursachen:**
        1. **Browser blockiert Audio** - Erlaube Audio im Browser
        2. **Keine deutschen Stimmen** - Installiere deutsche Sprachpakete
        3. **JavaScript deaktiviert** - Aktiviere JavaScript im Browser
        4. **Audio-Berechtigungen** - Überprüfe System-Audio-Berechtigungen

        **Lösungen:**
        - **Chrome**: Einstellungen → Datenschutz und Sicherheit → Website-Einstellungen → Audio
        - **Firefox**: Einstellungen → Datenschutz & Sicherheit → Berechtigungen → Audio
        - **Safari**: Entwickler → Experimentelle Features → Web Speech API

        ### **Problem: TTS funktioniert aber keine Stimme**

        **Lösungen:**
        1. **Installiere gTTS**: `pip install gtts`
        2. **Installiere Offline TTS**: `pip install pyttsx3`
        3. **Verwende HuggingFace**: `pip install transformers torch soundfile`

        ### **Problem: Langsame oder unterbrochene Wiedergabe**

        **Lösungen:**
        - Reduziere die Textlänge
        - Überprüfe Internetverbindung (für Online-TTS)
        - Starte Browser neu
        """
        )


def main():
    """Main audio debug interface."""
    st.title("🔧 Audio Debug Tool")
    st.markdown("Diagnose und behebe TTS Wiedergabeprobleme")

    # Navigation
    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "🔊 Browser TTS",
            "🛡️ Audio Check",
            "🔄 Alternative Methoden",
            "🛠️ Fehlerbehehung",
        ]
    )

    with tab1:
        test_browser_tts()

    with tab2:
        test_audio_permissions()

    with tab3:
        test_alternative_tts()

    with tab4:
        troubleshooting_guide()

    # Quick fix suggestions
    st.markdown("---")
    st.header("⚡ Schnelle Lösungen")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📦 Installiere gTTS", type="primary"):
            st.code("pip install gtts")
            st.info("Führe diesen Befehl im Terminal aus")

    with col2:
        if st.button("📦 Installiere Offline TTS"):
            st.code("pip install pyttsx3")
            st.info("Führe diesen Befehl im Terminal aus")

    with col3:
        if st.button("🔄 Browser Neu Starten"):
            st.info("Starte deinen Browser neu und lade die Seite neu")


if __name__ == "__main__":
    main()
