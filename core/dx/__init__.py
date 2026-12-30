"""
Developer Experience (DX) Layer

Rapid tool development capabilities:
- ToolTemplate: Predefined templates for different tool types
- QuickScaffold: Automated scaffolding for new tools
- TemplateRegistry: Manage and customize templates
"""

from .tool_template import (
    ToolTemplate,
    QuickScaffold,
    TemplateRegistry,
    quick_tool,
)

__all__ = [
    "ToolTemplate",
    "QuickScaffold",
    "TemplateRegistry",
    "quick_tool",
]
