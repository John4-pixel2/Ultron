from __future__ import annotations

import asyncio
import json
import shutil
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

OPERATOR_DIR = Path(__file__).resolve().parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

import main  # noqa: E402
import actions.file_processor as fp  # noqa: E402
from core import vision  # noqa: E402
from core.action_loader import discover_actions  # noqa: E402


class VisionAnalyzeTests(unittest.TestCase):
    def setUp(self):
        vision._CACHE.clear()
        self.tmp = Path(tempfile.mkdtemp(prefix="ultron_vision_"))
        self.image = self.tmp / "screen.png"
        from PIL import Image, ImageDraw

        img = Image.new("RGB", (320, 200), (255, 255, 255))
        draw = ImageDraw.Draw(img)
        draw.rectangle([20, 20, 300, 180], fill=(200, 30, 30))
        img.save(self.image)

    def tearDown(self):
        vision._CACHE.clear()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_describe_formats_vision_facts_metadata_and_colors(self):
        facts = {
            "texts": ["Master School", "Good afternoon"],
            "labels": [("screenshot", 0.93), ("document", 0.8)],
            "faces": 1,
        }
        with mock.patch.object(vision, "_apple_vision", return_value=facts):
            out = vision.analyze_image(self.image, action="describe")
        self.assertIn("Bild: screen.png", out)
        self.assertIn("320×200 px", out)
        self.assertIn("PNG", out)
        self.assertIn("Klassifikation: screenshot (0.93), document (0.80)", out)
        self.assertIn("Erkannte Gesichter: 1", out)
        self.assertIn("Dominante Farben:", out)
        self.assertIn("Master School", out)
        self.assertIn("Good afternoon", out)

    def test_ocr_action_returns_only_text_with_tesseract_fallback(self):
        empty = {"texts": [], "labels": [], "faces": 0}
        with mock.patch.object(vision, "_apple_vision", return_value=empty), \
                mock.patch.object(vision, "_tesseract_ocr", return_value="Fallback Text"):
            self.assertEqual(vision.analyze_image(self.image, action="ocr"), "Fallback Text")

        vision._CACHE.clear()
        with mock.patch.object(vision, "_apple_vision", return_value={
            "texts": ["Zeile 1", "Zeile 2"], "labels": [("document", 0.9)], "faces": 0,
        }):
            self.assertEqual(vision.analyze_image(self.image, action="ocr"), "Zeile 1\nZeile 2")

    def test_no_local_engine_still_reports_metadata_and_note(self):
        with mock.patch.object(vision, "_apple_vision", return_value=None), \
                mock.patch.object(vision, "_tesseract_ocr", return_value=""):
            out = vision.analyze_image(self.image, action="describe")
        self.assertIn("Bild: screen.png", out)
        self.assertIn("Keine lokale Bilderkennung verfügbar", out)
        self.assertIn("Erkannter Text (OCR): keiner", out)

    def test_missing_file_errors(self):
        out = vision.analyze_image(self.tmp / "nope.png")
        self.assertTrue(out.startswith("Bildanalyse fehlgeschlagen"))
        self.assertIn("nicht gefunden", out)

    def test_unreadable_file_reports_os_error_instead_of_missing_engine(self):
        with mock.patch("builtins.open", side_effect=OSError(81, "Need authenticator")):
            out = vision.analyze_image(self.image, action="describe")
        self.assertTrue(out.startswith("Bildanalyse fehlgeschlagen: Datei nicht lesbar"))
        self.assertIn("Need authenticator", out)
        self.assertNotIn("Keine lokale Bilderkennung", out)

    def test_describe_includes_color_style_and_single_column_layout(self):
        blocks = [
            {"text": "Kopfzeile", "x": 0.05, "y": 0.03, "w": 0.4, "h": 0.03},
            {"text": "Willkommen", "x": 0.05, "y": 0.15, "w": 0.85, "h": 0.04},
            {"text": "Senden", "x": 0.05, "y": 0.88, "w": 0.2, "h": 0.04},
        ]
        facts = {
            "texts": [b["text"] for b in blocks],
            "blocks": blocks,
            "labels": [("screenshot", 0.9)],
            "faces": 0,
        }
        with mock.patch.object(vision, "_apple_vision", return_value=facts):
            out = vision.analyze_image(self.image, action="describe")
        self.assertIn("Farbstil: hell", out)
        self.assertIn("Akzentfarben:", out)
        self.assertIn("Layout: Querformat, einspaltig, Text linksbündig", out)
        self.assertIn("Textbereiche:", out)
        self.assertIn("Erkannter Text (OCR):", out)

    def test_style_action_reports_design_facts_without_ocr(self):
        blocks = [
            {"text": "Titel", "x": 0.05, "y": 0.05, "w": 0.4, "h": 0.04},
            {"text": "Fliesstext", "x": 0.05, "y": 0.2, "w": 0.8, "h": 0.04},
        ]
        facts = {"texts": ["Titel", "Fliesstext"], "blocks": blocks,
                 "labels": [("screenshot", 0.9)], "faces": 0}
        with mock.patch.object(vision, "_apple_vision", return_value=facts):
            out = vision.analyze_image(self.image, action="style")
        self.assertIn("Dominante Farben:", out)
        self.assertIn("Farbstil:", out)
        self.assertIn("Akzentfarben:", out)
        self.assertIn("Layout:", out)
        self.assertNotIn("Erkannter Text (OCR)", out)

    def test_layout_detects_two_columns(self):
        blocks = [
            {"text": "Grosse Ueberschrift ueber die ganze Seite", "x": 0.05, "y": 0.04, "w": 0.9, "h": 0.05},
            {"text": "Linke Spalte 1", "x": 0.05, "y": 0.20, "w": 0.4, "h": 0.05},
            {"text": "Linke Spalte 2", "x": 0.05, "y": 0.35, "w": 0.4, "h": 0.05},
            {"text": "Rechte Spalte 1", "x": 0.55, "y": 0.20, "w": 0.4, "h": 0.05},
            {"text": "Rechte Spalte 2", "x": 0.55, "y": 0.35, "w": 0.4, "h": 0.05},
        ]
        layout = vision._layout_facts(blocks, 1200, 1600)
        self.assertEqual(layout["columns"], 2)
        self.assertEqual(layout["columns_label"], "mehrspaltig")

        single = [
            {"text": "Kopf", "x": 0.05, "y": 0.04, "w": 0.4, "h": 0.03},
            {"text": "Zeile 1", "x": 0.05, "y": 0.15, "w": 0.85, "h": 0.04},
            {"text": "Zeile 2", "x": 0.05, "y": 0.25, "w": 0.8, "h": 0.04},
            {"text": "Zeile 3", "x": 0.05, "y": 0.35, "w": 0.8, "h": 0.04},
        ]
        self.assertEqual(vision._layout_facts(single, 1200, 1600)["columns"], 1)

    def test_accent_colors_extracted_from_vivid_pixels(self):
        accents = vision._accent_colors([(200, 30, 30)] * 40 + [(240, 240, 240)] * 60)
        self.assertTrue(accents)
        self.assertIn("rot", accents[0]["name"])
        self.assertEqual(vision._accent_colors([(240, 240, 240)] * 100), [])


class FileProcessorImageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ultron_fp_"))
        self.image = self.tmp / "pic.png"
        from PIL import Image

        Image.new("RGB", (64, 64), (10, 120, 200)).save(self.image)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_image_describe_uses_local_vision(self):
        with mock.patch("core.vision.analyze_image", return_value="Bild: pic.png ...") as ana:
            out = fp._process_image(self.image, "describe", {"instruction": "Was ist das?"})
        self.assertEqual(out, "Bild: pic.png ...")
        ana.assert_called_once_with(self.image, action="describe", instruction="Was ist das?")

    def test_image_ocr_uses_local_vision_action(self):
        with mock.patch("core.vision.analyze_image", return_value="HALLO") as ana:
            out = fp._process_image(self.image, "ocr", {})
        self.assertEqual(out, "HALLO")
        ana.assert_called_once_with(self.image, action="ocr", instruction="")

    def test_image_style_uses_local_vision_action(self):
        with mock.patch("core.vision.analyze_image", return_value="Farbstil: dunkel") as ana:
            out = fp._process_image(self.image, "style", {})
        self.assertEqual(out, "Farbstil: dunkel")
        ana.assert_called_once_with(self.image, action="style", instruction="")

    def test_image_fallback_without_gemini_key_is_explicit(self):
        with mock.patch("core.vision.analyze_image",
                        return_value="Bildanalyse fehlgeschlagen: kein Engine"), \
                mock.patch.object(fp.gemini, "api_key", return_value=""):
            out = fp._process_image(self.image, "describe", {})
        self.assertIn("Bildanalyse nicht verfügbar", out)
        self.assertIn("kein Gemini-Key", out)


class UploadAndImageRoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        registry = discover_actions(
            OPERATOR_DIR / "actions",
            reserved_names={t["name"] for t in main.TOOL_DECLARATIONS},
            logger=lambda *_: None,
        )
        cls.decls = list(main.TOOL_DECLARATIONS) + registry.get_tool_declarations()

    def _selected(self, text: str) -> list[str]:
        return [d["name"] for d in main._select_tool_declarations(text, self.decls)]

    def test_upload_event_ack_is_deterministic_and_type_aware(self):
        tag = (
            "[FILE_UPLOADED] path=/Users/x/PythonProject10/url_test.png | "
            "name=url_test.png | type=png | size=119.3 KB | Briefly tell the user..."
        )
        self.assertTrue(main._is_file_upload_event(tag))
        self.assertTrue(main._is_project_question(tag))
        info = main._parse_file_upload_event(tag)
        self.assertEqual(info["name"], "url_test.png")
        self.assertEqual(info["type"], "png")
        ack = main._format_file_upload_ack(tag)
        self.assertIn("Bild 'url_test.png' (119.3 KB) ist geladen", ack)
        self.assertIn("darauf zu sehen", ack)

        pdf = "[FILE_UPLOADED] path=/tmp/a.pdf | name=a.pdf | type=pdf | size=12 KB"
        self.assertIn("Datei 'a.pdf' (12 KB) ist geladen", main._format_file_upload_ack(pdf))
        self.assertFalse(main._is_file_upload_event("Was ist auf dem Bild?"))

    def test_image_question_routing_selects_file_processor(self):
        for text in (
            "kannst du sehen was auf dem Bild zu sehen ist",
            "Was ist auf dem Bild?",
            "Beschreib das Bild",
            "Lies den Text im Screenshot",
            "Welche Farben und welches Design hat das Bild?",
        ):
            self.assertIn("file_processor", self._selected(text), text)
        self.assertNotIn("file_processor", self._selected("Hello Ultron can you hear me?"))

    def test_image_path_and_question_helpers(self):
        self.assertEqual(main._image_path_or_none("/tmp/a.png"), "/tmp/a.png")
        self.assertEqual(main._image_path_or_none("/tmp/a.JPG"), "/tmp/a.JPG")
        self.assertIsNone(main._image_path_or_none("/tmp/a.pdf"))
        self.assertIsNone(main._image_path_or_none(None))
        self.assertTrue(main._mentions_image_question("Was ist auf dem Bild zu sehen?"))
        self.assertTrue(main._mentions_image_question("Welche Farben hat das Design?"))
        self.assertFalse(main._mentions_image_question("Stelle einen Timer auf 5 Minuten"))

    def test_prompt_briefing_and_loop_wire_file_processor(self):
        prompt = (OPERATOR_DIR / "core" / "prompt.txt").read_text(encoding="utf-8")
        briefing = (OPERATOR_DIR / "core" / "project_briefing.md").read_text(encoding="utf-8")
        self.assertIn("Hochgeladenes Bild/Datei", prompt)
        self.assertIn("file_processor", briefing)
        self.assertIn("file_processor", main._LOOP_FOLLOWUP_TOOLS)
        self.assertLessEqual(len(briefing.strip()), 1500)

    def test_screen_question_routes_to_screen_process_without_file_processor(self):
        for text in (
            "Ultron kannst du den Bildschirm erkennen",
            "Was siehst du auf dem Bildschirm?",
            "Was ist auf dem Bildschirm zu sehen?",
            "Schau mal auf den Monitor",
            "Ultron can you recognize my screen?",
        ):
            selected = self._selected(text)
            self.assertIn("screen_process", selected, text)
            self.assertNotIn("file_processor", selected, text)

    def test_external_url_routes_to_browser_and_web_not_project_kb(self):
        url = "https://github.com/makecindy/cindy"
        selected = self._selected(url)
        self.assertIn("browser_control", selected)
        self.assertIn("web_search", selected)
        self.assertTrue(main._is_external_url_request(url))
        self.assertFalse(main._is_project_question(url))
        self.assertFalse(main._is_external_url_request(
            "Prüfe https://github.com/John4-pixel2/master-sommelier-hybrid für unser Projekt"))

    def test_prompt_and_briefing_wire_screen_process(self):
        prompt = (OPERATOR_DIR / "core" / "prompt.txt").read_text(encoding="utf-8")
        briefing = (OPERATOR_DIR / "core" / "project_briefing.md").read_text(encoding="utf-8")
        self.assertIn("screen_process", prompt)
        self.assertIn("kein Dateipfad", prompt)
        self.assertIn("screen_process", briefing)
        self.assertIn("kein Dateipfad", briefing)
        self.assertIn("fremdes Repo", briefing)
        self.assertIn("browser_control", briefing)
        self.assertIn("fake progress filler", prompt)
        self.assertIn("Garbled/mistranscribed input", prompt)


class UnifiedHandlerVisionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ultron_vision_flow_"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _live(self, current_file=None):
        live = object.__new__(main.JarvisLive)
        live.ui = mock.Mock()
        live.ui.muted = False
        live.ui.current_file = current_file
        live._dashboard = None
        live._asst_name = "Ultron"
        live._dialogue_history = []
        live._timer_flow = None
        live._interrupt_epoch = 0
        live._speaking_lock = mock.Mock()
        live._action_registry = mock.Mock()
        live._plugin_registry = mock.Mock()
        live.session = None

        async def _noop_tts(text, on_level=None, timeout=None):
            return None

        live._play_tts = _noop_tts
        live.set_speaking = lambda *a, **k: None
        return live

    def test_upload_event_ack_skips_sommelier_and_llm(self):
        live = self._live()
        tag = (
            "[FILE_UPLOADED] path=/Users/x/PythonProject10/url_test.png | "
            "name=url_test.png | type=png | size=119.3 KB | Briefly tell the user..."
        )
        with mock.patch.object(main.JarvisLive, "_execute_tool_sync") as exec_tool, \
                mock.patch("core.llm_client.call_unified") as llm:
            asyncio.run(live._handle_unified_text_command(tag, source="hud"))
        exec_tool.assert_not_called()
        llm.assert_not_called()
        logged = [c.args[0] for c in live.ui.write_log.call_args_list]
        self.assertTrue(any("Bild 'url_test.png' (119.3 KB) ist geladen" in line for line in logged))
        self.assertFalse(any("Master Sommelier" in line for line in logged))
        self.assertEqual(live._dialogue_history[-1]["role"], "assistant")

    def test_image_question_injects_local_vision_facts_into_system_prompt(self):
        image = self.tmp / "screen.png"
        image.write_bytes(b"png")
        live = self._live(current_file=str(image))
        facts = (
            "Bild: screen.png (64×64 px, PNG, 1 KB)\n"
            "Klassifikation: screenshot (0.91)\n"
            "Erkannter Text (OCR): Hallo Welt"
        )
        with mock.patch.object(main.JarvisLive, "_build_full_system_prompt",
                               return_value=("SYSTEM PROMPT", [])), \
                mock.patch.object(main.JarvisLive, "_get_pre_action_acknowledgment",
                                  return_value="Ich schaue mir das Bild an, Boss."), \
                mock.patch("core.vision.analyze_image", return_value=facts) as ana, \
                mock.patch("core.llm_client.call_unified",
                           return_value={"content": "Auf dem Bild steht Hallo Welt, Boss.", "tool_calls": []}) as llm, \
                mock.patch("memory.config_manager.get_ai_provider", return_value="openrouter"), \
                mock.patch("memory.config_manager.get_ai_model", return_value="test-model"), \
                mock.patch("memory.config_manager.get_user_name", return_value="Johannes"):
            asyncio.run(live._handle_unified_text_command(
                "kannst du sehen was auf dem Bild zu sehen ist", source="hud"))
        ana.assert_called_once_with(str(image), action="describe",
                                    instruction="kannst du sehen was auf dem Bild zu sehen ist")
        self.assertEqual(llm.call_count, 1)
        system = llm.call_args.kwargs["system"]
        self.assertIn("[HOCHGELADENES BILD — LOKALE BILDANALYSE (FAKTEN)]", system)
        self.assertIn("Erkannter Text (OCR): Hallo Welt", system)
        logged = [c.args[0] for c in live.ui.write_log.call_args_list]
        self.assertIn("Ultron: Auf dem Bild steht Hallo Welt, Boss.", logged)

    def test_model_basename_for_file_processor_resolves_to_uploaded_path(self):
        current = "/Users/x/Desktop/screenshot.png"
        live = self._live(current_file=current)
        resolved = live._resolve_current_upload_arg(
            {"action": "describe", "file_path": "screenshot.png"}
        )
        self.assertEqual(resolved["file_path"], current)
        empty = live._resolve_current_upload_arg({"action": "describe"})
        self.assertEqual(empty["file_path"], current)
        other = live._resolve_current_upload_arg(
            {"action": "describe", "file_path": "other.png"}
        )
        self.assertEqual(other["file_path"], "other.png")

    def test_image_question_reuses_vision_facts_without_file_processor_roundtrip(self):
        image = self.tmp / "screen.png"
        image.write_bytes(b"png")
        live = self._live(current_file=str(image))
        facts = "Bild: screen.png (64×64 px, PNG, 1 KB)\nErkannter Text (OCR): Hallo Welt"
        responses = [
            {"content": "Einen Moment, Boss.", "tool_calls": [{
                "function": {"name": "file_processor",
                             "arguments": json.dumps({"action": "describe",
                                                      "file_path": "screen.png"})},
            }]},
            {"content": "Auf dem Screenshot steht Hallo Welt, Boss.", "tool_calls": []},
        ]
        with mock.patch.object(main.JarvisLive, "_build_full_system_prompt",
                               return_value=("SYSTEM PROMPT", [{"name": "file_processor", "description": "x"}])), \
                mock.patch.object(main.JarvisLive, "_ensure_loop_tools",
                                  side_effect=lambda decls: list(decls)), \
                mock.patch.object(main.JarvisLive, "_get_pre_action_acknowledgment",
                                  return_value="Einen Moment, Boss."), \
                mock.patch.object(main.JarvisLive, "_execute_tool_sync",
                                  side_effect=AssertionError("file_processor should not run")) as exec_tool, \
                mock.patch("core.vision.analyze_image", return_value=facts), \
                mock.patch("core.llm_client.call_unified", side_effect=responses) as llm, \
                mock.patch("memory.config_manager.get_ai_provider", return_value="openrouter"), \
                mock.patch("memory.config_manager.get_ai_model", return_value="test-model"), \
                mock.patch("memory.config_manager.get_user_name", return_value="Johannes"):
            asyncio.run(live._handle_unified_text_command(
                "kannst du sehen was auf dem Bild zu sehen ist", source="hud"))
        exec_tool.assert_not_called()
        self.assertEqual(llm.call_count, 2)
        first_tools = llm.call_args_list[0].kwargs.get("tools") or []
        self.assertNotIn("file_processor", [t.get("name") for t in first_tools])
        followup_msgs = llm.call_args_list[1].kwargs["prompt_or_messages"]
        self.assertIn("Erkannter Text (OCR): Hallo Welt", json.dumps(followup_msgs, ensure_ascii=False))
        logged = [c.args[0] for c in live.ui.write_log.call_args_list]
        self.assertIn("Ultron: Auf dem Screenshot steht Hallo Welt, Boss.", logged)

    def test_unreadable_image_replies_deterministically_without_llm(self):
        image = self.tmp / "screen.png"
        image.write_bytes(b"png")
        live = self._live(current_file=str(image))
        with mock.patch.object(main.JarvisLive, "_build_full_system_prompt",
                               return_value=("SYSTEM PROMPT", [{"name": "screen_process", "description": "x"}])), \
                mock.patch("core.vision.analyze_image",
                           return_value="Bildanalyse fehlgeschlagen: Datei nicht lesbar ([Errno 81] Need authenticator)"), \
                mock.patch("core.llm_client.call_unified") as llm, \
                mock.patch.object(main.JarvisLive, "_execute_tool_sync") as exec_tool:
            asyncio.run(live._handle_unified_text_command("was ist darauf zu sehen?", source="hud"))
        llm.assert_not_called()
        exec_tool.assert_not_called()
        logged = [c.args[0] for c in live.ui.write_log.call_args_list]
        answer = next(line for line in logged if line.startswith("Ultron: Ich kann 'screen.png' nicht lesen"))
        self.assertIn("macOS blockiert den Zugriff", answer)
        self.assertIn("Need authenticator", answer)
        self.assertIn("Downloads oder Dokumente", answer)
        self.assertIn("hilft nicht", answer)
        self.assertNotIn("erneut hochladen", answer.lower())
        self.assertEqual(live._dialogue_history[-1]["role"], "assistant")

    def test_tts_timeout_scales_with_text_and_is_capped(self):
        self.assertEqual(main._tts_timeout_for_text(""), 15.0)
        self.assertGreater(main._tts_timeout_for_text("x" * 240), 30.0)
        self.assertEqual(main._tts_timeout_for_text("x" * 5000), 60.0)

    def test_icloud_placeholder_reply_explains_how_to_load(self):
        reply = main._format_vision_failure_reply(
            "Bildanalyse fehlgeschlagen: iCloud-Platzhalter nicht geladen "
            "(Need authenticator; [Errno 81] Need authenticator)",
            "/Users/x/Desktop/shot.png",
        )
        self.assertIn("'shot.png'", reply)
        self.assertIn("iCloud-Platzhalter", reply)
        self.assertIn("nicht auf dem Mac geladen", reply)
        self.assertIn("Finder herunter", reply)
        self.assertIn("Downloads oder Pictures", reply)

    def test_screen_process_reuses_uploaded_image_facts_without_capture(self):
        image = self.tmp / "screen.png"
        image.write_bytes(b"png")
        live = self._live(current_file=str(image))
        facts = "Bild: screen.png (64×64 px, PNG, 1 KB)\nErkannter Text (OCR): Hallo Welt"
        responses = [
            {"content": "Einen Moment, Boss.", "tool_calls": [{
                "function": {"name": "screen_process",
                             "arguments": json.dumps({"angle": "screen", "text": "Beschreibe das Bild."})},
            }]},
            {"content": "Auf dem Screenshot steht Hallo Welt, Boss.", "tool_calls": []},
        ]
        with mock.patch.object(main.JarvisLive, "_build_full_system_prompt",
                               return_value=("SYSTEM PROMPT", [
                                   {"name": "screen_process", "description": "x"},
                                   {"name": "file_processor", "description": "x"},
                               ])), \
                mock.patch.object(main.JarvisLive, "_ensure_loop_tools",
                                  side_effect=lambda decls: list(decls)), \
                mock.patch.object(main.JarvisLive, "_get_pre_action_acknowledgment",
                                  return_value="Einen Moment, Boss."), \
                mock.patch.object(main.JarvisLive, "_execute_tool_sync",
                                  side_effect=AssertionError("screen capture should not run")) as exec_tool, \
                mock.patch("core.vision.analyze_image", return_value=facts), \
                mock.patch("core.llm_client.call_unified", side_effect=responses) as llm, \
                mock.patch("memory.config_manager.get_ai_provider", return_value="openrouter"), \
                mock.patch("memory.config_manager.get_ai_model", return_value="test-model"), \
                mock.patch("memory.config_manager.get_user_name", return_value="Johannes"):
            asyncio.run(live._handle_unified_text_command("was ist darauf zu sehen?", source="hud"))
        exec_tool.assert_not_called()
        self.assertEqual(llm.call_count, 2)
        first_tools = llm.call_args_list[0].kwargs.get("tools") or []
        self.assertNotIn("screen_process", [t.get("name") for t in first_tools])
        self.assertNotIn("file_processor", [t.get("name") for t in first_tools])
        followup_msgs = llm.call_args_list[1].kwargs["prompt_or_messages"]
        self.assertIn("Erkannter Text (OCR): Hallo Welt", json.dumps(followup_msgs, ensure_ascii=False))
        logged = [c.args[0] for c in live.ui.write_log.call_args_list]
        self.assertIn("Ultron: Auf dem Screenshot steht Hallo Welt, Boss.", logged)

    def test_screen_process_sync_captures_and_returns_local_vision_facts(self):
        live = self._live()
        facts = "Bild: capture.png\nErkannter Text (OCR): Master Sommelier Dashboard"
        captured = {}

        def _fake_analyze(path, *, action="describe", instruction=""):
            captured["path"] = path
            captured["exists_during"] = Path(path).exists()
            captured["action"] = action
            captured["instruction"] = instruction
            return facts

        with mock.patch.object(main, "_capture_screen", return_value=(b"pngbytes", "image/png")), \
                mock.patch("core.vision.analyze_image", side_effect=_fake_analyze):
            out = live._execute_tool_sync(
                "screen_process",
                {"angle": "screen", "text": "Was ist auf dem Bildschirm?"},
            )
        self.assertTrue(captured["exists_during"])
        self.assertTrue(str(captured["path"]).endswith(".png"))
        self.assertFalse(Path(captured["path"]).exists())
        self.assertEqual(captured["action"], "describe")
        self.assertEqual(captured["instruction"], "Was ist auf dem Bildschirm?")
        self.assertIn("Bildschirmaufnahme analysiert", out)
        self.assertIn("Master Sommelier Dashboard", out)
        self.assertIn("nicht nach Dateipfad", out)

    def test_file_processor_without_upload_guides_to_screen_process(self):
        live = self._live(current_file=None)
        responses = [
            {"content": "", "tool_calls": [{
                "function": {"name": "file_processor",
                             "arguments": json.dumps({"action": "describe", "file_path": ""})},
            }]},
            {"content": "Ja, Boss — ich kann den Bildschirm erfassen und auslesen.",
             "tool_calls": []},
        ]
        with mock.patch.object(main.JarvisLive, "_build_full_system_prompt",
                               return_value=("SYSTEM PROMPT", [
                                   {"name": "screen_process", "description": "x"},
                                   {"name": "file_processor", "description": "x"},
                               ])), \
                mock.patch.object(main.JarvisLive, "_ensure_loop_tools",
                                  side_effect=lambda decls: list(decls)), \
                mock.patch.object(main.JarvisLive, "_get_pre_action_acknowledgment",
                                  return_value="Einen Moment, Boss."), \
                mock.patch.object(main.JarvisLive, "_execute_tool_sync",
                                  side_effect=AssertionError("file_processor should not run without upload")) as exec_tool, \
                mock.patch("core.llm_client.call_unified", side_effect=responses) as llm, \
                mock.patch("memory.config_manager.get_ai_provider", return_value="openrouter"), \
                mock.patch("memory.config_manager.get_ai_model", return_value="test-model"), \
                mock.patch("memory.config_manager.get_user_name", return_value="Johannes"):
            asyncio.run(live._handle_unified_text_command(
                "Ultron kannst du den Bildschirm erkennen", source="hud"))
        exec_tool.assert_not_called()
        self.assertEqual(llm.call_count, 2)
        followup_msgs = llm.call_args_list[1].kwargs["prompt_or_messages"]
        followup_text = json.dumps(followup_msgs, ensure_ascii=False)
        self.assertIn("screen_process", followup_text)
        self.assertIn("Kein Bild und keine Datei hochgeladen", followup_text)
        logged = [c.args[0] for c in live.ui.write_log.call_args_list]
        self.assertIn("Ultron: Ja, Boss — ich kann den Bildschirm erfassen und auslesen.", logged)

    def test_sommelier_ask_for_external_url_is_redirected_to_browser_web(self):
        live = self._live(current_file=None)
        url = "https://github.com/makecindy/cindy"
        responses = [
            {"content": "", "tool_calls": [{
                "function": {"name": "sommelier_ask",
                             "arguments": json.dumps({"question": url})},
            }]},
            {"content": "Ich prüfe das Repository zuerst im Browser, Boss.",
             "tool_calls": []},
        ]
        with mock.patch.object(main.JarvisLive, "_build_full_system_prompt",
                               return_value=("SYSTEM PROMPT", [
                                   {"name": "browser_control", "description": "x"},
                                   {"name": "web_search", "description": "x"},
                               ])), \
                mock.patch.object(main.JarvisLive, "_ensure_loop_tools",
                                  side_effect=lambda decls: list(decls)), \
                mock.patch.object(main.JarvisLive, "_get_pre_action_acknowledgment",
                                  return_value="Einen Moment, Boss."), \
                mock.patch.object(main.JarvisLive, "_execute_tool_sync",
                                  side_effect=AssertionError("sommelier_ask must not run for external URL")) as exec_tool, \
                mock.patch("core.llm_client.call_unified", side_effect=responses) as llm, \
                mock.patch("memory.config_manager.get_ai_provider", return_value="openrouter"), \
                mock.patch("memory.config_manager.get_ai_model", return_value="test-model"), \
                mock.patch("memory.config_manager.get_user_name", return_value="Johannes"):
            asyncio.run(live._handle_unified_text_command(url, source="hud"))
        exec_tool.assert_not_called()
        self.assertEqual(llm.call_count, 2)
        followup = json.dumps(llm.call_args_list[1].kwargs["prompt_or_messages"], ensure_ascii=False)
        self.assertIn("browser_control", followup)
        self.assertIn("web_search", followup)
        logged = [c.args[0] for c in live.ui.write_log.call_args_list]
        self.assertIn("Ultron: Ich prüfe das Repository zuerst im Browser, Boss.", logged)

    def test_tts_timeout_does_not_block_command(self):
        live = self._live()
        live.__dict__.pop("_play_tts", None)
        live._active_tts_lock = threading.Lock()
        live._active_tts_player = None
        stopped = {"called": False}

        class _SlowPlayer:
            def speak(self, *a, **k):
                time.sleep(0.3)

            def stop(self):
                stopped["called"] = True

        async def _measure():
            t0 = time.monotonic()
            await live._play_tts("Hallo", on_level=lambda *_: None, timeout=0.05)
            return time.monotonic() - t0

        with mock.patch("core.tts.create_tts_player", return_value=_SlowPlayer()):
            elapsed = asyncio.run(_measure())
        self.assertLess(elapsed, 0.25)
        self.assertTrue(stopped["called"])


if __name__ == "__main__":
    unittest.main()
