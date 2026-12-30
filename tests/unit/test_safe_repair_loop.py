from pathlib import Path

from src.ai.safe_repair_loop import SafeRepairLoop


def _write_repair(root: Path, relative_path: str, content: str) -> bool:
    target = root / relative_path
    target.write_text(content, encoding="utf-8")
    return True


def test_safe_repair_promotes_validated_change(tmp_path):
    project_root = tmp_path / "project"
    project_root.mkdir()
    target = project_root / "src" / "module.py"
    target.parent.mkdir()
    target.write_text("old", encoding="utf-8")

    loop = SafeRepairLoop(project_root)
    outcome = loop.run(
        ["src/module.py"],
        lambda root: _write_repair(root, "src/module.py", "new"),
        lambda root: (root / "src" / "module.py").read_text(encoding="utf-8")
        == "new",
    )

    assert outcome.success
    assert target.read_text(encoding="utf-8") == "new"


def test_safe_repair_rejects_failed_sandbox_validation(tmp_path):
    project_root = tmp_path / "project"
    project_root.mkdir()
    target = project_root / "src" / "module.py"
    target.parent.mkdir()
    target.write_text("old", encoding="utf-8")

    loop = SafeRepairLoop(project_root)
    outcome = loop.run(
        ["src/module.py"],
        lambda root: _write_repair(root, "src/module.py", "bad"),
        lambda root: False,
    )

    assert not outcome.success
    assert outcome.phase == "sandbox_validation"
    assert target.read_text(encoding="utf-8") == "old"


def test_safe_repair_rolls_back_failed_project_validation(tmp_path):
    project_root = tmp_path / "project"
    project_root.mkdir()
    target = project_root / "src" / "module.py"
    target.parent.mkdir()
    target.write_text("old", encoding="utf-8")

    loop = SafeRepairLoop(project_root)
    sandbox_root = loop.sandbox_root

    def validate(root: Path) -> bool:
        return root == sandbox_root

    outcome = loop.run(
        ["src/module.py"],
        lambda root: _write_repair(root, "src/module.py", "new"),
        validate,
    )

    assert not outcome.success
    assert outcome.phase == "project_validation"
    assert outcome.rollback_performed
    assert target.read_text(encoding="utf-8") == "old"
