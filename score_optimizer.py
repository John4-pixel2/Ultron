"""
Optimiert Pylint-Score durch gezielte Refactorings
"""

import ast
import hashlib
import re
import subprocess
from pathlib import Path
from typing import Dict, List, Set


class ScoreOptimizer:
    """Optimiert Pylint-Score durch gezielte Maßnahmen."""

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.high_impact_fixes = {
            "unused_imports": 5,
            "unused_variables": 3,
            "code_duplicates": 10,
            "complex_functions": 8,
            "missing_docstrings": 2,
            "naming_conventions": 1,
        }
        self.exclude_dirs = {
            "__pycache__",
            ".venv",
            "venv",
            "env",
            "ENV",
            ".git",
            ".idea",
            ".vscode",
            ".sandbox",
            "node_modules",
            ".pytest_cache",
            "dist",
            "build",
            "*.egg-info",
        }

    def _should_skip_path(self, path: Path) -> bool:
        return any((part in self.exclude_dirs for part in path.parts))

    def _extract_imports(self, tree: ast.AST) -> List[Dict[str, str]]:
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(
                        {
                            "name": alias.asname or alias.name,
                            "statement": ast.unparse(node),
                            "line": node.lineno,
                        }
                    )
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    imports.append(
                        {
                            "name": alias.asname or alias.name,
                            "statement": ast.unparse(node),
                            "line": node.lineno,
                        }
                    )
        return imports

    def _extract_used_names(self, tree: ast.AST) -> Set[str]:
        used_names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                used_names.add(node.id)
        return used_names

    def _hash_function(self, node: ast.FunctionDef) -> str:
        body_source = ast.unparse(node.body)
        normalized_source = re.sub("\\s+", " ", body_source)
        return hashlib.sha256(normalized_source.encode("utf-8")).hexdigest()

    def analyze_score_potential(self) -> Dict[str, int]:
        potential = {}
        unused_imports = self._find_unused_imports()
        potential["unused_imports"] = (
            len(unused_imports) * self.high_impact_fixes["unused_imports"]
        )
        duplicates = self._find_code_duplicates()
        potential["code_duplicates"] = (
            len(duplicates) * self.high_impact_fixes["code_duplicates"]
        )
        complex_funcs = self._find_complex_functions()
        potential["complex_functions"] = (
            len(complex_funcs) * self.high_impact_fixes["complex_functions"]
        )
        return potential

    def _analyze_file(self, py_file: Path, analysis_func):
        try:
            with open(py_file, "r", encoding="utf-8") as f:
                content = f.read()
            tree = ast.parse(content)
            return analysis_func(tree, py_file)
        except (SyntaxError, ValueError, TypeError, UnicodeDecodeError) as e:
            return None
        except Exception as e:
            return None

    def _process_files_with_progress(self, analysis_name: str, analysis_func):
        results = []
        files_to_process = [
            f for f in self.project_path.rglob("*.py") if not self._should_skip_path(f)
        ]
        total_files = len(files_to_process)
        print(
            f"[ScoreOptimizer] Starting {analysis_name}: Analyzing {total_files} files..."
        )
        for i, py_file in enumerate(files_to_process):
            if (i + 1) % 50 == 0:
                print(f"[ScoreOptimizer] ...analyzed {i + 1}/{total_files} files...")
            result = self._analyze_file(py_file, analysis_func)
            if result:
                results.extend(result if isinstance(result, list) else [result])
        print(f"[ScoreOptimizer] Finished {analysis_name}.")
        return results

    def _find_unused_imports(self) -> List[Dict[str, str]]:

        def analysis(tree, py_file):
            file_unused = []
            imports = self._extract_imports(tree)
            used_names = self._extract_used_names(tree)
            defined_names = {
                node.name
                for node in ast.walk(tree)
                if isinstance(node, (ast.FunctionDef, ast.ClassDef))
            }
            for imp in imports:
                if imp["name"] not in used_names and imp["name"] not in defined_names:
                    imp["file"] = str(py_file)
                    file_unused.append(imp)
            return file_unused

        return self._process_files_with_progress("Unused Imports", analysis)

    def _find_code_duplicates(self) -> List[Dict[str, str]]:
        all_funcs = []

        def analysis(tree, py_file):
            file_funcs = []
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    func_hash = self._hash_function(node)
                    file_funcs.append(
                        {
                            "hash": func_hash,
                            "location": f"{py_file}:{node.lineno}",
                            "name": node.name,
                        }
                    )
            return file_funcs

        files_to_process = [
            f for f in self.project_path.rglob("*.py") if not self._should_skip_path(f)
        ]
        total_files = len(files_to_process)
        print(
            f"[ScoreOptimizer] Starting Code Duplicates (Stage 1/2): Analyzing {total_files} files..."
        )
        for i, py_file in enumerate(files_to_process):
            if (i + 1) % 50 == 0:
                print(f"[ScoreOptimizer] ...analyzed {i + 1}/{total_files} files...")
            result = self._analyze_file(py_file, analysis)
            if result:
                all_funcs.extend(result)
        print("[ScoreOptimizer] Finished Stage 1/2. Now finding duplicates...")
        duplicates = []
        seen_hashes = {}
        for func in all_funcs:
            if func["hash"] in seen_hashes:
                duplicates.append(
                    {
                        "original": seen_hashes[func["hash"]],
                        "duplicate": func["location"],
                        "function": func["name"],
                    }
                )
            else:
                seen_hashes[func["hash"]] = func["location"]
        print("[ScoreOptimizer] Finished Code Duplicates.")
        return duplicates

    def _find_complex_functions(self) -> List[Dict[str, any]]:

        def analysis(tree, py_file):
            file_complex = []
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    complexity = self._calculate_complexity(node)
                    if complexity > 10:
                        file_complex.append(
                            {
                                "file": str(py_file),
                                "function": node.name,
                                "line": node.lineno,
                                "complexity": complexity,
                            }
                        )
            return file_complex

        return self._process_files_with_progress("Complex Functions", analysis)

    def _calculate_complexity(self, node: ast.FunctionDef) -> int:
        complexity = 1
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.ExceptHandler)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
        return complexity

    def generate_refactoring_plan(self) -> Dict[str, List[str]]:
        print("[ScoreOptimizer] Generating strategic refactoring plan...")
        potential = self.analyze_score_potential()
        sorted_fixes = sorted(potential.items(), key=lambda x: x[1], reverse=True)
        plan = {"week_2": [], "week_3": [], "month_2": []}
        for fix_type, score_potential in sorted_fixes:
            if score_potential > 0:
                if score_potential > 50:
                    plan["week_2"].append(
                        f"{fix_type}: {score_potential} Punkte Potenzial"
                    )
                elif score_potential > 20:
                    plan["week_3"].append(
                        f"{fix_type}: {score_potential} Punkte Potenzial"
                    )
                else:
                    plan["month_2"].append(
                        f"{fix_type}: {score_potential} Punkte Potenzial"
                    )
        print("[ScoreOptimizer] Strategic plan generated.")
        return plan
