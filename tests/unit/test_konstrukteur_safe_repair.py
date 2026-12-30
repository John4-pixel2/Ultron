from pathlib import Path
from unittest.mock import patch

from src.ai.konstrukteur import Konstrukteur


class _KnowledgeManager:
    def __init__(self):
        self.successes = []

    def add_successful_fix(self, **kwargs):
        self.successes.append(kwargs)


def _make_konstrukteur(project_root: Path):
    konstrukteur = Konstrukteur.__new__(Konstrukteur)
    konstrukteur.project_root = project_root
    konstrukteur.sandbox_path = project_root / ".sandbox"
    konstrukteur.knowledge_manager = _KnowledgeManager()
    return konstrukteur


def test_konstrukteur_promotes_candidate_with_safe_repair(tmp_path):
    project_root = tmp_path / "project"
    project_root.mkdir()
    target = project_root / "src" / "module.py"
    target.parent.mkdir()
    target.write_text("old", encoding="utf-8")

    candidate = project_root / ".sandbox" / "src" / "module.py"
    candidate.parent.mkdir(parents=True)
    candidate.write_text("new", encoding="utf-8")

    konstrukteur = _make_konstrukteur(project_root)
    steps = [{"file_path": "src/module.py", "description": "replace value"}]

    with patch(
        "src.utils.test_runner.run_tests_in_sandbox",
        return_value={"passed": True},
    ):
        assert konstrukteur._apply_changes_to_project(steps)

    assert target.read_text(encoding="utf-8") == "new"
    assert len(konstrukteur.knowledge_manager.successes) == 1


def test_konstrukteur_rolls_back_when_project_validation_fails(tmp_path):
    project_root = tmp_path / "project"
    project_root.mkdir()
    target = project_root / "src" / "module.py"
    target.parent.mkdir()
    target.write_text("old", encoding="utf-8")

    candidate = project_root / ".sandbox" / "src" / "module.py"
    candidate.parent.mkdir(parents=True)
    candidate.write_text("new", encoding="utf-8")

    konstrukteur = _make_konstrukteur(project_root)
    steps = [{"file_path": "src/module.py", "description": "replace value"}]

    def validate(test_target: str):
        return {"passed": ".safe_repair_sandbox" in test_target}

    with patch("src.utils.test_runner.run_tests_in_sandbox", side_effect=validate):
        assert not konstrukteur._apply_changes_to_project(steps)

    assert target.read_text(encoding="utf-8") == "old"
    assert konstrukteur.knowledge_manager.successes == []
