import os
from pathlib import Path


def fix_curly_quotes(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    replacements = {"'': \"'\",\n        ": "'", '"': '"', '"': '"', '"': '"', '"': '"'}
    for curly, regular in replacements.items():
        content = content.replace(curly, regular)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Fixed {filepath}")


fix_curly_quotes("tools/simple_swarm_runner.py")
print("Bootstrap healing complete!")
