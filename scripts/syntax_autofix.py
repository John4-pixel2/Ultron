"""
Syntax Autofix für die f-string-Quote-Kollision-Klasse (Python <3.12).

Pattern: f'...{x['key']}...' oder f"...{x["key"]}..."  ->  outer quotes swap.

Verifiziert jede Änderung mit ast.parse; bei Misserfolg wird die Datei
zurückgesetzt und in der Rest-Liste gemeldet.

Usage: python scripts/syntax_autofix.py [path ...]   (default: src/)
"""
import ast
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def candidate_lines(line: str):
    """Generate candidate rewrites for a broken line."""
    cands = []
    # Case A: f'... with inner ' inside braces -> swap outer to double quotes
    if "f'" in line:
        # find last single-quote that could close the f-string (before ) , : or EOL)
        for m in re.finditer(r"f'", line):
            start = m.start()
            # candidate: replace this f' with f" and the LAST ' after start with "
            tail = line[start:]
            last_sq = tail.rfind("'")
            if last_sq > 2:
                new = line[:start] + 'f"' + tail[2:last_sq] + '"' + tail[last_sq + 1:]
                cands.append(new)
    # Case B: f"... with inner " inside braces -> swap outer to single quotes
    if 'f"' in line:
        for m in re.finditer(r'f"', line):
            start = m.start()
            tail = line[start:]
            last_dq = tail.rfind('"')
            if last_dq > 2:
                new = line[:start] + "f'" + tail[2:last_dq] + "'" + tail[last_dq + 1:]
                cands.append(new)
    return cands


def try_fix_file(path: Path) -> bool:
    try:
        src = path.read_text(errors="replace")
    except Exception:
        return False
    try:
        ast.parse(src)
        return True  # already fine
    except SyntaxError:
        pass

    lines = src.split("\n")
    for _ in range(30):  # up to 30 errors per file
        try:
            ast.parse("\n".join(lines))
            path.write_text("\n".join(lines))
            return True
        except SyntaxError as e:
            ln = getattr(e, "lineno", None)
            msg = str(e.msg)
            if ln is None or ln < 1 or ln > len(lines):
                return False
            fixed = False
            for cand in candidate_lines(lines[ln - 1]):
                trial = lines[:]
                trial[ln - 1] = cand
                try:
                    ast.parse("\n".join(trial))
                    lines = trial
                    fixed = True
                    break
                except SyntaxError as e2:
                    # accept if the error moved (different line or message) = progress
                    if getattr(e2, "lineno", None) != ln or str(e2.msg) != msg:
                        lines = trial
                        fixed = True
                        break
                    continue
            if not fixed:
                return False
    return False


def main():
    targets = [Path(a).resolve() for a in sys.argv[1:]] or [PROJECT_ROOT / "src"]
    files = []
    for t in targets:
        if t.is_file():
            files.append(t)
        else:
            files.extend(sorted(t.rglob("*.py")))

    fixed, failed = [], []
    for f in files:
        try:
            ast.parse(f.read_text(errors="replace"))
            continue  # already parses
        except SyntaxError:
            pass
        except Exception:
            continue
        if try_fix_file(f):
            fixed.append(str(f.relative_to(PROJECT_ROOT)))
        else:
            failed.append(str(f.relative_to(PROJECT_ROOT)))

    print(f"✅ auto-fixed: {len(fixed)}")
    for f in fixed:
        print(f"   {f}")
    print(f"❌ manual needed: {len(failed)}")
    for f in failed:
        print(f"   {f}")


if __name__ == "__main__":
    main()
