from pathlib import Path

import pytest

from swarm.agents.executor import ExecutorAgent
from swarm.agents.observer import ObserverAgent
from swarm.types import CodeChange


def _observer(tmp_path: Path) -> ObserverAgent:
    return ObserverAgent(
        metrics_endpoint="http://127.0.0.1:9/metrics",
        log_path=tmp_path / "logs",
        workspace_path=tmp_path,
    )


def test_observer_skips_repetitive_command_with_existing_automation(tmp_path):
    observer = _observer(tmp_path)
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    (scripts / "auto_echo__terminal_capab.py").write_text("# generated", encoding="utf-8")

    assert observer._is_command_already_automated("echo 'Terminal capability test'")
    assert not observer._is_command_already_automated("echo 'something new'")


def test_observer_recognises_existing_make_target(tmp_path):
    observer = _observer(tmp_path)
    (tmp_path / "Makefile").write_text(
        "auto-echo__terminal_capab:\n\tpython3 scripts/auto_echo__terminal_capab.py\n",
        encoding="utf-8",
    )

    assert observer._is_command_already_automated("echo 'Terminal capability test'")


@pytest.mark.asyncio
async def test_executor_does_not_overwrite_existing_added_files(tmp_path):
    executor = ExecutorAgent(workspace_path=tmp_path)
    target = tmp_path / "scripts" / "auto_demo.py"
    target.parent.mkdir(parents=True)
    target.write_text("# existing", encoding="utf-8")

    await executor._apply_change(
        CodeChange(
            file_path="scripts/auto_demo.py",
            action="add",
            code_snippet="# new",
            description="demo",
        )
    )

    assert target.read_text(encoding="utf-8") == "# existing"


@pytest.mark.asyncio
async def test_executor_does_not_duplicate_existing_modify_snippets(tmp_path):
    executor = ExecutorAgent(workspace_path=tmp_path)
    makefile = tmp_path / "Makefile"
    snippet = "\n# Auto-added by Self-Improving Swarm\nauto-demo:\n\tpython3 scripts/auto_demo.py"
    makefile.write_text("all:\n\t@true" + snippet, encoding="utf-8")

    await executor._apply_change(
        CodeChange(
            file_path="Makefile",
            action="modify",
            code_snippet=snippet,
            description="demo",
        )
    )

    assert makefile.read_text(encoding="utf-8").count("auto-demo:") == 1
