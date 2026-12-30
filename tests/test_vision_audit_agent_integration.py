"""Tests for local-only visual audit integration in agents and UIUX decisions."""

import asyncio
import json
import py_compile
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.ai import vision_audit
from src.ai_developer_team.agents import QATesterAgent
from src.ai_developer_team.generated_agents.ui_ux_designer_20260223_193404 import (
    UiUxDesignerAgent,
)
from src.ai_developer_team.team_coordinator import DevelopmentTask, TaskStatus


def _fake_diag(state="dashboard", confidence=0.93):
    return {
        "state": state,
        "confidence": confidence,
        "evidence": ["url:/campus", "text:dashboard"],
        "scores": {},
        "url": "https://app.masterschool.com/campus",
        "title": "Masterschool",
        "elapsed_ms": 1,
        "image": {
            "colors": ["#ffffff (weiß, 80%)"],
            "style": {
                "theme": "hell",
                "background": {"hex": "#ffffff", "name": "weiß", "lum": 1.0},
                "dark_share": 5,
                "light_share": 88,
                "accents": [{"hex": "#2563eb", "name": "blau", "share": 12}],
            },
            "layout": {
                "orientation": "Querformat",
                "columns": 2,
                "columns_label": "mehrspaltig",
                "align": "linksbündig",
                "line_count": 12,
                "bands": ["oben: „Dashboard“"],
            },
            "ocr_excerpt": "Dashboard My courses",
            "meta": {"width": 1280, "height": 800, "name": "shot.png"},
            "engines": ["Mock"],
            "error": None,
        },
    }


def _task(tmpdir, *, metadata=None, description="Bitte Dashboard prüfen"):
    shot = Path(tmpdir) / "shot.png"
    shot.write_bytes(b"png")
    meta = dict(metadata or {})
    if "screenshot_path" not in meta and metadata is None:
        meta["screenshot_path"] = str(shot)
    return DevelopmentTask(
        id="t1",
        title="UI prüfen",
        description=description,
        assigned_agent="ui_ux_designer",
        status=TaskStatus.PENDING,
        priority="high",
        dependencies=[],
        created_at=datetime.now(),
        metadata=meta or None,
    ), shot


class VisionAuditToolTests(unittest.TestCase):
    def test_audit_is_local_only_and_prompt_is_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            task, shot = _task(tmp)
            with mock.patch("masterschool_vision_debug.diagnose_page", return_value=_fake_diag()):
                audit = vision_audit.audit_task_screenshot(task, expected_state="dashboard")
            self.assertTrue(audit["ok"])
            self.assertTrue(audit["state_matches"])
            self.assertFalse(audit["persisted"])
            self.assertEqual(audit["storage"]["supabase"], "never written")
            self.assertEqual(audit["storage"]["vector_memory"], "never written")
            self.assertEqual(audit["screenshot"], str(shot))
            self.assertEqual(audit["facts"]["layout"]["columns"], 2)
            prompt = vision_audit.format_audit_for_prompt(audit)
            self.assertIn("Zustand: dashboard", prompt)
            self.assertIn("mehrspaltig", prompt)
            self.assertIn("Keine Spalten/UI-Elemente/Farben erfinden", prompt)
            self.assertIn("Screenshot nur lokal", prompt)

    def test_english_prompt_and_summary_are_fully_localized(self):
        with tempfile.TemporaryDirectory() as tmp:
            task, shot = _task(tmp)
            with mock.patch("masterschool_vision_debug.diagnose_page", return_value=_fake_diag()):
                audit = vision_audit.audit_screenshot(shot, expected_state="dashboard", lang="en")
            self.assertIn("Local visual audit", audit["summary"])
            self.assertIn("State: dashboard", audit["summary"])
            self.assertIn("landscape", audit["summary"])
            self.assertIn("multi-column", audit["summary"])
            self.assertIn("left-aligned", audit["summary"])
            self.assertIn("light", audit["summary"])
            self.assertIn("white", audit["summary"])
            self.assertIn("Do not invent columns", audit["summary"])
            self.assertNotIn("Lokale visuelle", audit["summary"])
            self.assertNotIn("mehrspaltig", audit["summary"])

    def test_task_visual_smoke_uses_expected_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            task, _shot = _task(tmp, metadata={"expected_state": "dashboard"})
            task.metadata["screenshot_path"] = str(Path(tmp) / "shot.png")
            with mock.patch("masterschool_vision_debug.diagnose_page", return_value=_fake_diag()):
                smoke = vision_audit.task_visual_smoke(task)
            self.assertTrue(smoke["smoke"])
            self.assertTrue(smoke["smoke_ok"])
            self.assertFalse(smoke["persisted"])

            task.metadata["expected_state"] = "login_required"
            with mock.patch("masterschool_vision_debug.diagnose_page", return_value=_fake_diag()):
                smoke = vision_audit.task_visual_smoke(task)
            self.assertFalse(smoke["smoke_ok"])


