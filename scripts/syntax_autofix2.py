"""
Syntax Autofix v2 — f-string quote-collision fixer mit Scanner.

Findet f-string Literale pro Zeile, prüft ob innerhalb der {}-Ausdrücke
dasselbe Quote-Zeichen vorkommt (Python <3.12 SyntaxError) und tauscht
das äußere Quote gegen das andere. Verifiziert mit ast.parse.

Usage: python scripts/syntax_autofix2.py <file-or-dir> [...]
"""
import ast
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def find_fstrings(line: str):
    """Return list of dicts: start, end(incl closing quote), quote, inner_same."""
    spans = []
    i = 0
    n = len(line)
    while i < n - 1:
        c = line[i]
        # f-string prefix: f or F (optionally preceded by r/R/b/B combos — keep simple)
        if c in "fF" and line[i + 1] in "'\"":
            # ensure 'f' is not part of an identifier
            if i > 0 and (line[i - 1].isalnum() or line[i - 1] == "_"):
                i += 1
                continue
            q = line[i + 1]
            j = i + 2
            depth = 0
            inner_same = False
            closed = False
            while j < n:
                ch = line[j]
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    if depth > 0:
                        depth -= 1
                elif ch == q:
                    if depth == 0:
                        closed = True
                        break
                    inner_same = True
                elif ch == "\\":
                    j += 1  # skip escaped char
                j += 1
            if closed:
                spans.append({"start": i, "end": j, "quote": q, "inner_same": inner_same})
                i = j + 1
            else:
                i += 1
        else:
            i += 1
    return spans


def fix_line(line: str):
    """Swap outer quotes of f-strings that have inner_same quote. Returns new line or None."""
    spans = find_fstrings(line)
    if not any(s["inner_same"] for s in spans):
        return None
    # apply from right to left
    new = line
    for s in sorted(spans, key=lambda x: x["start"], reverse=True):
        if not s["inner_same"]:
            continue
        old_q = s["quote"]
        new_q = '"' if old_q == "'" else "'"
        # check literal text (outside braces) doesn't contain new_q unescaped
        body = new[s["start"] + 2 : s["end"]]
        # crude check: strip brace expressions, look for new_q in remaining literal parts
        literal_parts = []
        depth = 0
        buf = ""
        for ch in body:
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
            if depth == 0 and ch != "{" and ch != "}":
                buf += ch
            elif depth == 0:
                literal_parts.append(buf)
                buf = ""
        literal_parts.append(buf)
        literal_text = "".join(literal_parts)
        if new_q in literal_text.replace("\\" + new_q, ""):
            return None  # would break literal text — manual needed
        new = new[: s["start"] + 1] + new_q + new[s["start"] + 2 : s["end"]] + new_q + new[s["end"] + 1 :]
    return new


def try_fix_file(path: Path) -> bool:
    try:
        src = path.read_text(errors="replace")
    except Exception:
        return False
    try:
        ast.parse(src)
        return True
    except SyntaxError:
        pass

    lines = src.split("\n")
    for _ in range(40):
        try:
            ast.parse("\n".join(lines))
            path.write_text("\n".join(lines))
            return True
        except SyntaxError as e:
            ln = getattr(e, "lineno", None)
            msg = str(e.msg)
            if ln is None or ln < 1 or ln > len(lines):
                return False
            cand = fix_line(lines[ln - 1])
            if cand is None:
                return False
            trial = lines[:]
            trial[ln - 1] = cand
            try:
                ast.parse("\n".join(trial))
                lines = trial
                continue
            except SyntaxError as e2:
                if getattr(e2, "lineno", None) != ln or str(e2.msg) != msg:
                    lines = trial  # progress
                    continue
                return False
    return False


def main():
    targets = [Path(a).resolve() for a in sys.argv[1:]]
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
            continue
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
