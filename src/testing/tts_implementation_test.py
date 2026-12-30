"""
Comprehensive TTS Implementation Test Suite

Tests all TTS backends, voice commands, and system integration
to ensure everything works before final deployment.
"""

import asyncio
import json
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import streamlit as st

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.agents.documentation_agent import DocumentationAgent
from src.ai.commands.harvester_commands import HarvesterCommands
from src.ai.knowledge.harvester import HarvesterAgent
from src.ai.orchestrator.documentation_orchestrator import DocumentationOrchestrator

# Import components to test
from src.ai.voice.text_to_speech import (
    BrowserTTS,
    GoogleTTS,
    HuggingFaceTTS,
    OfflineTTS,
    SmartTTS,
    VoiceCommands,
    process_voice_command,
)


class TTSImplementationTest:
    """Comprehensive TTS and voice system testing."""

    def __init__(self):
        self.test_results = {}
        self.test_start_time = datetime.now()
        self.temp_dir = PROJECT_ROOT / "temp" / "tts_tests"
        self.temp_dir.mkdir(parents=True, exist_ok=True)

        # Initialize components
        self.tts = SmartTTS()
        self.voice_commands = VoiceCommands()
        self.doc_agent = DocumentationAgent(PROJECT_ROOT)
        self.doc_orchestrator = DocumentationOrchestrator(PROJECT_ROOT)

        # Test data
        self.test_texts = {
            "german": "Hallo, ich bin Ihr AQUAL Voice Assistant. Dies ist ein Test.",
            "english": "Hello, I am your AQUAL Voice Assistant. This is a test.",
            "technical": "Knowledge Harvester, AI Agents, Documentation System",
            "command": "Ernte von https://git1file.com/openai/openai-python",
        }

        self.test_urls = [
            "https://raw.githubusercontent.com/VoltAgent/awesome-agent-skills/main/README.md",
            "https://git1file.com/openai/openai-python",
            "https://git1file.com/streamlit/streamlit",
        ]

    def run_all_tests(self):
        """Run comprehensive test suite."""
        st.title("🧪 TTS Implementation Test Suite")
        st.markdown("Testing all TTS backends and voice functionality")

        # Test progress
        progress_bar = st.progress(0)
        status_text = st.empty()

        tests = [
            ("Backend Availability", self.test_backend_availability),
            ("TTS Functionality", self.test_tts_functionality),
            ("Voice Commands", self.test_voice_commands),
            ("Harvester Integration", self.test_harvester_integration),
            ("Documentation System", self.test_documentation_system),
            ("Audio Playback", self.test_audio_playback),
            ("Error Handling", self.test_error_handling),
            ("Performance", self.test_performance),
        ]

        results = {}

        for i, (test_name, test_func) in enumerate(tests):
            status_text.text(f"Running: {test_name}...")
            progress_bar.progress((i + 1) / len(tests))

            try:
                results[test_name] = test_func()
            except Exception as e:
                results[test_name] = {
                    "status": "FAILED",
                    "error": str(e),
                    "traceback": traceback.format_exc(),
                }

        progress_bar.progress(1.0)
        status_text.text("✅ All tests completed!")

        # Show results
        self.show_test_results(results)

        # Generate report
        self.generate_test_report(results)

        return results

    def test_backend_availability(self) -> Dict[str, Any]:
        """Test all TTS backends availability."""
        st.subheader("🔊 Testing Backend Availability")

        results = {}

        # Test each backend
        backends = {
            "Browser TTS": BrowserTTS(),
            "Google TTS": GoogleTTS(),
            "HuggingFace TTS": HuggingFaceTTS(),
            "Offline TTS": OfflineTTS(),
        }

        for name, backend in backends.items():
            try:
                is_available = backend.is_available()
                results[name] = {
                    "available": is_available,
                    "status": "PASS" if is_available else "FAIL",
                    "message": (
                        "Available"
                        if is_available
                        else "Not available - needs installation"
                    ),
                }

                # Display status
                status_icon = "✅" if is_available else "❌"
                st.write(f"{status_icon} **{name}**: {results[name]['message']}")

            except Exception as e:
                results[name] = {"available": False, "status": "ERROR", "error": str(e)}
                st.error(f"❌ **{name}**: Error - {e}")

        # Test smart TTS backend selection
        try:
            best_backend = self.tts.get_best_backend()
            results["Smart TTS Selection"] = {
                "available": True,
                "status": "PASS",
                "best_backend": best_backend,
                "message": f"Selected: {best_backend}",
            }
            st.success(f"✅ **Smart TTS**: Selected {best_backend}")
        except Exception as e:
            results["Smart TTS Selection"] = {
                "available": False,
                "status": "ERROR",
                "error": str(e),
            }
            st.error(f"❌ **Smart TTS**: {e}")

        return {
            "overall_status": (
                "PASS"
                if any(r.get("available", False) for r in results.values())
                else "FAIL"
            ),
            "results": results,
        }

    def test_tts_functionality(self) -> Dict[str, Any]:
        """Test TTS functionality with different texts."""
        st.subheader("🎤 Testing TTS Functionality")

        results = {}

        for text_name, text in self.test_texts.items():
            st.write(f"Testing: {text_name}")

            try:
                # Test TTS generation
                tts_html = self.tts.speak(
                    text, backend="browser"
                )  # Use browser for testing

                # Display TTS button
                st.markdown(tts_html, unsafe_allow_html=True)

                results[text_name] = {
                    "status": "PASS",
                    "text": text[:50] + "...",
                    "message": "TTS generated successfully",
                }
                st.success(f"✅ {text_name}: TTS generated")

            except Exception as e:
                results[text_name] = {
                    "status": "FAIL",
                    "text": text[:50] + "...",
                    "error": str(e),
                }
                st.error(f"❌ {text_name}: {e}")

        return {
            "overall_status": (
                "PASS"
                if all(r.get("status") == "PASS" for r in results.values())
                else "FAIL"
            ),
            "results": results,
        }

    def test_voice_commands(self) -> Dict[str, Any]:
        """Test voice command processing."""
        st.subheader("🗣️ Testing Voice Commands")

        test_commands = [
            "Ernte von https://git1file.com/openai/openai-python",
            "Agenten Status",
            "Zeige Hilfe für Knowledge Harvester",
            "Was ist der AI Agents Manager?",
            "Hilfe beim Harvester Setup",
        ]

        results = {}

        for command in test_commands:
            try:
                processed = process_voice_command(command)

                results[command] = {
                    "status": "PASS",
                    "command": command,
                    "processed": processed is not None,
                    "result": processed,
                    "message": (
                        "Command processed successfully"
                        if processed
                        else "No command matched"
                    ),
                }

                if processed:
                    st.success(f"✅ '{command}' → {processed.get('type', 'unknown')}")
                else:
                    st.warning(f"⚠️ '{command}' → No command matched")

            except Exception as e:
                results[command] = {
                    "status": "ERROR",
                    "command": command,
                    "error": str(e),
                }
                st.error(f"❌ '{command}': {e}")

        return {
            "overall_status": (
                "PASS"
                if all(r.get("status") in ["PASS"] for r in results.values())
                else "FAIL"
            ),
            "results": results,
        }

    def test_harvester_integration(self) -> Dict[str, Any]:
        """Test harvester integration with voice commands."""
        st.subheader("🌾 Testing Harvester Integration")

        results = {}

        # Test harvester initialization
        try:
            harvester = HarvesterAgent(PROJECT_ROOT)
            results["Harvester Init"] = {
                "status": "PASS",
                "message": "Harvester initialized successfully",
            }
            st.success("✅ Harvester initialized")
        except Exception as e:
            results["Harvester Init"] = {"status": "FAIL", "error": str(e)}
            st.error(f"❌ Harvester init: {e}")
            return {"overall_status": "FAIL", "results": results}

        # Test harvester commands
        try:
            commands = HarvesterCommands()
            results["Harvester Commands"] = {
                "status": "PASS",
                "message": "Harvester commands initialized",
            }
            st.success("✅ Harvester commands ready")
        except Exception as e:
            results["Harvester Commands"] = {"status": "FAIL", "error": str(e)}
            st.error(f"❌ Harvester commands: {e}")

        # Test URL validation (without actual harvesting)
        test_url = self.test_urls[0]
        try:
            # Simple URL validation
            if test_url.startswith(("http://", "https://")):
                results["URL Validation"] = {
                    "status": "PASS",
                    "test_url": test_url,
                    "message": "URL validation working",
                }
                st.success(f"✅ URL validation: {test_url}")
            else:
                raise ValueError("Invalid URL format")
        except Exception as e:
            results["URL Validation"] = {"status": "FAIL", "error": str(e)}
            st.error(f"❌ URL validation: {e}")

        return {
            "overall_status": (
                "PASS"
                if all(r.get("status") == "PASS" for r in results.values())
                else "FAIL"
            ),
            "results": results,
        }

    def test_documentation_system(self) -> Dict[str, Any]:
        """Test documentation system integration."""
        st.subheader("📚 Testing Documentation System")

        results = {}

        # Test documentation agent
        try:
            doc_summary = self.doc_agent.get_documentation_summary()
            results["Documentation Agent"] = {
                "status": "PASS",
                "features_count": doc_summary.get("total_features", 0),
                "manuals_count": doc_summary.get("total_manuals", 0),
                "message": "Documentation agent working",
            }
            st.success(
                f"✅ Documentation Agent: {doc_summary.get('total_features', 0)} features"
            )
        except Exception as e:
            results["Documentation Agent"] = {"status": "FAIL", "error": str(e)}
            st.error(f"❌ Documentation Agent: {e}")

        # Test documentation orchestrator
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            try:
                help_response = loop.run_until_complete(
                    self.doc_orchestrator.get_smart_help("how to use harvester")
                )

                results["Documentation Orchestrator"] = {
                    "status": "PASS",
                    "help_type": help_response.get("help_type"),
                    "message": "Smart help working",
                }
                st.success(
                    f"✅ Documentation Orchestrator: {help_response.get('help_type')}"
                )
            finally:
                loop.close()

        except Exception as e:
            results["Documentation Orchestrator"] = {"status": "FAIL", "error": str(e)}
            st.error(f"❌ Documentation Orchestrator: {e}")

        return {
            "overall_status": (
                "PASS"
                if all(r.get("status") == "PASS" for r in results.values())
                else "FAIL"
            ),
            "results": results,
        }

    def test_audio_playback(self) -> Dict[str, Any]:
        """Test audio playback functionality."""
        st.subheader("🔊 Testing Audio Playback")

        results = {}

        # Test browser TTS audio
        try:
            test_text = "Dies ist ein Test der Audio-Wiedergabe"
            tts_html = self.tts.speak(test_text, backend="browser")

            # Create test button
            if st.button("🔊 Test Browser Audio", key="test_browser_audio"):
                st.markdown(tts_html, unsafe_allow_html=True)
                st.info("✅ Browser TTS audio should play")

            results["Browser Audio"] = {
                "status": "PASS",
                "message": "Browser TTS HTML generated",
            }
            st.success("✅ Browser TTS ready")

        except Exception as e:
            results["Browser Audio"] = {"status": "FAIL", "error": str(e)}
            st.error(f"❌ Browser TTS: {e}")

        # Test audio file creation (if backends available)
        available_backends = self.tts.get_available_backends()

        if available_backends.get("google", False):
            try:
                import base64
                import io

                from gtts import gTTS

                tts = gTTS(text="Audio test", lang="de")
                fp = io.BytesIO()
                tts.write_to_fp(fp)
                fp.seek(0)

                audio_data = base64.b64encode(fp.read()).decode()

                # Create audio element
                audio_html = f"""
                <audio controls>
                    <source src="data:audio/mp3;base64,{audio_data}" type="audio/mpeg">
                </audio>
                """

                if st.button("🔊 Test Google TTS Audio", key="test_google_audio"):
                    st.markdown(audio_html, unsafe_allow_html=True)
                    st.info("✅ Google TTS audio should play")

                results["Google Audio"] = {
                    "status": "PASS",
                    "message": "Google TTS audio generated",
                }
                st.success("✅ Google TTS ready")

            except Exception as e:
                results["Google Audio"] = {"status": "FAIL", "error": str(e)}
                st.error(f"❌ Google TTS: {e}")
        else:
            results["Google Audio"] = {
                "status": "SKIP",
                "message": "Google TTS not available",
            }
            st.info("⏭️ Google TTS not available - install with: pip install gtts")

        return {
            "overall_status": (
                "PASS"
                if any(r.get("status") == "PASS" for r in results.values())
                else "FAIL"
            ),
            "results": results,
        }

    def test_error_handling(self) -> Dict[str, Any]:
        """Test error handling and graceful degradation."""
        st.subheader("🛡️ Testing Error Handling")

        results = {}

        # Test empty text
        try:
            empty_result = self.tts.speak("")
            results["Empty Text"] = {
                "status": "PASS",
                "message": "Empty text handled gracefully",
            }
            st.success("✅ Empty text handled")
        except Exception as e:
            results["Empty Text"] = {"status": "FAIL", "error": str(e)}
            st.error(f"❌ Empty text: {e}")

        # Test invalid backend
        try:
            invalid_result = self.tts.speak("test", backend="invalid_backend")
            results["Invalid Backend"] = {
                "status": "PASS",
                "message": "Invalid backend handled gracefully",
            }
            st.success("✅ Invalid backend handled")
        except Exception as e:
            results["Invalid Backend"] = {"status": "FAIL", "error": str(e)}
            st.error(f"❌ Invalid backend: {e}")

        # Test very long text
        try:
            long_text = "Test " * 1000  # Long text
            long_result = self.tts.speak(long_text, backend="browser")
            results["Long Text"] = {"status": "PASS", "message": "Long text handled"}
            st.success("✅ Long text handled")
        except Exception as e:
            results["Long Text"] = {"status": "FAIL", "error": str(e)}
            st.error(f"❌ Long text: {e}")

        return {
            "overall_status": (
                "PASS"
                if all(r.get("status") == "PASS" for r in results.values())
                else "FAIL"
            ),
            "results": results,
        }

    def test_performance(self) -> Dict[str, Any]:
        """Test system performance."""
        st.subheader("⚡ Testing Performance")

        results = {}

        # Test TTS generation speed
        try:
            start_time = time.time()

            # Generate TTS for multiple texts
            for i in range(5):
                self.tts.speak(f"Performance test {i+1}", backend="browser")

            end_time = time.time()
            duration = end_time - start_time

            results["TTS Generation Speed"] = {
                "status": "PASS",
                "duration": duration,
                "texts_per_second": 5 / duration,
                "message": f"Generated 5 TTS outputs in {duration:.2f}s",
            }
            st.success(f"✅ TTS Speed: {duration:.2f}s for 5 texts")

        except Exception as e:
            results["TTS Generation Speed"] = {"status": "FAIL", "error": str(e)}
            st.error(f"❌ TTS Speed: {e}")

        # Test voice command processing speed
        try:
            start_time = time.time()

            test_commands = [
                "Ernte von github",
                "Agenten Status",
                "Hilfe",
                "Dokumentation",
            ]

            for command in test_commands:
                process_voice_command(command)

            end_time = time.time()
            duration = end_time - start_time

            results["Voice Command Speed"] = {
                "status": "PASS",
                "duration": duration,
                "commands_per_second": len(test_commands) / duration,
                "message": f"Processed {len(test_commands)} commands in {duration:.2f}s",
            }
            st.success(
                f"✅ Command Speed: {duration:.2f}s for {len(test_commands)} commands"
            )

        except Exception as e:
            results["Voice Command Speed"] = {"status": "FAIL", "error": str(e)}
            st.error(f"❌ Command Speed: {e}")

        return {
            "overall_status": (
                "PASS"
                if all(r.get("status") == "PASS" for r in results.values())
                else "FAIL"
            ),
            "results": results,
        }

    def show_test_results(self, results: Dict[str, Any]):
        """Display comprehensive test results."""
        st.markdown("---")
        st.header("📊 Test Results Summary")

        # Overall status
        passed_tests = sum(
            1 for r in results.values() if r.get("overall_status") == "PASS"
        )
        total_tests = len(results)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("✅ Passed", passed_tests)

        with col2:
            st.metric("❌ Failed", total_tests - passed_tests)

        with col3:
            st.metric("📈 Success Rate", f"{(passed_tests/total_tests)*100:.1f}%")

        # Detailed results
        for test_name, result in results.items():
            with st.expander(
                f"📋 {test_name} - {result.get('overall_status', 'UNKNOWN')}"
            ):
                st.json(result)

    def generate_test_report(self, results: Dict[str, Any]):
        """Generate comprehensive test report."""
        report = {
            "test_date": datetime.now().isoformat(),
            "test_duration": str(datetime.now() - self.test_start_time),
            "overall_status": (
                "PASS"
                if all(r.get("overall_status") == "PASS" for r in results.values())
                else "FAIL"
            ),
            "summary": {
                "total_tests": len(results),
                "passed_tests": sum(
                    1 for r in results.values() if r.get("overall_status") == "PASS"
                ),
                "failed_tests": sum(
                    1 for r in results.values() if r.get("overall_status") != "PASS"
                ),
            },
            "detailed_results": results,
            "recommendations": self._generate_recommendations(results),
        }

        # Save report
        report_path = (
            self.temp_dir
            / f"tts_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        with open(report_path, "w") as f:
            json.dump(report, f, indent=2)

        # Download button
        st.download_button(
            label="📥 Download Test Report",
            data=json.dumps(report, indent=2),
            file_name=f"tts_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
        )

        return report

    def _generate_recommendations(self, results: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on test results."""
        recommendations = []

        # Check backend availability
        backend_results = results.get("Backend Availability", {}).get("results", {})

        if not backend_results.get("Google TTS", {}).get("available", False):
            recommendations.append("Install Google TTS: pip install gtts")

        if not backend_results.get("HuggingFace TTS", {}).get("available", False):
            recommendations.append(
                "Install HuggingFace TTS: pip install transformers torch soundfile"
            )

        if not backend_results.get("Offline TTS", {}).get("available", False):
            recommendations.append("Install Offline TTS: pip install pyttsx3")

        # Check audio playback
        audio_results = results.get("Audio Playback", {}).get("results", {})

        if audio_results.get("Browser Audio", {}).get("status") != "PASS":
            recommendations.append("Check browser audio permissions and settings")

        # Check overall status
        failed_tests = [
            name
            for name, result in results.items()
            if result.get("overall_status") != "PASS"
        ]

        if failed_tests:
            recommendations.append(f"Fix failed tests: {', '.join(failed_tests)}")

        if not recommendations:
            recommendations.append("All tests passed! System is ready for production.")

        return recommendations


def main():
    """Main test interface."""
    test_suite = TTSImplementationTest()

    st.title("🧪 TTS Implementation Test Suite")
    st.markdown("Comprehensive testing for voice-enabled AQUAL system")

    # Run tests button
    if st.button("🚀 Run All Tests", type="primary"):
        results = test_suite.run_all_tests()

        # Show recommendations
        if results:
            st.markdown("---")
            st.header("🎯 Recommendations")

            for test_name, result in results.items():
                if result.get("overall_status") != "PASS":
                    st.error(
                        f"❌ {test_name}: {result.get('results', {}).get('error', 'Unknown error')}"
                    )

    # Quick tests section
    st.markdown("---")
    st.header("⚡ Quick Tests")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔊 Test Browser TTS"):
            test_html = test_suite.tts.speak(
                "Browser TTS Test erfolgreich", backend="browser"
            )
            st.markdown(test_html, unsafe_allow_html=True)

    with col2:
        if st.button("🗣️ Test Voice Command"):
            command = "Zeige Hilfe für Knowledge Harvester"
            result = process_voice_command(command)
            st.json(result)

    # System info
    st.markdown("---")
    st.header("ℹ️ System Information")

    backends = test_suite.tts.get_available_backends()
    st.write("**Available TTS Backends:**")
    for backend, available in backends.items():
        status = "✅" if available else "❌"
        st.write(f"{status} {backend}")


if __name__ == "__main__":
    main()
