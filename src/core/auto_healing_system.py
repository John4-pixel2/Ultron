"""
🔧 AUTO-HEALING SYSTEM - ECHTE ZERO PAIN DEVELOPMENT
Implementiert automatische Fehlererkennung und -behebung
"""

import ast
import logging
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple


class AutoHealingSystem:
    """Automatische Fehlererkennung und -behebung für Zero Pain Development"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.setup_logging()

        # Häufige Fehler-Patterns
        self.error_patterns = {
            "syntax_error": {
                "escape_character": r'".*?".*?\\"',
                "fstring_escape": r'f\'.*?".*?\\\\".*?\\"',
                "missing_colon": r":$",
                "indentation_error": r"^\s+",
                "unclosed_bracket": r"[\(\{]",
            },
            "import_error": {
                "missing_import": r"ModuleNotFoundError",
                "relative_import": r"from \.\.",
                "circular_import": r"ImportError.*circular",
            },
            "runtime_error": {
                "name_error": r"NameError",
                "type_error": r"TypeError",
                "attribute_error": r"AttributeError",
            },
        }

        # Auto-Fix Patterns
        self.fix_patterns = {
            "escape_character": {
                "pattern": r'"(.*?)"',
                "replacement": r'"\1"',
                "description": "Escape-Character im String entfernt",
            },
            "fstring_escape": {
                "pattern": r'f\'(.*?)\\\\"(.*?)\\\\"(.*?)\'',
                "replacement": r'f"\1\2\3"',
                "description": "F-String Escape-Character korrigiert",
            },
            "missing_import": {
                "pattern": r"ModuleNotFoundError: No module named \'([^\']+)\'",
                "replacement": r"import \1",
                "description": "Fehlenden Import hinzugefügt",
            },
        }

    def setup_logging(self):
        """Setup für Auto-Healing Logging"""
        logging.basicConfig(
            level=logging.INFO,
            format="🔧 %(asctime)s - %(levelname)s - %(message)s",
            handlers=[logging.FileHandler("auto_healing.log"), logging.StreamHandler()],
        )

    def analyze_file(self, file_path: str) -> Dict:
        """Analysiert eine Datei auf potenzielle Fehler"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            analysis = {
                "file_path": file_path,
                "syntax_errors": [],
                "import_errors": [],
                "runtime_errors": [],
                "warnings": [],
                "fixes_applied": [],
            }

            # Syntax-Check mit AST
            try:
                ast.parse(content)
                self.logger.info(f"✅ Syntax-Check bestanden: {file_path}")
            except SyntaxError as e:
                analysis["syntax_errors"].append(
                    {
                        "type": "SyntaxError",
                        "line": e.lineno,
                        "column": e.offset,
                        "message": str(e),
                        "auto_fixable": self.is_auto_fixable(e),
                    }
                )

            # Pattern-Matching für häufige Fehler
            for line_num, line in enumerate(content.split("\n"), 1):
                for error_type, patterns in self.error_patterns.items():
                    for pattern_name, pattern in patterns.items():
                        if re.search(pattern, line):
                            analysis[f"{error_type}s"].append(
                                {
                                    "type": f"{error_type}_{pattern_name}",
                                    "line": line_num,
                                    "content": line.strip(),
                                    "pattern": pattern,
                                    "auto_fixable": True,
                                }
                            )

            return analysis

        except Exception as e:
            self.logger.error(f"❌ Fehler bei Dateianalyse: {e}")
            return {"error": str(e)}

    def is_auto_fixable(self, error: Exception) -> bool:
        """Prüft ob ein Fehler automatisch behoben werden kann"""
        error_str = str(error)

        # Auto-fixable Fehler
        auto_fixable_patterns = [
            r"unexpected character after line continuation",
            r"invalid syntax",
            r"EOL while scanning string literal",
            r"unexpected EOF while parsing",
        ]

        return any(re.search(pattern, error_str) for pattern in auto_fixable_patterns)

    def auto_fix_file(self, file_path: str, analysis: Dict) -> Dict:
        """Automatische Fehlerbehebung für eine Datei"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            original_content = content
            fixes_applied = []

            # SyntaxErrors beheben
            for error in analysis.get("syntax_errors", []):
                if error.get("auto_fixable"):
                    fix_result = self.fix_syntax_error(content, error)
                    if fix_result["success"]:
                        content = fix_result["content"]
                        fixes_applied.append(fix_result["description"])

            # Pattern-Fehler beheben
            for error_type in ["syntax_errors", "import_errors", "runtime_errors"]:
                for error in analysis.get(error_type, []):
                    if error.get("auto_fixable"):
                        fix_result = self.apply_fix_pattern(content, error)
                        if fix_result["success"]:
                            content = fix_result["content"]
                            fixes_applied.append(fix_result["description"])

            # Datei speichern wenn Änderungen
            if content != original_content:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(content)

                self.logger.info(f"🔧 Auto-Fix angewendet: {file_path}")
                for fix in fixes_applied:
                    self.logger.info(f"   ✅ {fix}")

            return {
                "success": True,
                "fixes_applied": fixes_applied,
                "content_changed": content != original_content,
            }

        except Exception as e:
            self.logger.error(f"❌ Auto-Fix fehlgeschlagen: {e}")
            return {"success": False, "error": str(e)}

    def fix_syntax_error(self, content: str, error: Dict) -> Dict:
        """Spezifische SyntaxError-Fixes"""
        error_line = error.get("line", 1)
        error_message = error.get("message", "")

        lines = content.split("\n")
        if error_line <= len(lines):
            line_content = lines[error_line - 1]

            # Escape-Character Fehler beheben
            if "unexpected character after line continuation" in error_message:
                # Finde und korrigiere escape-character probleme
                fixed_line = re.sub(r'"(.*?)"', r'"\1"', line_content)
                if fixed_line != line_content:
                    lines[error_line - 1] = fixed_line
                    return {
                        "success": True,
                        "content": "\n".join(lines),
                        "description": f"Escape-Character in Zeile {error_line} korrigiert",
                    }

            # F-String Escape-Fehler beheben
            if (
                "f-string" in error_message.lower()
                and "escape" in error_message.lower()
            ):
                fixed_line = re.sub(
                    r'f\'(.*?)\\\\"(.*?)\\\\"(.*?)\'', r'f"\1\2\3"', line_content
                )
                if fixed_line != line_content:
                    lines[error_line - 1] = fixed_line
                    return {
                        "success": True,
                        "content": "\n".join(lines),
                        "description": f"F-String Escape in Zeile {error_line} korrigiert",
                    }

        return {"success": False, "error": "Kein Auto-Fix verfügbar"}

    def apply_fix_pattern(self, content: str, error: Dict) -> Dict:
        """Allgemeine Fix-Patterns anwenden"""
        error_type = error.get("type", "")

        for fix_name, fix_config in self.fix_patterns.items():
            if fix_name in error_type.lower():
                pattern = fix_config["pattern"]
                replacement = fix_config["replacement"]
                description = fix_config["description"]

                if re.search(pattern, content):
                    fixed_content = re.sub(pattern, replacement, content)
                    if fixed_content != content:
                        return {
                            "success": True,
                            "content": fixed_content,
                            "description": description,
                        }

        return {"success": False, "error": "Kein Fix-Pattern gefunden"}

    def validate_fix(self, file_path: str) -> Dict:
        """Validiert ob ein Fix erfolgreich war"""
        try:
            # Syntax-Check
            result = subprocess.run(
                [sys.executable, "-m", "py_compile", file_path],
                capture_output=True,
                text=True,
            )

            return {
                "success": result.returncode == 0,
                "syntax_valid": result.returncode == 0,
                "error_output": result.stderr,
                "stdout": result.stdout,
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def run_auto_healing(self, target_path: str) -> Dict:
        """Führt vollständiges Auto-Healing durch"""
        self.logger.info("🚀 Starte Auto-Healing System...")

        target = Path(target_path)

        if target.is_file():
            files_to_check = [target]
        elif target.is_dir():
            # Python-Dateien finden
            files_to_check = list(target.rglob("*.py"))
        else:
            return {"success": False, "error": "Ungültiger Pfad"}

        results = {
            "files_processed": 0,
            "errors_found": 0,
            "fixes_applied": 0,
            "files_fixed": 0,
            "details": [],
        }

        for file_path in files_to_check:
            self.logger.info(f"🔍 Analysiere: {file_path}")

            # Datei analysieren
            analysis = self.analyze_file(str(file_path))

            if "error" in analysis:
                self.logger.error(f"❌ Analyse fehlgeschlagen: {file_path}")
                continue

            # Fehler zählen
            total_errors = (
                len(analysis.get("syntax_errors", []))
                + len(analysis.get("import_errors", []))
                + len(analysis.get("runtime_errors", []))
            )

            if total_errors > 0:
                results["errors_found"] += total_errors

                # Auto-Fix versuchen
                fix_result = self.auto_fix_file(str(file_path), analysis)

                if fix_result.get("success"):
                    fixes_count = len(fix_result.get("fixes_applied", []))
                    results["fixes_applied"] += fixes_count

                    if fix_result.get("content_changed"):
                        results["files_fixed"] += 1

                        # Validierung
                        validation = self.validate_fix(str(file_path))
                        if validation.get("success"):
                            self.logger.info(
                                f"✅ Auto-Healing erfolgreich: {file_path}"
                            )
                        else:
                            self.logger.error(
                                f"❌ Validierung fehlgeschlagen: {file_path}"
                            )

                results["details"].append(
                    {
                        "file": str(file_path),
                        "analysis": analysis,
                        "fix_result": fix_result,
                    }
                )

            results["files_processed"] += 1

        self.logger.info(f"🎉 Auto-Healing abgeschlossen:")
        self.logger.info(f"   📁 Dateien verarbeitet: {results['files_processed']}")
        self.logger.info(f"   🚨 Fehler gefunden: {results['errors_found']}")
        self.logger.info(f"   🔧 Fixes angewendet: {results['fixes_applied']}")
        self.logger.info(f"   ✅ Dateien repariert: {results['files_fixed']}")

        return results


# Zero Pain Development Interface
class ZeroPainDevelopment:
    """Zero Pain Development Interface mit Auto-Healing"""

    def __init__(self):
        self.auto_healing = AutoHealingSystem()

    def execute_with_auto_healing(self, command: str, file_path: str = None) -> Dict:
        """Führt einen Befehl mit Auto-Healing aus"""
        try:
            # Vorher Auto-Healing durchführen
            if file_path:
                self.auto_healing.run_auto_healing(file_path)

            # Befehl ausführen
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                cwd=Path(file_path).parent if file_path else None,
            )

            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode,
            }

        except Exception as e:
            # Bei Fehlern Auto-Healing versuchen
            if file_path:
                healing_result = self.auto_healing.run_auto_healing(file_path)
                if healing_result.get("files_fixed", 0) > 0:
                    # Erneut versuchen
                    result = subprocess.run(
                        command,
                        shell=True,
                        capture_output=True,
                        text=True,
                        cwd=Path(file_path).parent if file_path else None,
                    )
                    return {
                        "success": result.returncode == 0,
                        "stdout": result.stdout,
                        "stderr": result.stderr,
                        "returncode": result.returncode,
                        "auto_healing_applied": True,
                    }

            return {"success": False, "error": str(e)}


# CLI Interface
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Auto-Healing System für Zero Pain Development"
    )
    parser.add_argument("path", help="Datei oder Verzeichnis für Auto-Healing")
    parser.add_argument(
        "--validate", action="store_true", help="Nur validieren, nicht fixen"
    )

    args = parser.parse_args()

    auto_healing = AutoHealingSystem()

    if args.validate:
        # Nur validieren
        result = auto_healing.analyze_file(args.path)
        print(f"🔍 Analyse-Ergebnis für {args.path}:")
        print(f"   Syntax Errors: {len(result.get('syntax_errors', []))}")
        print(f"   Import Errors: {len(result.get('import_errors', []))}")
        print(f"   Runtime Errors: {len(result.get('runtime_errors', []))}")
    else:
        # Vollständiges Auto-Healing
        result = auto_healing.run_auto_healing(args.path)
        print(f"🎉 Auto-Healing abgeschlossen:")
        print(f"   📁 Dateien verarbeitet: {result['files_processed']}")
        print(f"   🚨 Fehler gefunden: {result['errors_found']}")
        print(f"   🔧 Fixes angewendet: {result['fixes_applied']}")
        print(f"   ✅ Dateien repariert: {result['files_fixed']}")
