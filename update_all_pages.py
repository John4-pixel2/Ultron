"""
Global Design Integration Script for All Pages.

This script updates all pages to use the global design system.
"""

import sys
from pathlib import Path

import streamlit as st


def update_all_pages():
    """Update all pages to use global design system."""
    project_root = Path(__file__).parent
    pages_dir = project_root / "pages"

    pages_to_update = [
        "ai_agents.py",
        "design_workflow.py",
        "dynamic_agents.py",
        "learning.py",
    ]

    for page_file in pages_to_update:
        page_path = pages_dir / page_file
        if page_path.exists():
            update_page(page_path)
        else:
            print(f"Page not found: {page_path}")


def update_page(page_path: Path):
    """Update a single page to use global design system."""
    print(f"Updating {page_path.name}...")

    with open(page_path, "r") as f:
        content = f.read()

    # Add global design import if not present
    if "from global_design_system import" not in content:
        global_import = """# Global Design System Integration
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

try:
    from global_design_system import apply_global_theme, modern_agent_card
    GLOBAL_DESIGN_AVAILABLE = True
except ImportError:
    GLOBAL_DESIGN_AVAILABLE = False

    # Fallback functions
    def apply_global_theme():
        st.title("🏛️ AI Manager System")
        st.markdown("Advanced AI Agent Management Platform")

    def modern_agent_card(name: str, role: str, status: str = "Active", tasks: int = 0, capabilities: str = ""):
        st.markdown(f"**{name}** - {role} ({status}) - Tasks: {tasks}")
        if capabilities:
            st.markdown(capabilities)

"""

        # Insert after imports
        lines = content.split("\n")
        insert_index = 0

        # Find where to insert (after imports, before first function)
        for i, line in enumerate(lines):
            if line.strip().startswith("def ") or line.strip().startswith("class "):
                insert_index = i
                break

        lines.insert(insert_index, global_import)
        content = "\n".join(lines)

    # Update main function to apply theme
    if "def main():" in content:
        content = content.replace(
            "def main():",
            "def main():\n    # Apply global theme\n    if GLOBAL_DESIGN_AVAILABLE:\n        apply_global_theme()",
        )

    # Save updated content
    with open(page_path, "w") as f:
        f.write(content)

    print(f"✅ Updated {page_path.name}")


if __name__ == "__main__":
    update_all_pages()
    print("🎉 All pages updated with global design system!")
