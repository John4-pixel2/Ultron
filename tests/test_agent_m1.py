from __future__ import annotations

import asyncio
import json
import os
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
from actions import repo_bootstrap as rb  # noqa: E402
from core.agent_memory import (  # noqa: E402
    AgentRun,
    Playbook,
    compact_observation,
    extract_error_signals,
    redact_secrets,
)
from core.action_loader import discover_actions  # noqa: E402
from core.tool_policy import ALLOW, CONFIRM, evaluate_policy  # noqa: E402


class AgentMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ultron_m1_"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_compact_observation_trims_and_keeps_error_signals(self):
        short = compact_observation("system_command", "ok")
        self.assertEqual(short, "ok")

        noisy = "line\n" * 60 + "ModuleNotFoundError: No module named 'foo'\n" + "tail\n" * 20
        compact = compact_observation("system_command", noisy)
        self.assertLessEqual(len(compact), 1200)
        self.assertIn("Signale:", compact)
        self.assertIn("ModuleNotFoundError", compact)
        self.assertIn("…", compact)
        self.assertEqual(compact_observation("x", None), "(keine Ausgabe)")

    def test_confirmation_pending_is_preserved_verbatim(self):
        pending = "[CONFIRMATION_PENDING] Set up repository? Confirm or cancel on the HUD."
        self.assertEqual(compact_observation("repo_bootstrap", pending), pending[:600])

    def test_redaction_and_error_signals(self):
        self.assertIn("[REDACTED]", redact_secrets("api_key=sk-abcdefghijklmnop"))
        self.assertNotIn("sk-abcdefghijklmnop", redact_secrets("token sk-abcdefghijklmnop"))
        sigs = extract_error_signals("Traceback\nSyntaxError: invalid syntax\n")
        self.assertTrue(any("SyntaxError" in s for s in sigs))

    def test_agent_run_persists_steps_full_log_and_status(self):
        run = AgentRun("Repo einrichten", runs_dir=self.tmp)
        long_output = "x" * 2000
        step = run.add_step("system_command", {"command": "ls"}, long_output)
        self.assertEqual(step["index"], 1)
        self.assertEqual(step["status"], "ok")
        self.assertTrue(Path(step["full_log"]).exists())
        self.assertLessEqual(len(step["observation"]), 1200)

        pend = run.add_step("repo_bootstrap", {"url": "x"}, "[CONFIRMATION_PENDING] confirm?")
        self.assertEqual(pend["status"], "pending_confirm")
        failed = run.add_step("system_command", {}, "Command failed (exit code 1)")
        self.assertEqual(failed["status"], "failed")

        run.set_round(2)
        run.finish("done", "Erledigt, Boss.")
        saved = json.loads(run.path.read_text(encoding="utf-8"))
        self.assertEqual(saved["status"], "done")
        self.assertEqual(saved["rounds"], 2)
        self.assertEqual(len(saved["steps"]), 3)
        self.assertEqual(saved["final_reply"], "Erledigt, Boss.")
        self.assertIn("Goal: Repo einrichten", run.summary())

    def test_playbook_sanitizes_merges_and_persists(self):
        pb_path = self.tmp / "playbook.json"
        pb = Playbook(path=pb_path)
        key = Playbook.key_for(url="https://github.com/John4-pixel2/Ultron.git")
        self.assertEqual(key, "john4-pixel2/ultron")
        self.assertIsNone(pb.lookup(key))

        saved = pb.remember(key, {
            "language": "python",
            "test_command": "python -m pytest -q",
            "api_key": "sk-secretsecretsecret",
            "nested": {"token": "ghp_1234567890abcdef", "path": "/tmp/x"},
        })
        self.assertIsNotNone(saved)
        self.assertNotIn("api_key", saved)
        self.assertNotIn("token", saved["nested"])
        self.assertEqual(saved["source"], "repo_bootstrap")
        self.assertIn("verified_at", saved)

        pb.remember(key, {"start_command": "python main.py"})
        merged = Playbook(path=pb_path).lookup(key)
        self.assertEqual(merged["test_command"], "python -m pytest -q")
        self.assertEqual(merged["start_command"], "python main.py")


class RepoBootstrapTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ultron_repo_"))
        self.env = mock.patch.dict(os.environ, {
            "ULTRON_AGENT_PLAYBOOK": str(self.tmp / "playbook.json"),
            "ULTRON_AGENT_RUNS_DIR": str(self.tmp / "runs"),
            "ULTRON_REPO_ROOT": str(self.tmp / "projects"),
        })
        self.env.start()

    def tearDown(self):
        self.env.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _python_repo(self) -> Path:
        repo = self.tmp / "pyrepo"
        (repo / "tests").mkdir(parents=True)
        (repo / "requirements.txt").write_text("", encoding="utf-8")
        (repo / ".env.example").write_text("SECRET=dummy\n", encoding="utf-8")
        (repo / "app.py").write_text("print('hi')\n", encoding="utf-8")
        (repo / "README.md").write_text(
            "Run: uvicorn app.main:app --host 0.0.0.0 --port 8000\n", encoding="utf-8"
        )
        return repo

    def test_detect_stack_python_and_node(self):
        py = rb.detect_stack(self._python_repo())
        self.assertEqual(py["language"], "python")
        self.assertTrue(py["has_requirements"])
        self.assertEqual(py["env_example"], ".env.example")
        self.assertTrue(any("uvicorn app.main:app" in h for h in py["run_hints"]))

        node = self.tmp / "noderepo"
        node.mkdir()
        (node / "package.json").write_text(
            json.dumps({"scripts": {"test": "vitest run", "start": "node index.js"}}),
            encoding="utf-8",
        )
        info = rb.detect_stack(node)
        self.assertEqual(info["language"], "node")
        self.assertEqual(info["node_test_cmd"], "npm test")
        self.assertEqual(info["node_start_cmd"], "npm start")
        self.assertIn("npm start", info["run_hints"])

    def test_detect_action_reports_stack_and_previous_playbook(self):
        repo = self._python_repo()
        out = json.loads(rb.repo_bootstrap_handler({"action": "detect", "path": str(repo)}))
        self.assertEqual(out["status"], "ok")
        self.assertEqual(out["stack"]["language"], "python")
        self.assertIsNone(out["playbook_previous"])

        missing = json.loads(rb.repo_bootstrap_handler({"action": "detect", "path": str(self.tmp / "nope")}))
        self.assertEqual(missing["status"], "error")

    def test_bootstrap_local_path_without_install_copies_env_and_saves_playbook(self):
        repo = self._python_repo()
        out = json.loads(rb.repo_bootstrap_handler({
            "action": "bootstrap", "path": str(repo), "install": False, "run_tests": False,
        }))
        self.assertEqual(out["status"], "ok")
        self.assertTrue(out["playbook_saved"])
        self.assertTrue((repo / ".env").exists())
        steps = {s["step"]: s["status"] for s in out["steps"]}
        self.assertEqual(steps["env"], "ok")
        self.assertNotIn("venv", steps)
        pb = Playbook()
        entry = pb.lookup(out["playbook_key"])
        self.assertEqual(entry["language"], "python")
        self.assertEqual(entry["path"], str(repo))

    def test_bootstrap_rejects_bad_inputs_without_network(self):
        no_source = json.loads(rb.repo_bootstrap_handler({"action": "bootstrap", "url": "not-a-url"}))
        self.assertEqual(no_source["status"], "error")

        occupied = self.tmp / "occupied"
        occupied.mkdir()
        (occupied / "keep.txt").write_text("x", encoding="utf-8")
        blocked = json.loads(rb.repo_bootstrap_handler({
            "action": "bootstrap",
            "url": "https://example.invalid/foo/bar.git",
            "path": str(occupied),
        }))
        self.assertEqual(blocked["status"], "error")
        self.assertIn("kein Git-Repo", blocked["error"])

        missing = json.loads(rb.repo_bootstrap_handler({"path": str(self.tmp / "nope")}))
        self.assertEqual(missing["status"], "error")

    def test_policy_requires_confirmation(self):
        decision = evaluate_policy("repo_bootstrap", {"url": "https://github.com/a/b"})
        self.assertEqual(decision.action, CONFIRM)
        self.assertTrue(decision.title)
        self.assertTrue(decision.detail)
        self.assertIn("https://github.com/a/b", decision.detail)
        self.assertIn("Install dependencies: True", decision.detail)
        self.assertIn("Run tests: True", decision.detail)
        exact = evaluate_policy("repo_bootstrap", {
            "url": "https://github.com/a/b", "install": False, "run_tests": False,
        })
        self.assertIn("Install dependencies: False", exact.detail)
        self.assertIn("Run tests: False", exact.detail)
        detect = evaluate_policy("repo_bootstrap", {"action": "detect", "path": "/tmp/repo"})
        self.assertEqual(detect.action, ALLOW)


