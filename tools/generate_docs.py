"""
Documentation Generator.

Uses CodeMapper to generate a detailed CODE_MAP.md file.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.code_mapper import CodeMapper


def generate_markdown(code_map: dict) -> str:
    """Generates Markdown content from the code map."""
    md = ["# AQUAL Code Map\n"]
    md.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    md.append(
        "This document provides a detailed map of the codebase structure, generated autonomously by the `CodeMapper` tool.\n"
    )

    # Sort modules by path
    modules = sorted(code_map["modules"], key=lambda x: x["name"])

    # Group by directory
    tree = {}
    for module in modules:
        parts = module["name"].split("/")
        current = tree
        for part in parts[:-1]:
            current = current.setdefault(part, {})
        current[parts[-1]] = module

    def render_tree(node, depth=0):
        content = []
        indent = "  " * depth

        for key, value in sorted(node.items()):
            if isinstance(value, dict):
                # Directory
                content.append(f"{indent}- **📂 {key}/**")
                content.extend(render_tree(value, depth + 1))
            else:
                # File (Module)
                module = value
                content.append(f"{indent}- **📄 {key}**")

                # Classes
                classes = [
                    c for c in module.get("children", []) if c["type"] == "class"
                ]
                for cls in classes:
                    content.append(f"{indent}  - `class {cls['name']}`")
                    # Methods
                    methods = [
                        m for m in cls.get("children", []) if m["type"] == "method"
                    ]
                    for method in methods:
                        content.append(f"{indent}    - `def {method['name']}`")

                # Functions
                functions = [
                    f for f in module.get("children", []) if f["type"] == "function"
                ]
                for func in functions:
                    content.append(f"{indent}  - `def {func['name']}`")

        return content

    md.append("## Project Structure\n")
    md.extend(render_tree(tree))

    return "\n".join(md)


def main():
    print("🚀 Generating Documentation...")
    mapper = CodeMapper(str(PROJECT_ROOT))
    code_map = mapper.analyze_directory()

    markdown_content = generate_markdown(code_map)

    output_file = PROJECT_ROOT / "CODE_MAP.md"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(markdown_content)

    print(f"✅ Documentation generated: {output_file}")


if __name__ == "__main__":
    main()
