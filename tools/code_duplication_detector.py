#!/usr/bin/env python3
"""
Code Duplication Detector - Primary Mission Tool
"""

import ast
import hashlib
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

# Add project root to path to import utils
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.utils.cli_runner import CLIRunner


class CodeDuplicationDetector:
    def __init__(self, workspace_path: Path):
        self.workspace_path = workspace_path
        self.duplicates = {"identical_files": [], "similar_functions": []}

    def analyze_project(self) -> Dict:
        print("🔍 Analyzing project for code duplication...")

        python_files = self._find_python_files()
        print(f"📁 Found {len(python_files)} Python files")

        self._find_identical_files(python_files)
        self._analyze_functions(python_files)

        return self._generate_report()

    def _find_python_files(self) -> List[Path]:
        files = []
        for filepath in self.workspace_path.rglob("*.py"):
            if any(
                skip in str(filepath)
                for skip in [".venv", "__pycache__", "site-packages", "_backups"]
            ):
                continue
            files.append(filepath)
        return files

    def _find_identical_files(self, files: List[Path]):
        print("🔍 Checking for identical files...")

        file_hashes = defaultdict(list)

        for filepath in files:
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()

                file_hash = hashlib.md5(content.encode()).hexdigest()
                file_hashes[file_hash].append(filepath)

            except Exception as e:
                print(f"Error reading {filepath}: {e}")

        for file_hash, file_list in file_hashes.items():
            if len(file_list) > 1:
                self.duplicates["identical_files"].append(
                    {"files": file_list, "count": len(file_list)}
                )

    def _analyze_functions(self, files: List[Path]):
        print("🔍 Analyzing function duplications...")

        function_signatures = defaultdict(list)

        for filepath in files:
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()

                tree = ast.parse(content)

                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef):
                        func_name = node.name
                        func_args = [arg.arg for arg in node.args.args]
                        signature = f"{func_name}({', '.join(func_args)})"

                        function_signatures[signature].append(
                            {
                                "file": filepath,
                                "function": func_name,
                                "line": node.lineno,
                            }
                        )

            except Exception as e:
                print(f"Error analyzing functions in {filepath}: {e}")

        for signature, func_list in function_signatures.items():
            if len(func_list) > 1:
                self.duplicates["similar_functions"].append(
                    {
                        "signature": signature,
                        "functions": func_list,
                        "count": len(func_list),
                    }
                )

    def _generate_report(self) -> Dict:
        print("📊 Generating duplication report...")

        total_duplicates = len(self.duplicates["identical_files"]) + len(
            self.duplicates["similar_functions"]
        )

        return {
            "summary": {
                "total_duplicate_groups": total_duplicates,
                "identical_files": len(self.duplicates["identical_files"]),
                "similar_functions": len(self.duplicates["similar_functions"]),
            },
            "details": self.duplicates,
        }


def run_detector(args, project_root: Path):
    detector = CodeDuplicationDetector(project_root)
    report = detector.analyze_project()

    print("\n" + "=" * 60)
    print("📊 DUPLICATION ANALYSIS RESULTS")
    print("=" * 60)

    summary = report["summary"]
    print(f"📈 Summary:")
    print(f"   Total Duplicate Groups: {summary['total_duplicate_groups']}")
    print(f"   Identical Files: {summary['identical_files']}")
    print(f"   Similar Functions: {summary['similar_functions']}")

    details = report["details"]

    if details["identical_files"]:
        print(f"\n📁 Identical Files:")
        for dup in details["identical_files"]:
            print(f"   {dup['count']} identical files:")
            for file in dup["files"]:
                print(f"     - {file}")

    if details["similar_functions"]:
        print(f"\n🔧 Similar Functions:")
        for dup in details["similar_functions"][:5]:
            print(f"   '{dup['signature']}' appears {dup['count']} times:")
            for func in dup["functions"]:
                print(f"     - {func['file']}:{func['line']}")

    if summary["total_duplicate_groups"] == 0:
        print("\n✅ No significant code duplication found!")
    else:
        print(
            f"\n💡 Consider refactoring {summary['total_duplicate_groups']} duplicate groups"
        )


if __name__ == "__main__":
    runner = CLIRunner(description="Code Duplication Detector")
    runner.run(run_detector)