class RepoRoutingTests(unittest.TestCase):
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

    def test_repo_utterance_selects_repo_bootstrap(self):
        self.assertIn("repo_bootstrap", self._selected("Klone das Fork-Repo und richte es ein"))
        self.assertIn("repo_bootstrap", self._selected("Bitte das Repository bootstrappen"))

    def test_prompt_mentions_repo_bootstrap(self):
        prompt = (OPERATOR_DIR / "core" / "prompt.txt").read_text(encoding="utf-8")
        self.assertIn("repo_bootstrap", prompt)

    def test_ensure_loop_tools_adds_followup_tools(self):
        live = object.__new__(main.JarvisLive)
        live._action_registry = mock.Mock()
        live._action_registry.get_tool_declarations.return_value = [
            {"name": n, "description": n} for n in main._LOOP_FOLLOWUP_TOOLS
        ]
        live._plugin_registry = mock.Mock()
        live._plugin_registry.get_tool_declarations.return_value = []
        names = [d["name"] for d in live._ensure_loop_tools([{"name": "sommelier_ask", "description": "x"}])]
        self.assertIn("sommelier_ask", names)
        self.assertIn("repo_bootstrap", names)
        self.assertIn("system_command", names)
        self.assertIn("code_helper", names)


class AgentLoopTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ultron_loop_"))
        self.env = mock.patch.dict(os.environ, {
            "ULTRON_AGENT_RUNS_DIR": str(self.tmp / "runs"),
            "ULTRON_AGENT_PLAYBOOK": str(self.tmp / "playbook.json"),
        })
        self.env.start()

    def tearDown(self):
        self.env.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _live(self):
        live = object.__new__(main.JarvisLive)
        live.ui = mock.Mock()
        live.ui.muted = False
        live._dashboard = None
        live._asst_name = "Ultron"
        live._dialogue_history = []
        live._timer_flow = None
        live._interrupt_epoch = 0
        live._speaking_lock = mock.Mock()
        live._action_registry = mock.Mock()
        live._action_registry.get_tool_declarations.return_value = [
            {"name": n, "description": n} for n in main._LOOP_FOLLOWUP_TOOLS
        ]
        live._plugin_registry = mock.Mock()
        live._plugin_registry.get_tool_declarations.return_value = []
        live.session = None

        async def _noop_tts(text, on_level=None):
            return None

        live._play_tts = _noop_tts
        live.set_speaking = lambda *a, **k: None
        return live

    def _run_files(self) -> list[Path]:
        runs_dir = self.tmp / "runs"
        return sorted(runs_dir.glob("*.json")) if runs_dir.is_dir() else []

    def _run(self, text, responses, tool_results):
        live = self._live()
        executed: list[tuple[str, dict]] = []

        def _exec(name, args, **kwargs):
            executed.append((name, args))
            idx = len(executed) - 1
            return tool_results[idx] if idx < len(tool_results) else "ok"

        with mock.patch.object(main.JarvisLive, "_build_full_system_prompt",
                               return_value=("SYSTEM PROMPT", [])), \
             mock.patch.object(main.JarvisLive, "_get_pre_action_acknowledgment",
                               return_value="Ich kümmere mich, Boss."), \
             mock.patch.object(main.JarvisLive, "_execute_tool_sync", side_effect=_exec), \
             mock.patch("core.llm_client.call_unified", side_effect=responses) as llm, \
             mock.patch("memory.config_manager.get_ai_provider", return_value="openrouter"), \
             mock.patch("memory.config_manager.get_ai_model", return_value="test-model"), \
             mock.patch("memory.config_manager.get_user_name", return_value="Johannes"):
            asyncio.run(live._handle_unified_text_command(text, source="hud"))
        return live, executed, llm

    @staticmethod
    def _call(name, args):
        return {"function": {"name": name, "arguments": json.dumps(args)}}

    def test_multi_round_loop_executes_until_final_answer(self):
        responses = [
            {"content": "Ich richte das Repo ein, Boss.",
             "tool_calls": [self._call("repo_bootstrap", {"url": "https://github.com/foo/bar"})]},
            {"content": "",
             "tool_calls": [self._call("system_command", {"command": "pytest -q"})]},
            {"content": "Fertig: Tests grün, Boss."},
        ]
        live, executed, llm = self._run(
            "Klone das Fork-Repo und richte es ein",
            responses,
            ['{"status": "partial", "test_status": "failed"}', "12 passed"],
        )
        self.assertEqual([n for n, _ in executed], ["repo_bootstrap", "system_command"])
        self.assertEqual(llm.call_count, 3)

        followup_kwargs = llm.call_args_list[1].kwargs
        self.assertTrue(followup_kwargs.get("tools"))
        followup_prompt = followup_kwargs["prompt_or_messages"][-1]["content"]
        self.assertIn("Agent run state", followup_prompt)
        self.assertIn("Latest tool observations", followup_prompt)
        self.assertIn("repo_bootstrap", followup_prompt)

        logged = [c.args[0] for c in live.ui.write_log.call_args_list]
        self.assertIn("Ultron: Fertig: Tests grün, Boss.", logged)
        self.assertEqual(live._dialogue_history[-1]["content"], "Fertig: Tests grün, Boss.")

        files = self._run_files()
        self.assertEqual(len(files), 1)
        run = json.loads(files[0].read_text(encoding="utf-8"))
        self.assertEqual(run["status"], "done")
        self.assertEqual(run["rounds"], 2)
        self.assertEqual([s["tool"] for s in run["steps"]], ["repo_bootstrap", "system_command"])
        self.assertEqual(run["final_reply"], "Fertig: Tests grün, Boss.")

    def test_confirmation_pending_stops_loop_and_asks_for_hud_confirm(self):
        responses = [
            {"content": "Ich starte die Einrichtung.",
             "tool_calls": [self._call("repo_bootstrap", {"url": "https://github.com/foo/bar"})]},
            {"content": "Bitte auf dem HUD bestätigen, Boss."},
        ]
        live, executed, llm = self._run(
            "Klone das Fork-Repo",
            responses,
            ["[CONFIRMATION_PENDING] Set up repository? Confirm or cancel on the HUD."],
        )
        self.assertEqual([n for n, _ in executed], ["repo_bootstrap"])
        self.assertEqual(llm.call_count, 2)
        self.assertIsNone(llm.call_args_list[1].kwargs.get("tools"))

        logged = [c.args[0] for c in live.ui.write_log.call_args_list]
        self.assertIn("Ultron: Bitte auf dem HUD bestätigen, Boss.", logged)
        run = json.loads(self._run_files()[0].read_text(encoding="utf-8"))
        self.assertEqual(run["status"], "awaiting_confirmation")
        self.assertEqual(run["steps"][0]["status"], "pending_confirm")
        self.assertEqual(run["final_reply"], "Bitte auf dem HUD bestätigen, Boss.")

    def test_tool_error_is_kept_in_observations_and_loop_can_fix(self):
        responses = [
            {"content": "Ich prüfe das.",
             "tool_calls": [self._call("system_command", {"command": "pytest"})]},
            {"content": "",
             "tool_calls": [self._call("code_helper", {"action": "explain", "target": "tests/"})]},
            {"content": "Fehler gefunden und behoben, Boss."},
        ]
        live, executed, llm = self._run(
            "Repariere den Test",
            responses,
            ["Command failed (exit code 1)\nModuleNotFoundError: No module named 'foo'", "explained"],
        )
        self.assertEqual([n for n, _ in executed], ["system_command", "code_helper"])
        obs_prompt = llm.call_args_list[1].kwargs["prompt_or_messages"][-1]["content"]
        self.assertIn("ModuleNotFoundError", obs_prompt)
        run = json.loads(self._run_files()[0].read_text(encoding="utf-8"))
        self.assertEqual(run["status"], "done")
        self.assertTrue(any("ModuleNotFoundError" in sig for sig in run["steps"][0]["error_signals"]))

    def test_max_rounds_reports_honestly(self):
        def _resp(**kwargs):
            if kwargs.get("tools") is None:
                return {"content": "Nach sechs Runden ist noch offen, Boss."}
            return {"content": "", "tool_calls": [self._call("system_command", {"command": "echo hi"})]}

        live, executed, llm = self._run("Dauerschleife testen", _resp, ["ok"] * 20)
        self.assertEqual(len(executed), main._MAX_AGENT_TOOL_ROUNDS)
        self.assertEqual(llm.call_count, main._MAX_AGENT_TOOL_ROUNDS + 2)
        run = json.loads(self._run_files()[0].read_text(encoding="utf-8"))
        self.assertEqual(run["status"], "max_rounds")
        self.assertEqual(run["final_reply"], "Nach sechs Runden ist noch offen, Boss.")
        self.assertIsNone(llm.call_args_list[-1].kwargs.get("tools"))


if __name__ == "__main__":
    unittest.main()
