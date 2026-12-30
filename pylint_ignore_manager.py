"""
Verwaltet datei-spezifische Pylint-Ignores
"""

from pathlib import Path
from typing import Dict, List, Set


class PylintIgnoreManager:
    """Verwaltet intelligente Pylint-Ignores."""

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.file_patterns = {
            "test_files": {
                "patterns": ["test_*.py", "*_test.py", "tests/*.py"],
                "ignores": [
                    "missing-docstring",
                    "too-many-public-methods",
                    "protected-access",
                    "attribute-defined-outside-init",
                ],
            },
            "migration_files": {
                "patterns": ["migrations/*.py", "**/migrations/*.py"],
                "ignores": [
                    "invalid-name",
                    "missing-docstring",
                    "unused-argument",
                    "too-few-public-methods",
                ],
            },
            "config_files": {
                "patterns": ["settings.py", "config.py", "conf.py"],
                "ignores": [
                    "invalid-name",
                    "missing-docstring",
                    "too-many-locals",
                    "global-statement",
                ],
            },
        }

    def add_file_ignores(self) -> Dict[str, List[str]]:
        """Fügt datei-spezifische Ignores hinzu."""
        files_modified = {}
        for py_file in self.project_path.rglob("*.py"):
            ignores_to_add = self._get_ignores_for_file(py_file)
            if ignores_to_add:
                self._add_ignores_to_file(py_file, ignores_to_add)
                files_modified[str(py_file)] = ignores_to_add
        return files_modified

    def _get_ignores_for_file(self, file_path: Path) -> List[str]:
        """Bestimmt welche Ignores für eine Datei gelten."""
        ignores = []
        for category, config in self.file_patterns.items():
            for pattern in config["patterns"]:
                if file_path.match(pattern):
                    ignores.extend(config["ignores"])
        return list(set(ignores))

    def _add_ignores_to_file(self, file_path: Path, ignores: List[str]) -> None:
        # TODO: Separate pure logic from side effects
        # TODO: Create pure function for logic
        # TODO: Create side effect handler
        """Fügt Ignores am Anfang der Datei hinzu."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            if "# pylint: disable=" in content:
                return
            ignore_line = f"# pylint: disable={", ".join(ignores)}\n"
            lines = content.split("\n")
            insert_pos = 0
            for i, line in enumerate(lines):
                if line.startswith("#!") or "coding:" in line or "encoding:" in line:
                    insert_pos = i + 1
                else:
                    break
            lines.insert(insert_pos, ignore_line)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))
        except Exception as e:
            print(f"Fehler beim Bearbeiten von {file_path}: {e}")
