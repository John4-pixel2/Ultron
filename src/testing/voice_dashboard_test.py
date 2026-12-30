"""
Voice Dashboard Test - Quick verification of voice functionality

Tests the voice dashboard with sample commands and responses.
"""

import sys
from pathlib import Path

import streamlit as st

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


def test_voice_dashboard():
    """Test voice dashboard functionality."""
    st.title("🧪 Voice Dashboard Test")
    st.markdown("Quick test of voice dashboard functionality")

    # Test commands
    test_commands = [
        {
            "command": "Hallo, kannst Du mich verstehen?",
            "expected_type": "help",
            "description": "Basic greeting test",
        },
        {
            "command": "Ernte von https://git1file.com/openai/openai-python",
            "expected_type": "harvest_url",
            "description": "Harvest command test",
        },
        {
            "command": "Agenten Status",
            "expected_type": "agents_status",
            "description": "Status command test",
        },
        {
            "command": "Zeige Hilfe für Knowledge Harvester",
            "expected_type": "help",
            "description": "Help command test",
        },
        {
            "command": "Was ist der AI Agents Manager?",
            "expected_type": "help",
            "description": "Question test",
        },
    ]

    st.header("🎤 Test Commands")

    for i, test in enumerate(test_commands):
        with st.expander(f"Test {i+1}: {test['description']}", expanded=i == 0):
            st.write(f"**Command:** {test['command']}")
            st.write(f"**Expected Type:** {test['expected_type']}")

            # Test button
            if st.button(f"🎤 Test Command {i+1}", key=f"test_{i}"):
                # Import and test
                try:
                    from src.ai.voice.text_to_speech import process_voice_command
                    from src.dashboard.voice_dashboard import VoiceDashboard

                    # Process command
                    command = process_voice_command(test["command"])

                    st.write("**Command Processing Result:**")
                    if command:
                        st.json(command)
                        st.success(f"✅ Command recognized: {command.get('type')}")

                        # Test response generation
                        dashboard = VoiceDashboard()
                        response = dashboard._handle_voice_command(command)
                        st.write("**Generated Response:**")
                        st.info(response)

                        # Test TTS
                        from src.ai.voice.text_to_speech import add_speech_button

                        add_speech_button(response, key=f"test_tts_{i}")

                    else:
                        st.warning("⚠️ No specific command matched, using general help")

                        # Test general help
                        dashboard = VoiceDashboard()
                        loop = __import__("asyncio").new_event_loop()
                        __import__("asyncio").set_event_loop(loop)

                        try:
                            help_response = loop.run_until_complete(
                                dashboard.doc_orchestrator.get_smart_help(
                                    test["command"]
                                )
                            )
                            response = help_response.get("response", "No response")
                            st.write("**Help Response:**")
                            st.info(response)

                            # Test TTS
                            from src.ai.voice.text_to_speech import add_speech_button

                            add_speech_button(response, key=f"test_help_tts_{i}")
                        finally:
                            loop.close()

                except Exception as e:
                    st.error(f"❌ Test failed: {e}")
                    st.code(str(e))

    # Test TTS directly
    st.header("🔊 Direct TTS Test")

    test_texts = [
        "Hallo, dies ist ein Test der Sprachausgabe",
        "Knowledge Harvester ist bereit",
        "AI Agents System ist online",
        "Voice Dashboard funktioniert",
    ]

    for i, text in enumerate(test_texts):
        col1, col2 = st.columns([3, 1])

        with col1:
            st.write(f"**Text {i+1}:** {text}")

        with col2:
            if st.button(f"🔊 Play {i+1}", key=f"direct_tts_{i}"):
                try:
                    from src.ai.voice.text_to_speech import add_speech_button

                    add_speech_button(text, key=f"direct_{i}")
                    st.success("✅ TTS button created")
                except Exception as e:
                    st.error(f"❌ TTS Error: {e}")

    # System status
    st.header("📊 System Status")

    try:
        from src.ai.voice.text_to_speech import SmartTTS

        tts = SmartTTS()

        backends = tts.get_available_backends()
        best_backend = tts.get_best_backend()

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("🔊 Available Backends", sum(backends.values()))

        with col2:
            st.metric("🎯 Best Backend", best_backend)

        with col3:
            available_count = sum(backends.values())
            total_count = len(backends)
            st.metric("📈 Coverage", f"{available_count}/{total_count}")

        st.write("**Backend Details:**")
        for backend, available in backends.items():
            status = "✅" if available else "❌"
            st.write(f"{status} {backend}")

    except Exception as e:
        st.error(f"❌ TTS System Error: {e}")

    # Instructions
    st.header("📋 Test Instructions")

    with st.expander("🧪 How to Test", expanded=True):
        st.markdown(
            """
        ### **Step 1: Test Command Processing**
        1. Click "🎤 Test Command" buttons
        2. Check if commands are recognized correctly
        3. Verify responses are generated

        ### **Step 2: Test TTS Audio**
        1. Click "🔊 Play" buttons for direct TTS
        2. Click TTS buttons in command results
        3. Verify audio plays correctly

        ### **Step 3: Check System Status**
        1. Review backend availability
        2. Note which backends are missing
        3. Install missing backends if needed

        ### **Step 4: Test Voice Dashboard**
        1. Visit http://localhost:8504
        2. Try the same commands
        3. Verify history tracking works
        """
        )

    # Installation help
    st.header("📦 Installation Help")

    with st.expander("🔧 Install Missing Backends"):
        st.markdown(
            """
        ### **For Google TTS (Recommended)**
        ```bash
        pip install gtts
        ```

        ### **For Offline TTS**
        ```bash
        pip install pyttsx3
        ```

        ### **For Best Quality TTS**
        ```bash
        pip install transformers torch soundfile
        ```

        ### **Browser TTS (Always Available)**
        - No installation needed
        - Works in all modern browsers
        - Requires user interaction
        """
        )


def main():
    """Main test interface."""
    test_voice_dashboard()


if __name__ == "__main__":
    main()