class AgentVisualIntegrationTests(unittest.TestCase):
    def test_ui_agent_injects_audit_and_returns_facts(self):
        class FakeClient:
            def __init__(self):
                self.calls = []

            def get_text_response(self, system_prompt, user_prompt):
                self.calls.append((system_prompt, user_prompt))
                return "Designanalyse"

        with tempfile.TemporaryDirectory() as tmp:
            task, _shot = _task(tmp)
            agent = UiUxDesignerAgent()
            client = FakeClient()
            agent.client = client
            with mock.patch("masterschool_vision_debug.diagnose_page", return_value=_fake_diag()):
                result = asyncio.run(agent.execute_task(task))
            self.assertTrue(result["success"])
            self.assertIn("Lokale visuelle Prüfung", client.calls[0][1])
            self.assertIn("never invent columns", client.calls[0][0])
            self.assertIn("ui_audit", result["result"]["tools_used"])
            self.assertEqual(result["result"]["visual_audit"]["state"], "dashboard")
            self.assertFalse(result["result"]["visual_audit"]["persisted"])

    def test_qa_agent_attaches_local_smoke_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            task, _shot = _task(tmp, metadata={"expected_state": "dashboard"})
            task.metadata["screenshot_path"] = str(Path(tmp) / "shot.png")
            agent = QATesterAgent()
            with mock.patch("masterschool_vision_debug.diagnose_page", return_value=_fake_diag()):
                result = asyncio.run(agent.execute_task(task))
            smoke = result["details"]["visual_smoke"]
            self.assertTrue(smoke["smoke_ok"])
            self.assertEqual(result["tools_used"], ["visual_smoke"])
            self.assertFalse(smoke["persisted"])

    def test_agent_without_screenshot_has_no_visual_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            shot = Path(tmp) / "none.png"
            task = DevelopmentTask(
                id="t2", title="Ohne Bild", description="Kein Screenshot", assigned_agent="tester",
                status=TaskStatus.PENDING, priority="low", dependencies=[], created_at=datetime.now(),
            )
            result = asyncio.run(QATesterAgent().execute_task(task))
            self.assertNotIn("visual_smoke", result["details"])
            self.assertFalse(shot.exists())


class UIUXDecisionAuditTests(unittest.TestCase):
    def test_propose_from_audit_caps_confidence_and_persists_trail(self):
        from swarm.agents.uiux_decision_engine import ApprovalStatus, DecisionType, UIUXDecisionEngine

        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "decisions.json"
            engine = UIUXDecisionEngine(audit_log_path=log)
            audit = {
                "state": "dashboard",
                "confidence": 0.99,
                "evidence": ["url:/campus"],
                "screenshot": "/tmp/shot.png",
                "storage": {"supabase": "never written", "vector_memory": "never written"},
                "facts": {
                    "style": {
                        "theme": "hell",
                        "background": {"hex": "#ffffff"},
                        "accents": [{"hex": "#2563eb"}],
                    },
                    "layout": {
                        "orientation": "Querformat",
                        "columns": 2,
                        "columns_label": "mehrspaltig",
                        "align": "linksbündig",
                        "line_count": 12,
                    },
                    "colors": ["#ffffff (weiß, 80%)"],
                },
            }
            decision = engine.propose_from_audit(audit, "Dashboard")
            self.assertEqual(decision.decision_type, DecisionType.LAYOUT)
            self.assertLessEqual(decision.confidence, 0.85)
            self.assertEqual(decision.approval_status, ApprovalStatus.PENDING_APPROVAL)
            self.assertEqual(decision.proposed_change["columns"], 2)
            self.assertEqual(decision.audit_trail[-1]["action"], "visual_audit")
            self.assertEqual(decision.audit_trail[-1]["storage"]["supabase"], "never written")

            data = json.loads(log.read_text())
            self.assertEqual(data[0]["decision_type"], "layout")
            reloaded = UIUXDecisionEngine(audit_log_path=log)
            self.assertEqual(len(reloaded.decisions), 1)
            self.assertEqual(reloaded.decisions[0].decision_type, DecisionType.LAYOUT)


class DynamicGeneratorVisualTemplateTests(unittest.TestCase):
    def test_generated_agent_compiles_and_contains_visual_audit(self):
        from src.ai_developer_team.dynamic_agent_generator import DynamicAgentGenerator

        with tempfile.TemporaryDirectory() as tmp:
            gen = DynamicAgentGenerator(Path(tmp))
            result = gen.generate_agent("ui_ux_designer")
            self.assertTrue(result["success"])
            path = Path(result["agent_file"])
            source = path.read_text()
            self.assertIn("audit_task_screenshot", source)
            self.assertIn("visual_audit", source)
            self.assertIn("never invent columns", source)
            self.assertNotIn("from .agents import", source)
            py_compile.compile(str(path), doraise=True)


if __name__ == "__main__":
    unittest.main()
