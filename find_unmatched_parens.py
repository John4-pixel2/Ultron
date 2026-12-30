"""
Script to find unmatched parentheses, brackets, and braces in Python files.
"""

import sys
from pathlib import Path
from typing import List, Optional, Tuple


def _is_in_string(line: str, index: int) -> bool:
    """Checks if a character at a given index is inside a string."""
    # This is a simplified check and might not handle all edge cases
    # like escaped quotes within strings perfectly, but it's a good start.
    in_single_quotes = False
    in_double_quotes = False
    for i, char in enumerate(line):
        if i >= index:
            break
        if char == "'" and not in_double_quotes:
            in_single_quotes = not in_single_quotes
        elif char == '"' and not in_single_quotes:
            in_double_quotes = not in_double_quotes
    return in_single_quotes or in_double_quotes


def _process_char(
    char: str, line_num: int, col_num: int, stack: List[Tuple[str, int, int]]
) -> Optional[str]:
    """Processes a single character, updating the stack and returning any errors."""
    opening_brackets = "([{"
    closing_brackets = ")]}"

    if char in opening_brackets:
        stack.append((char, line_num, col_num))
    elif char in closing_brackets:
        if not stack:
            return f"Unmatched '{char}' at line {line_num}, column {col_num}"

        last_char, last_line, last_col = stack.pop()

        if opening_brackets.index(last_char) != closing_brackets.index(char):
            return f"Mismatched '{last_char}' at line {last_line}, column {last_col} with '{char}' at line {line_num}, column {col_num}"

    return None


def check_file(filepath: str):
    """Check a Python file for unmatched brackets."""
    filepath = Path(filepath)
    if not filepath.exists():
        print(f"Error: File not found: {filepath}")
        return

    print(f"Checking {filepath}...")

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    stack: List[Tuple[str, int, int]] = []
    errors: List[str] = []

    for line_num, line in enumerate(lines, 1):
        for col_num, char in enumerate(line, 1):
            if not _is_in_string(line, col_num - 1):
                error = _process_char(char, line_num, col_num, stack)
                if error:
                    errors.append(error)

    # Report any remaining unclosed brackets
    for char, line_num, col_num in stack:
        errors.append(f"Unmatched '{char}' at line {line_num}, column {col_num}")

    if not errors and not stack:
        print("✅ No unmatched brackets found.")
    else:
        for error in errors:
            print(f"❌ {error}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for filepath_arg in sys.argv[1:]:
            check_file(filepath_arg)
    else:
        print(f"Usage: {sys.argv[0]} <file1.py> [file2.py ...]")
