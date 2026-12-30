"""
Syntax Fixer Tool.

This script attempts to automatically fix common syntax errors like unterminated strings
in specific files.
"""

import ast
from pathlib import Path

PROBLEMATIC_FILES = [
    "pylint_fixes.py",
    "tools/working_swarm.py",
    "tools/simple_swarm_runner.py",
    "src/ai_swarm_supervisor/code_healing_swarm.py",
]


def fix_unterminated_string(filepath: Path):
    print(f"🔧 Attempting to fix {filepath}...")

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        # Try parsing first
        try:
            ast.parse(content)
            print(f"✅ {filepath} is already valid.")
            return
        except SyntaxError as e:
            print(f"❌ Syntax Error: {e}")

        # Attempt fix: Remove trailing quotes if they exist and are unclosed
        # Or add closing quotes if missing.

        # Strategy 1: If it ends with """, try removing it (common copy-paste error)
        if content.strip().endswith('"""'):
            print("  Strategy 1: Removing trailing triple quotes...")
            new_content = content.strip()[:-3].strip()
            try:
                ast.parse(new_content)
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(new_content)
                print(f"  ✅ Fixed by removing trailing quotes!")
                return
            except SyntaxError:
                pass

        # Strategy 2: If it ends with ", try removing it
        if content.strip().endswith('"'):
            print("  Strategy 2: Removing trailing single quote...")
            new_content = content.strip()[:-1].strip()
            try:
                ast.parse(new_content)
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(new_content)
                print(f"  ✅ Fixed by removing trailing quote!")
                return
            except SyntaxError:
                pass

        # Strategy 3: Try appending """ (if it was cut off)
        print("  Strategy 3: Appending triple quotes...")
        new_content = content + '\n"""'
        try:
            ast.parse(new_content)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(new_content)
            print(f"  ✅ Fixed by appending triple quotes!")
            return
        except SyntaxError:
            pass

        print(f"⚠️ Could not automatically fix {filepath}")

    except Exception as e:
        print(f"Error processing {filepath}: {e}")


if __name__ == "__main__":
    project_root = Path(".")
    for filename in PROBLEMATIC_FILES:
        filepath = project_root / filename
        if filepath.exists():
            fix_unterminated_string(filepath)
        else:
            print(f"File not found: {filepath}")
