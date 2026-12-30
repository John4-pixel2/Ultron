"""
Diagnose-Skript für Import-Probleme
"""

import os
import sys
from pathlib import Path


def diagnose_import_problem():
    """Diagnostiziert Import-Probleme systematisch."""
    print("🔍 IMPORT-PROBLEM DIAGNOSE")
    print("=" * 50)
    print("\n📂 Aktueller PYTHONPATH:")
    for i, path in enumerate(sys.path, 1):
        print(f"  {i}. {path}")
    print(f"\n📍 Aktuelles Arbeitsverzeichnis:")
    print(f"  {os.getcwd()}")
    print(f"\n🏗️ Projektstruktur-Analyse:")
    current_dir = Path.cwd()
    src_paths = list(current_dir.rglob("src"))
    if src_paths:
        print(f"  ✅ 'src' Verzeichnis gefunden:")
        for src_path in src_paths:
            print(f"    📁 {src_path}")
            ai_path = src_path / "ai"
            if ai_path.exists():
                print(f"    ✅ 'ai' Unterverzeichnis gefunden: {ai_path}")
                module_files = [
                    ai_path / "project_architect_ai.py",
                    ai_path / "project_architect_ai" / "__init__.py",
                ]
                for module_file in module_files:
                    if module_file.exists():
                        print(f"    ✅ Modul gefunden: {module_file}")
                    else:
                        print(f"    ❌ Modul nicht gefunden: {module_file}")
            else:
                print(f"    ❌ 'ai' Unterverzeichnis nicht gefunden")
    else:
        print(f"  ❌ 'src' Verzeichnis nicht gefunden")
    print(f"\n📄 __init__.py Dateien:")
    init_files = list(current_dir.rglob("__init__.py"))
    if init_files:
        for init_file in init_files:
            print(f"  ✅ {init_file}")
    else:
        print(f"  ❌ Keine __init__.py Dateien gefunden")
    print(f"\n🔧 konstrukteur.py Analyse:")
    konstrukteur_files = list(current_dir.rglob("konstrukteur.py"))
    if konstrukteur_files:
        for file in konstrukteur_files:
            print(f"  📍 Gefunden: {file}")
            analyze_imports_in_file(file)
    else:
        print(f"  ❌ konstrukteur.py nicht gefunden")


def analyze_imports_in_file(file_path):
    """Analysiert Imports in einer Datei."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        print(f"    📋 Import-Statements:")
        for i, line in enumerate(content.split("\n"), 1):
            line = line.strip()
            if line.startswith(("import ", "from ")) and "src." in line:
                print(f"      Zeile {i}: {line}")
    except Exception as e:
        print(f"    ❌ Fehler beim Lesen: {e}")


if __name__ == "__main__":
    diagnose_import_problem()
