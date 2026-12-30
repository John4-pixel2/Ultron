"""
Korrigiert Projektstruktur für korrekte Imports
"""

import shutil
from pathlib import Path


def fix_project_structure():
    """Korrigiert die Projektstruktur."""
    project_root = Path.cwd()
    print(f"🏗️ Korrigiere Projektstruktur in: {project_root}")
    create_missing_init_files(project_root)
    fix_src_structure(project_root)
    create_setup_py(project_root)
    print("✅ Projektstruktur korrigiert!")


def create_missing_init_files(project_root):
    """Erstellt fehlende __init__.py Dateien."""
    print("\n📄 Erstelle __init__.py Dateien...")
    directories_needing_init = ["src", "src/ai", "src/utils", "src/core", "tests"]
    for dir_path in directories_needing_init:
        full_path = project_root / dir_path
        init_file = full_path / "__init__.py"
        if full_path.exists() and (not init_file.exists()):
            init_file.write_text('"""Package initialization."""\n')
            print(f"  ✅ Erstellt: {init_file}")
        elif full_path.exists():
            print(f"  ✓ Bereits vorhanden: {init_file}")
        else:
            print(f"  ⚠️ Verzeichnis nicht gefunden: {full_path}")


def fix_src_structure(project_root):
    """Überprüft und korrigiert src-Verzeichnis-Struktur."""
    print("\n🏗️ Überprüfe src-Struktur...")
    src_path = project_root / "src"
    if not src_path.exists():
        print("  📁 Erstelle src-Verzeichnis...")
        src_path.mkdir()
        (src_path / "__init__.py").write_text('"""Source package."""\n')
    ai_path = src_path / "ai"
    if not ai_path.exists():
        print("  📁 Erstelle ai-Verzeichnis...")
        ai_path.mkdir()
        (ai_path / "__init__.py").write_text('"""AI modules."""\n')
    possible_locations = [
        project_root / "project_architect_ai.py",
        project_root / "ai" / "project_architect_ai.py",
        project_root / "src" / "project_architect_ai.py",
    ]
    target_location = ai_path / "project_architect_ai.py"
    for location in possible_locations:
        if location.exists() and location != target_location:
            print(f"  📦 Verschiebe {location} nach {target_location}")
            shutil.move(str(location), str(target_location))
            break
    else:
        if not target_location.exists():
            print(
                f"  ⚠️ project_architect_ai.py nicht gefunden. Erstelle Platzhalter..."
            )
            create_placeholder_module(target_location)


def create_placeholder_module(file_path):
    """Erstellt Platzhalter-Modul."""
    placeholder_content = '"""\nProject Architect AI Module\n\nDieses Modul wurde automatisch als Platzhalter erstellt.\nBitte implementiere die gewünschte Funktionalität.\n"""\n\nclass ProjectArchitectAI:\n    """Hauptklasse für Project Architect AI."""\n\n    def __init__(self):\n        """Initialisiert Project Architect AI."""\n        self.name = "Project Architect AI"\n        self.version = "1.0.0"\n\n    def analyze_project(self, project_path: str):\n        """Analysiert Projekt-Struktur."""\n        print(f"Analysiere Projekt: {project_path}")\n        # TODO: Implementiere Projekt-Analyse\n        return {"status": "placeholder"}\n\n    def generate_architecture(self, requirements: dict):\n        """Generiert Projekt-Architektur."""\n        print("Generiere Architektur...")\n        # TODO: Implementiere Architektur-Generierung\n        return {"architecture": "placeholder"}\n\n# Standardinstanz für einfachen Import\narchitect = ProjectArchitectAI()\n\ndef main():\n    """Hauptfunktion für direkten Aufruf."""\n    print("Project Architect AI - Platzhalter-Implementation")\n    print("Bitte implementiere die gewünschte Funktionalität.")\n\nif __name__ == "__main__":\n    main()\n'
    file_path.write_text(placeholder_content)
    print(f"  ✅ Platzhalter erstellt: {file_path}")


def create_setup_py(project_root):
    """Erstellt setup.py für entwicklungsinstallation."""
    setup_py_content = '"""\nSetup-Skript für PythonProject10\n"""\n\nfrom setuptools import setup, find_packages\n\nsetup(\n    name="pythonproject10",\n    version="1.0.0",\n    description="PythonProject10 - AI-powered project management",\n    packages=find_packages(),\n    python_requires=">=3.8",\n    install_requires=[\n        # Füge hier deine Dependencies hinzu\n    ],\n    extras_require={\n        "dev": [\n            "pytest",\n            "pylint",\n            "black",\n            "isort"\n        ]\n    }\n)\n'
    setup_file = project_root / "setup.py"
    if not setup_file.exists():
        setup_file.write_text(setup_py_content)
        print(f"  ✅ setup.py erstellt: {setup_file}")


if __name__ == "__main__":
    fix_project_structure()
