from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

OPERATOR_DIR = Path(__file__).resolve().parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

import main  # noqa: E402
import actions.project_library as pl  # noqa: E402
from core.action_loader import discover_actions  # noqa: E402
from core.tool_policy import ALLOW, CONFIRM, evaluate_policy  # noqa: E402


class ProjectLibraryCatalogTests(unittest.TestCase):
    def setUp(self):
        self.data = pl._load_library()
        self.entries = pl._entries(self.data)

    def test_catalog_loads_with_unique_ids_and_valid_urls(self):
        self.assertGreaterEqual(len(self.entries), 10)
        ids = [e["id"] for e in self.entries]
        self.assertEqual(len(ids), len(set(ids)))
        for required in (
            "mentor-portal", "swarm-dashboard", "master-sommelier-api",
            "freellm-proxy", "ollama", "ultron-hud", "weinregal", "project-knowledge",
            "github-repos",
        ):
            self.assertIn(required, ids)
        for entry in self.entries:
            self.assertTrue(entry.get("name"), entry["id"])
            self.assertTrue(entry.get("kind"), entry["id"])
            self.assertTrue(entry.get("scripts") or entry.get("url"), entry["id"])
            urls = [entry.get("url", "")]
            urls += list((entry.get("urls") or {}).values())
            for url in urls:
                if url:
                    self.assertRegex(url, r"^https?://", f"{entry['id']}: {url}")

    def test_search_weinregal_mentor_and_dashboard(self):
        def _search(query):
            out = json.loads(pl.project_library_handler({"action": "search", "query": query}))
            self.assertEqual(out["status"], "ok")
            return out

        wein = _search("weinregal")
        self.assertGreaterEqual(wein["count"], 1)
        self.assertEqual(wein["entries"][0]["id"], "weinregal")
        self.assertIn("keine eigene Web-Seite", wein["entries"][0]["description"])

        mentor = _search("mentor portal")
        self.assertEqual(mentor["entries"][0]["id"], "mentor-portal")
        self.assertIn("http://127.0.0.1:8010/", mentor["entries"][0]["urls"].values())

        dash = _search("swarm dashboard")
        self.assertEqual(dash["entries"][0]["id"], "swarm-dashboard")

        empty = _search("xyzgibtsnicht")
        self.assertEqual(empty["count"], 0)
        self.assertIn("action=list", empty["hint"])

    def test_list_returns_all_entries(self):
        out = json.loads(pl.project_library_handler({"action": "list"}))
        self.assertEqual(out["status"], "ok")
        self.assertEqual(out["count"], len(self.entries))
        ids = [e["id"] for e in out["entries"]]
        self.assertIn("mentor-portal", ids)
        self.assertIn("weinregal", ids)

    def test_unknown_action_returns_error(self):
        out = json.loads(pl.project_library_handler({"action": "delete"}))
        self.assertEqual(out["status"], "error")
        self.assertIn("Unbekannte Aktion", out["error"])


class ProjectLibraryOpenTests(unittest.TestCase):
    def _open(self, **params):
        with mock.patch.object(
            pl, "_open_url", return_value="Opened in your default browser"
        ) as opener:
            out = json.loads(pl.project_library_handler({"action": "open", **params}))
        return out, opener

    def test_open_by_id_local_and_tailscale(self):
        out, opener = self._open(id="mentor-portal")
        self.assertEqual(out["status"], "ok")
        self.assertEqual(out["entry"]["url"], "http://127.0.0.1:8010/")
        opener.assert_called_once_with("http://127.0.0.1:8010/")

        out, opener = self._open(id="mentor-portal", target="tailscale")
        self.assertEqual(out["status"], "ok")
        self.assertEqual(
            out["entry"]["url"],
            "https://macbook-air-von-johannes.tailac9062.ts.net/",
        )
        opener.assert_called_once_with(
            "https://macbook-air-von-johannes.tailac9062.ts.net/"
        )

    def test_open_by_query_and_urls(self):
        out, opener = self._open(query="Swarm Dashboard")
        self.assertEqual(out["status"], "ok")
        self.assertEqual(out["entry"]["id"], "swarm-dashboard")
        self.assertEqual(out["entry"]["url"], "http://127.0.0.1:8501")
        opener.assert_called_once_with("http://127.0.0.1:8501")

        out, opener = self._open(query="github repos", target="ultron")
        self.assertEqual(out["status"], "ok")
        self.assertEqual(out["entry"]["url"], "https://github.com/John4-pixel2/Ultron")

    def test_open_entry_without_url_or_unknown_target_errors(self):
        out, opener = self._open(id="weinregal")
        self.assertEqual(out["status"], "error")
        self.assertIn("keine URL", out["error"])
        opener.assert_not_called()

        out, opener = self._open(id="mentor-portal", target="gibtsnicht")
        self.assertEqual(out["status"], "error")
        self.assertIn("verfügbar", out["error"])
        opener.assert_not_called()

        out, opener = self._open(id="unbekannt")
        self.assertEqual(out["status"], "error")
        opener.assert_not_called()


class ProjectLibraryLocateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ultron_lib_"))
        venv = self.tmp / "operator_ultron" / ".venv"
        (venv / "bin").mkdir(parents=True)
        (venv / "pyvenv.cfg").write_text("version = 3.13\n", encoding="utf-8")
        (venv / "bin" / "python").write_text("#!/bin/sh\n", encoding="utf-8")
        (self.tmp / "operator_ultron" / "gateway.py").write_text("# stub\n", encoding="utf-8")

        skipped = self.tmp / "node_modules" / "pkg" / ".venv"
        skipped.mkdir(parents=True)
        (skipped / "pyvenv.cfg").write_text("version = 3.13\n", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_scan_venvs_finds_nested_venv_and_python(self):
        venvs = pl._scan_venvs(self.tmp)
        paths = [v["path"] for v in venvs]
        self.assertIn("operator_ultron/.venv", paths)
        self.assertFalse(any("node_modules" in p for p in paths))
        entry = next(v for v in venvs if v["path"] == "operator_ultron/.venv")
        self.assertTrue(entry["python_exists"])
        self.assertEqual(entry["python"], "operator_ultron/.venv/bin/python")
        self.assertEqual(entry["pyvenv_cfg"], "operator_ultron/.venv/pyvenv.cfg")

    def test_locate_resolves_entry_scripts_and_venv(self):
        out = json.loads(pl.project_library_handler({
            "action": "locate", "path": str(self.tmp), "query": "mentor portal",
        }))
        self.assertEqual(out["status"], "ok")
        self.assertEqual(out["project_root"], str(self.tmp.resolve()))
        self.assertGreaterEqual(out["venv_count"], 1)
        self.assertIn("operator_ultron/.venv", [v["path"] for v in out["venvs"]])

        entry = next(e for e in out["entries"] if e["id"] == "mentor-portal")
        scripts = {s["path"]: s for s in entry["scripts"]}
        self.assertTrue(scripts["operator_ultron/gateway.py"]["exists"])
        self.assertFalse(scripts["operator_ultron/mentor_portal.py"]["exists"])
        self.assertTrue(entry["venv"]["exists"])
        self.assertTrue(entry["venv"]["python_abs"].endswith("operator_ultron/.venv/bin/python"))
        self.assertIn("gateway.py", entry["start"])

    def test_locate_missing_root_errors(self):
        out = json.loads(pl.project_library_handler({
            "action": "locate", "path": str(self.tmp / "nope"),
        }))
        self.assertEqual(out["status"], "error")


class ProjectLibraryPolicyTests(unittest.TestCase):
    def test_allowed_actions_and_unknown_action_requires_confirmation(self):
        for action in ("search", "list", "locate", "open"):
            decision = evaluate_policy("project_library", {"action": action})
            self.assertEqual(decision.action, ALLOW, action)
        decision = evaluate_policy("project_library", {"action": "delete"})
        self.assertEqual(decision.action, CONFIRM)


class ProjectLibraryRoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        registry = discover_actions(
            OPERATOR_DIR / "actions",
            reserved_names={t["name"] for t in main.TOOL_DECLARATIONS},
            logger=lambda *_: None,
        )
        cls.registry_has_library = registry.has("project_library")
        cls.decls = list(main.TOOL_DECLARATIONS) + registry.get_tool_declarations()

    def _selected(self, text: str) -> list[str]:
        return [d["name"] for d in main._select_tool_declarations(text, self.decls)]

    def test_action_is_discovered_and_valid(self):
        self.assertTrue(self.registry_has_library)

    def test_library_utterances_select_project_library(self):
        self.assertIn("project_library", self._selected("Öffne unser Weinregal"))
        self.assertIn("project_library", self._selected("Wo liegen die venvs und Skripte?"))
        self.assertIn("project_library", self._selected("Öffne das Mentor-Portal im Browser"))

    def test_prompt_and_loop_tools_mention_project_library(self):
        prompt = (OPERATOR_DIR / "core" / "prompt.txt").read_text(encoding="utf-8")
        self.assertIn("project_library", prompt)
        self.assertIn("project_library", main._LOOP_FOLLOWUP_TOOLS)


if __name__ == "__main__":
    unittest.main()
