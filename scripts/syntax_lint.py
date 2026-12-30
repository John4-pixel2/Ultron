"""
Syntax Lint — CI-Guard gegen SyntaxError-Epidemien.

Scannt alle Projekt-.py-Dateien (mit project_inventory SKIP_DIRS)
und schlägt fehl, wenn Dateien außerhalb der Allowlist nicht parsen.

Allowlist (absichtlich broken):
  - src/experiments/complex_test_file*.py, mvp_menu_v1.py  (Self-Healing Fixtures)
  - _backups/                                            (Backups)

Usage: python scripts/syntax_lint.py   (exit 1 bei Fehlern)
"""
import ast
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_inventory import iter_py_files, PROJECT_ROOT

ALLOWLIST_PREFIXES = (
    "src/experiments/complex_test_file",
    "src/experiments/mvp_menu_v1.py",
    "_backups/",
)


def main() -> int:
    broken = []
    total = 0
    for py in iter_py_files(PROJECT_ROOT):
        total += 1
        rel = str(py.relative_to(PROJECT_ROOT))
        if rel.startswith(ALLOWLIST_PREFIXES):
            continue
        try:
            ast.parse(py.read_text(errors="replace"))
        except SyntaxError as e:
            broken.append(f"{rel}:{e.lineno} — {e.msg}")
        except Exception:
            pass

    if broken:
        print(f"❌ {len(broken)} Dateien mit SyntaxError (von {total} gescannt):")
        for b in broken:
            print(f"   {b}")
        return 1

    print(f"✅ Syntax-Lint OK — {total} Dateien parsen fehlerfrei")
    return 0


if __name__ == "__main__":
    sys.exit(main())
