"""
Korrigierte Version von konstrukteur.py mit robusten Imports
"""

import os
import sys
from pathlib import Path


def setup_python_path():
    """Konfiguriert Python-Pfad dynamisch."""
    current_file = Path(__file__).resolve()
    project_root = current_file.parent
    src_path = None
    for parent in [project_root] + list(project_root.parents):
        potential_src = parent / "src"
        if potential_src.exists():
            src_path = parent
            break
    if src_path and str(src_path) not in sys.path:
        sys.path.insert(0, str(src_path))
        print(f"✅ Python-Pfad erweitert: {src_path}")
    return src_path


def safe_import_project_architect():
    """Importiert project_architect_ai mit Fallback-Strategien."""
    try:
        from src.ai.project_architect_ai import ProjectArchitectAI

        print("✅ Import erfolgreich: src.ai.project_architect_ai")
        return ProjectArchitectAI
    except ImportError as e:
        print(f"⚠️ Standard-Import fehlgeschlagen: {e}")
    try:
        from ai.project_architect_ai import ProjectArchitectAI

        print("✅ Import erfolgreich: ai.project_architect_ai")
        return ProjectArchitectAI
    except ImportError as e:
        print(f"⚠️ Relativer Import fehlgeschlagen: {e}")
    try:
        import project_architect_ai

        ProjectArchitectAI = getattr(project_architect_ai, "ProjectArchitectAI", None)
        if ProjectArchitectAI:
            print("✅ Import erfolgreich: project_architect_ai")
            return ProjectArchitectAI
    except ImportError as e:
        print(f"⚠️ Direkter Import fehlgeschlagen: {e}")
    try:
        project_root = Path(__file__).parent
        possible_paths = [
            project_root / "src" / "ai" / "project_architect_ai.py",
            project_root / "ai" / "project_architect_ai.py",
            project_root / "project_architect_ai.py",
        ]
        for module_path in possible_paths:
            if module_path.exists():
                spec = importlib.util.spec_from_file_location(
                    "project_architect_ai", module_path
                )
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                ProjectArchitectAI = getattr(module, "ProjectArchitectAI", None)
                if ProjectArchitectAI:
                    print(f"✅ Dynamischer Import erfolgreich: {module_path}")
                    return ProjectArchitectAI
    except Exception as e:
        print(f"⚠️ Dynamischer Import fehlgeschlagen: {e}")
    print("⚠️ Alle Import-Strategien fehlgeschlagen. Verwende Mock-Implementation.")
    return create_mock_project_architect()


def create_mock_project_architect():
    """Erstellt Mock-Implementation als Fallback."""

    class MockProjectArchitectAI:
        """Mock-Implementation für ProjectArchitectAI."""

        def __init__(self):
            self.name = "Mock Project Architect AI"
            print("⚠️ Verwende Mock-Implementation. Bitte korrigiere Import-Probleme.")

        def analyze_project(self, project_path):
            print(f"Mock: Analysiere Projekt {project_path}")
            return {"status": "mock", "message": "Mock-Implementation aktiv"}

        def generate_architecture(self, requirements):
            print("Mock: Generiere Architektur")
            return {"architecture": "mock", "message": "Mock-Implementation aktiv"}

    return MockProjectArchitectAI


class Konstrukteur:
    """Hauptklasse für Projekt-Konstruktion."""

    def __init__(self):
        """Initialisiert Konstrukteur."""
        setup_python_path()
        ProjectArchitectAI = safe_import_project_architect()
        self.architect = ProjectArchitectAI()
        print("✅ Konstrukteur initialisiert")

    def construct_project(self, project_name: str, requirements: dict):
        """Konstruiert neues Projekt."""
        print(f"🏗️ Konstruiere Projekt: {project_name}")
        try:
            analysis = self.architect.analyze_project(project_name)
            print(f"📊 Analyse: {analysis}")
            architecture = self.architect.generate_architecture(requirements)
            print(f"🏛️ Architektur: {architecture}")
            self._create_project_structure(project_name, architecture)
            print(f"✅ Projekt '{project_name}' erfolgreich konstruiert!")
            return True
        except Exception as e:
            print(f"❌ Fehler beim Konstruieren: {e}")
            return False

    def _create_project_structure(self, project_name: str, architecture: dict):
        """Erstellt Projekt-Struktur basierend auf Architektur."""
        project_path = Path(project_name)
        if project_path.exists():
            print(f"⚠️ Projekt-Verzeichnis existiert bereits: {project_path}")
            return
        project_path.mkdir()
        (project_path / "src").mkdir()
        (project_path / "tests").mkdir()
        (project_path / "docs").mkdir()
        (project_path / "src" / "__init__.py").write_text("")
        (project_path / "tests" / "__init__.py").write_text("")
        readme_content = f"# {project_name}\n\nAutomatisch generiert von Konstrukteur.\n\n## Architektur\n{architecture}\n\n## Installation\n```bash\npip install -e .\n```\n"
        (project_path / "README.md").write_text(readme_content)
