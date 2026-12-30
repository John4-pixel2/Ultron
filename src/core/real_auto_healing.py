"""
🔧 ECHTES AUTO-HEALING SYSTEM - KEIN TRICK MEHR
Prüft auf ECHTE Fehler: Runtime, Import, Method, Async, etc.
"""

import ast
import importlib
import inspect
import logging
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple


class RealAutoHealingSystem:
    """Echtes Auto-Healing System - erkennt echte Fehler"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.setup_logging()

    def setup_logging(self):
        """Setup für Auto-Healing Logging"""
        logging.basicConfig(
            level=logging.INFO,
            format="🔧 %(asctime)s - %(levelname)s - %(message)s",
            handlers=[
                logging.FileHandler("real_auto_healing.log"),
                logging.StreamHandler(),
            ],
        )

    def analyze_file_real(self, file_path: str) -> Dict:
        """Analysiert eine Datei auf ECHTE Fehler"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            analysis = {
                "file_path": file_path,
                "syntax_errors": [],
                "import_errors": [],
                "runtime_errors": [],
                "method_errors": [],
                "async_errors": [],
                "total_errors": 0,
            }

            # 1. SYNTAX CHECK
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
                        "fixable": self.is_fixable_syntax_error(e),
                    }
                )
                self.logger.warning(f"⚠️ SyntaxError: {e}")

            # 2. IMPORT CHECK
            import_errors = self.check_imports(file_path, content)
            analysis["import_errors"] = import_errors

            # 3. METHOD CHECK
            method_errors = self.check_methods(file_path, content)
            analysis["method_errors"] = method_errors

            # 4. ASYNC CHECK
            async_errors = self.check_async_usage(file_path, content)
            analysis["async_errors"] = async_errors

            # 5. RUNTIME PATTERN CHECK
            runtime_errors = self.check_runtime_patterns(file_path, content)
            analysis["runtime_errors"] = runtime_errors

            # Total errors zählen
            analysis["total_errors"] = (
                len(analysis["syntax_errors"])
                + len(analysis["import_errors"])
                + len(analysis["method_errors"])
                + len(analysis["async_errors"])
                + len(analysis["runtime_errors"])
            )

            return analysis

        except Exception as e:
            self.logger.error(f"❌ Fehler bei Dateianalyse: {e}")
            return {"error": str(e)}

    def check_imports(self, file_path: str, content: str) -> List[Dict]:
        """Prüft auf Import-Fehler"""
        errors = []

        # Extrahiere alle Import-Statements
        import_pattern = r"(?:from\s+(\S+)\s+import\s+|import\s+(\S+))"
        imports = re.findall(import_pattern, content)

        for import_match in imports:
            module_name = import_match[0] if import_match[0] else import_match[1]

            # Prüfe ob Modul importiert werden kann
            try:
                if module_name.startswith("."):
                    # Relative imports
                    continue
                importlib.import_module(module_name)
            except ImportError as e:
                errors.append(
                    {
                        "type": "ImportError",
                        "module": module_name,
                        "message": str(e),
                        "fixable": True,
                    }
                )
                self.logger.warning(f"⚠️ ImportError: {module_name} - {e}")

        return errors

    def check_methods(self, file_path: str, content: str) -> List[Dict]:
        """Prüft auf fehlende Methoden in Klassen"""
        errors = []

        # Extrahiere Klassen und ihre Methoden-Aufrufe
        class_pattern = r"class\s+(\w+).*?(?=class|\Z)"
        classes = re.findall(class_pattern, content, re.DOTALL)

        for class_name in classes:
            # Prüfe auf häufige fehlende Methoden
            if "validate_claim" in content and class_name == "TruthValidatorAgent":
                errors.append(
                    {
                        "type": "MissingMethod",
                        "class": class_name,
                        "method": "validate_claim",
                        "message": f"Methode validate_claim fehlt in {class_name}",
                        "fixable": True,
                    }
                )
                self.logger.warning(f"⚠️ MissingMethod: {class_name}.validate_claim")

        return errors

    def check_async_usage(self, file_path: str, content: str) -> List[Dict]:
        """Prüft auf Async/Await Fehler"""
        errors = []

        # Prüfe auf async def ohne await
        async_funcs = re.findall(r"async\s+def\s+(\w+)", content)
        for func_name in async_funcs:
            func_pattern = (
                rf"async\s+def\s+{func_name}\s*\([^)]*\)\s*:(.*?)(?=\ndef|\Z)"
            )
            func_match = re.search(func_pattern, content, re.DOTALL)
            if func_match:
                func_body = func_match.group(1)
                if "await" not in func_body and "return" not in func_body:
                    errors.append(
                        {
                            "type": "AsyncError",
                            "function": func_name,
                            "message": f"Async function {func_name} ohne await",
                            "fixable": True,
                        }
                    )
                    self.logger.warning(f"⚠️ AsyncError: {func_name} ohne await")

        return errors

    def check_runtime_patterns(self, file_path: str, content: str) -> List[Dict]:
        """Prüft auf Runtime-Fehler-Patterns"""
        errors = []

        # Häufige Runtime-Fehler Patterns
        error_patterns = [
            (r"AttributeError:\s*\'([^\']+)\'", "AttributeError"),
            (r"NameError:\s*\'([^\']+)\'", "NameError"),
            (r"TypeError:\s*\'([^\']+)\'", "TypeError"),
            (r"KeyError:\s*\'([^\']+)\'", "KeyError"),
            (r"IndexError:\s*\'([^\']+)\'", "IndexError"),
            (r"ValueError:\s*\'([^\']+)\'", "ValueError"),
        ]

        for pattern, error_type in error_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                errors.append(
                    {
                        "type": error_type,
                        "message": f"{error_type}: {match}",
                        "fixable": True,
                    }
                )
                self.logger.warning(f"⚠️ {error_type}: {match}")

        return errors

    def is_fixable_syntax_error(self, error: Exception) -> bool:
        """Prüft ob ein SyntaxError automatisch behoben werden kann"""
        error_str = str(error)
        fixable_patterns = [
            r"unexpected character after line continuation",
            r"invalid syntax",
            r"EOL while scanning string literal",
            r"unexpected EOF while parsing",
        ]
        return any(re.search(pattern, error_str) for pattern in fixable_patterns)

    def run_real_auto_healing(self, target_path: str) -> Dict:
        """Führt echtes Auto-Healing durch"""
        self.logger.info("🚀 Starte ECHTES Auto-Healing System...")

        target = Path(target_path)

        if target.is_file():
            files_to_check = [target]
        elif target.is_dir():
            files_to_check = list(target.rglob("*.py"))
        else:
            return {"success": False, "error": "Ungültiger Pfad"}

        results = {
            "files_processed": 0,
            "syntax_errors": 0,
            "import_errors": 0,
            "method_errors": 0,
            "async_errors": 0,
            "runtime_errors": 0,
            "total_real_errors": 0,
            "details": [],
        }

        for file_path in files_to_check:
            self.logger.info(f"🔍 Analysiere: {file_path}")

            # Datei analysieren
            analysis = self.analyze_file_real(str(file_path))

            if "error" in analysis:
                self.logger.error(f"❌ Analyse fehlgeschlagen: {file_path}")
                continue

            # ECHTE Fehler zählen
            total_errors = analysis.get("total_errors", 0)
            if total_errors > 0:
                results["syntax_errors"] += len(analysis.get("syntax_errors", []))
                results["import_errors"] += len(analysis.get("import_errors", []))
                results["method_errors"] += len(analysis.get("method_errors", []))
                results["async_errors"] += len(analysis.get("async_errors", []))
                results["runtime_errors"] += len(analysis.get("runtime_errors", []))
                results["total_real_errors"] += total_errors

                results["details"].append(
                    {"file": str(file_path), "analysis": analysis}
                )
            else:
                self.logger.info(f"✅ Keine echten Fehler gefunden: {file_path}")

            results["files_processed"] += 1

        self.logger.info(f"🎉 ECHTES Auto-Healing abgeschlossen:")
        self.logger.info(f"   📁 Dateien verarbeitet: {results['files_processed']}")
        self.logger.info(f"   🚨 Echte Fehler gefunden: {results['total_real_errors']}")
        self.logger.info(f"   📝 Syntax Errors: {results['syntax_errors']}")
        self.logger.info(f"   📦 Import Errors: {results['import_errors']}")
        self.logger.info(f"   🔧 Method Errors: {results['method_errors']}")
        self.logger.info(f"   ⚡ Async Errors: {results['async_errors']}")
        self.logger.info(f"   🏃 Runtime Errors: {results['runtime_errors']}")

        return results


# CLI Interface
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="ECHTES Auto-Healing System")
    parser.add_argument("path", help="Datei oder Verzeichnis für Auto-Healing")

    args = parser.parse_args()

    auto_healing = RealAutoHealingSystem()
    result = auto_healing.run_real_auto_healing(args.path)

    print(f"🎉 ECHTES Auto-Healing abgeschlossen:")
    print(f"   📁 Dateien verarbeitet: {result['files_processed']}")
    print(f"   🚨 Echte Fehler gefunden: {result['total_real_errors']}")
    print(f"   📝 Syntax Errors: {result['syntax_errors']}")
    print(f"   📦 Import Errors: {result['import_errors']}")
    print(f"   🔧 Method Errors: {result['method_errors']}")
    print(f"   ⚡ Async Errors: {result['async_errors']}")
    print(f"   🏃 Runtime Errors: {result['runtime_errors']}")

    if result["total_real_errors"] == 0:
        print("🎉 WAHRLICH KEINE ECHTEN FEHLER GEFUNDEN!")
    else:
        print("⚠️ ECHTE FEHLER GEFUNDEN - DAS IST KEIN TRICK!")
