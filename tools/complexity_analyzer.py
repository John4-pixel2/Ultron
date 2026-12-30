#!/usr/bin/env python3
"""
Complexity Analyzer.

Scans the project for complex functions using Cyclomatic Complexity metrics.
Identifies candidates for refactoring.
"""
import ast
import json
import sys
from pathlib import Path
from typing import Dict, List

# Add project root to path to import utils
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.utils.cli_runner import CLIRunner


class ComplexityVisitor(ast.NodeVisitor):
    def __init__(self):
        self.functions = []
        self.current_file = ""

    def visit_FunctionDef(self, node):
        complexity = 1  # Base complexity

        # Count branching nodes
        for child in ast.walk(node):
            if isinstance(
                child,
                (ast.If, ast.For, ast.While, ast.ExceptHandler, ast.With, ast.Assert),
            ):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1

        self.functions.append(
            {
                "file": self.current_file,
                "name": node.name,
                "line": node.lineno,
                "complexity": complexity,
            }
        )
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node):
        self.visit_FunctionDef(node)


def analyze_complexity(args, project_root: Path):
    if not args.json:
        print("🧠 Analyzing Code Complexity...")

    visitor = ComplexityVisitor()

    python_files = []
    for filepath in project_root.rglob("*.py"):
        if any(
            skip in str(filepath)
            for skip in [".venv", "__pycache__", "site-packages", "_backups"]
        ):
            continue
        python_files.append(filepath)

    if not args.json:
        print(f"📁 Scanning {len(python_files)} files...")

    for filepath in python_files:
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                source = f.read()

            visitor.current_file = str(filepath.relative_to(project_root))
            tree = ast.parse(source)
            visitor.visit(tree)
        except Exception as e:
            pass

    # Sort by complexity (descending)
    sorted_functions = sorted(
        visitor.functions, key=lambda x: x["complexity"], reverse=True
    )

    if args.json:
        print(json.dumps(sorted_functions, indent=2))
        return

    print("\n" + "=" * 60)
    print("🌪️  TOP 10 MOST COMPLEX FUNCTIONS")
    print("=" * 60)

    for i, func in enumerate(sorted_functions[:10], 1):
        score = func["complexity"]
        # Color code the score
        icon = "🔴" if score > 20 else "🟠" if score > 10 else "🟡"

        print(f"{i}. {icon} Score {score}: {func['name']}")
        print(f"   📍 {func['file']}:{func['line']}")
        print("-" * 40)

    # Calculate average
    if sorted_functions:
        avg_complexity = sum(f["complexity"] for f in sorted_functions) / len(
            sorted_functions
        )
        print(f"\n📊 Average Function Complexity: {avg_complexity:.2f}")

    print("\n💡 Recommendation: Functions with score > 10 should be reviewed.")
    print("💡 Recommendation: Functions with score > 20 MUST be refactored.")


if __name__ == "__main__":
    runner = CLIRunner(description="Code Complexity Analyzer")
    runner.add_argument("--json", action="store_true", help="Output results as JSON")
    runner.run(analyze_complexity)
