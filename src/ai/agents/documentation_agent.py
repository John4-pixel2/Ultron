"""
Documentation Agent - The Knowledge Guardian

Maintains, updates, and generates manuals, user guides, and infoboxes for all AQUAL features.
Ensures effortless understanding and testing of developed components.
"""

import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

logger = logging.getLogger(__name__)


class DocumentationAgent:
    """
    The Documentation Agent - Your Knowledge Guardian

    Responsibilities:
    - Automatically generate and update manuals for new features
    - Create contextual infoboxes for dashboards
    - Maintain user guides with examples
    - Ensure documentation stays in sync with code changes
    - Provide intelligent help and guidance
    """

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.docs_path = project_root / "docs" / "manuals"
        self.infoboxes_path = project_root / "docs" / "infoboxes"
        self.guides_path = project_root / "docs" / "user_guides"

        # Ensure directories exist
        self.docs_path.mkdir(parents=True, exist_ok=True)
        self.infoboxes_path.mkdir(parents=True, exist_ok=True)
        self.guides_path.mkdir(parents=True, exist_ok=True)

        # Documentation registry
        self.registry_path = project_root / "docs" / "documentation_registry.json"
        self._ensure_registry_exists()

        logger.info("📚 Documentation Agent initialized")

    def _ensure_registry_exists(self):
        """Ensure documentation registry exists."""
        if not self.registry_path.exists():
            initial_registry = {
                "features": {},
                "last_updated": datetime.now().isoformat(),
                "total_manuals": 0,
                "total_infoboxes": 0,
                "total_guides": 0,
            }
            with open(self.registry_path, "w") as f:
                json.dump(initial_registry, f, indent=2)

    def _load_registry(self) -> Dict[str, Any]:
        """Load documentation registry."""
        try:
            with open(self.registry_path, "r") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load registry: {e}")
            return {"features": {}, "last_updated": datetime.now().isoformat()}

    def _save_registry(self, registry: Dict[str, Any]):
        """Save documentation registry."""
        try:
            registry["last_updated"] = datetime.now().isoformat()
            with open(self.registry_path, "w") as f:
                json.dump(registry, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save registry: {e}")

    def register_feature(self, feature_name: str, feature_data: Dict[str, Any]) -> bool:
        """
        Register a new feature and generate documentation.

        Args:
            feature_name: Name of the feature (e.g., "Harvester", "AI Agents")
            feature_data: Feature information including description, usage, examples

        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"📝 Registering feature: {feature_name}")

            # Load registry
            registry = self._load_registry()

            # Create feature entry
            feature_entry = {
                "name": feature_name,
                "description": feature_data.get("description", ""),
                "category": feature_data.get("category", "general"),
                "created_at": datetime.now().isoformat(),
                "last_updated": datetime.now().isoformat(),
                "documentation": {
                    "manual": f"{feature_name.lower().replace(' ', '_')}_manual.md",
                    "infobox": f"{feature_name.lower().replace(' ', '_')}_infobox.json",
                    "user_guide": f"{feature_name.lower().replace(' ', '_')}_guide.md",
                },
                "metadata": {
                    "author": "Documentation Agent",
                    "version": "1.0.0",
                    "tags": feature_data.get("tags", []),
                },
            }

            # Add to registry
            registry["features"][feature_name] = feature_entry

            # Generate documentation files
            self._generate_manual(feature_name, feature_data)
            self._generate_infobox(feature_name, feature_data)
            self._generate_user_guide(feature_name, feature_data)

            # Update counts
            registry["total_manuals"] = len(list(self.docs_path.glob("*.md")))
            registry["total_infoboxes"] = len(list(self.infoboxes_path.glob("*.json")))
            registry["total_guides"] = len(list(self.guides_path.glob("*.md")))

            # Save registry
            self._save_registry(registry)

            logger.info(f"✅ Feature '{feature_name}' documented successfully")
            return True

        except Exception as e:
            logger.error(f"❌ Failed to register feature '{feature_name}': {e}")
            return False

    def _generate_manual(self, feature_name: str, feature_data: Dict[str, Any]):
        """Generate comprehensive manual for the feature."""
        manual_content = f"""# {feature_name} Manual

## Overview
{feature_data.get('description', 'No description available.')}

## Purpose
{feature_data.get('purpose', 'This feature provides core functionality to the AQUAL system.')}

## Quick Start
```bash
# Example usage
{feature_data.get('quick_start', '# No quick start example available')}
```

## Features
{self._format_list(feature_data.get('features', []))}

## Configuration
{self._format_config(feature_data.get('configuration', {}))}

## Usage Examples
{self._format_examples(feature_data.get('examples', []))}

## Troubleshooting
{self._format_troubleshooting(feature_data.get('troubleshooting', []))}

## API Reference
{self._format_api(feature_data.get('api', {}))}

## Related Features
{self._format_related(feature_data.get('related_features', []))}

---

*This manual is automatically maintained by the Documentation Agent.*
*Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""

        manual_path = (
            self.docs_path / f"{feature_name.lower().replace(' ', '_')}_manual.md"
        )
        with open(manual_path, "w") as f:
            f.write(manual_content)

    def _generate_infobox(self, feature_name: str, feature_data: Dict[str, Any]):
        """Generate interactive infobox for dashboards."""
        infobox_data = {
            "feature": feature_name,
            "title": feature_data.get("title", feature_name),
            "description": feature_data.get("description", ""),
            "category": feature_data.get("category", "general"),
            "quick_actions": feature_data.get("quick_actions", []),
            "status_indicators": feature_data.get("status_indicators", {}),
            "help_text": feature_data.get("help_text", ""),
            "tips": feature_data.get("tips", []),
            "related_docs": feature_data.get("related_docs", []),
            "last_updated": datetime.now().isoformat(),
        }

        infobox_path = (
            self.infoboxes_path
            / f"{feature_name.lower().replace(' ', '_')}_infobox.json"
        )
        with open(infobox_path, "w") as f:
            json.dump(infobox_data, f, indent=2)

    def _generate_user_guide(self, feature_name: str, feature_data: Dict[str, Any]):
        """Generate step-by-step user guide."""
        guide_content = f"""# {feature_name} User Guide

## Getting Started
Welcome to {feature_name}! This guide will help you understand and use this feature effectively.

## What is {feature_name}?
{feature_data.get('description', 'No description available.')}

## Step-by-Step Tutorial

### Step 1: Understanding the Basics
{feature_data.get('step1', 'Read the overview to understand the purpose.')}

### Step 2: Initial Setup
{feature_data.get('step2', 'Configure the basic settings.')}

### Step 3: First Use
{feature_data.get('step3', 'Try the basic functionality with examples.')}

### Step 4: Advanced Features
{feature_data.get('step4', 'Explore advanced capabilities.')}

## Common Use Cases
{self._format_use_cases(feature_data.get('use_cases', []))}

## Best Practices
{self._format_list(feature_data.get('best_practices', []))}

## Frequently Asked Questions
{self._format_faq(feature_data.get('faq', []))}

## Need Help?
- Check the [Manual]({feature_name.lower().replace(' ', '_')}_manual.md) for detailed information
- Use the interactive infobox in the dashboard
- Contact the AI team for assistance

---

*This guide is maintained by the Documentation Agent.*
*Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""

        guide_path = (
            self.guides_path / f"{feature_name.lower().replace(' ', '_')}_guide.md"
        )
        with open(guide_path, "w") as f:
            f.write(guide_content)

    def _format_list(self, items: List[str]) -> str:
        """Format list items as markdown."""
        if not items:
            return "- No items available"
        return "\n".join(f"- {item}" for item in items)

    def _format_config(self, config: Dict[str, Any]) -> str:
        """Format configuration as markdown table."""
        if not config:
            return "No configuration options available."

        result = "| Parameter | Type | Default | Description |\n"
        result += "|-----------|------|---------|-------------|\n"

        for param, details in config.items():
            param_type = details.get("type", "string")
            default = details.get("default", "N/A")
            description = details.get("description", "No description")
            result += f"| {param} | {param_type} | {default} | {description} |\n"

        return result

    def _format_examples(self, examples: List[Dict[str, str]]) -> str:
        """Format usage examples."""
        if not examples:
            return "No examples available."

        result = ""
        for i, example in enumerate(examples, 1):
            result += f"### Example {i}: {example.get('title', 'Example')}\n\n"
            result += (
                f"**Description:** {example.get('description', 'No description')}\n\n"
            )
            result += f"```python\n{example.get('code', '# No code example')}\n```\n\n"

        return result

    def _format_troubleshooting(self, issues: List[Dict[str, str]]) -> str:
        """Format troubleshooting information."""
        if not issues:
            return "No troubleshooting information available."

        result = ""
        for issue in issues:
            result += f"### {issue.get('problem', 'Issue')}\n\n"
            result += (
                f"**Solution:** {issue.get('solution', 'No solution available')}\n\n"
            )
            result += (
                f"**Prevention:** {issue.get('prevention', 'No prevention tips')}\n\n"
            )

        return result

    def _format_api(self, api: Dict[str, Any]) -> str:
        """Format API reference."""
        if not api:
            return "No API reference available."

        result = ""
        for endpoint, details in api.items():
            result += f"### {endpoint}\n\n"
            result += f"**Method:** {details.get('method', 'GET')}\n\n"
            result += (
                f"**Description:** {details.get('description', 'No description')}\n\n"
            )
            result += f"**Parameters:** {details.get('parameters', 'None')}\n\n"

        return result

    def _format_related(self, related: List[str]) -> str:
        """Format related features."""
        if not related:
            return "No related features."
        return "\n".join(
            f"- [{feature}]({feature.lower().replace(' ', '_')}_manual.md)"
            for feature in related
        )

    def _format_use_cases(self, use_cases: List[Dict[str, str]]) -> str:
        """Format use cases."""
        if not use_cases:
            return "No use cases available."

        result = ""
        for use_case in use_cases:
            result += f"### {use_case.get('title', 'Use Case')}\n\n"
            result += f"{use_case.get('description', 'No description')}\n\n"
            result += f"**Steps:** {use_case.get('steps', 'No steps provided')}\n\n"

        return result

    def _format_faq(self, faq: List[Dict[str, str]]) -> str:
        """Format FAQ."""
        if not faq:
            return "No FAQ available."

        result = ""
        for item in faq:
            result += f"### Q: {item.get('question', 'Question')}\n\n"
            result += f"A: {item.get('answer', 'No answer available')}\n\n"

        return result

    def get_infobox(self, feature_name: str) -> Optional[Dict[str, Any]]:
        """Get infobox data for a feature."""
        infobox_path = (
            self.infoboxes_path
            / f"{feature_name.lower().replace(' ', '_')}_infobox.json"
        )
        if infobox_path.exists():
            with open(infobox_path, "r") as f:
                return json.load(f)
        return None

    def update_feature_documentation(
        self, feature_name: str, updates: Dict[str, Any]
    ) -> bool:
        """Update existing feature documentation."""
        try:
            registry = self._load_registry()
            if feature_name not in registry["features"]:
                logger.warning(f"Feature '{feature_name}' not found in registry")
                return False

            # Update feature data
            feature_data = registry["features"][feature_name]
            feature_data["last_updated"] = datetime.now().isoformat()

            # Merge updates
            if "description" in updates:
                feature_data["description"] = updates["description"]
            if "features" in updates:
                feature_data["features"] = updates["features"]
            if "examples" in updates:
                feature_data["examples"] = updates["examples"]

            # Regenerate documentation
            self._generate_manual(feature_name, feature_data)
            self._generate_infobox(feature_name, feature_data)
            self._generate_user_guide(feature_name, feature_data)

            # Save registry
            self._save_registry(registry)

            logger.info(f"✅ Documentation for '{feature_name}' updated")
            return True

        except Exception as e:
            logger.error(f"❌ Failed to update documentation for '{feature_name}': {e}")
            return False

    def get_documentation_summary(self) -> Dict[str, Any]:
        """Get summary of all documentation."""
        registry = self._load_registry()

        return {
            "total_features": len(registry["features"]),
            "total_manuals": registry.get("total_manuals", 0),
            "total_infoboxes": registry.get("total_infoboxes", 0),
            "total_guides": registry.get("total_guides", 0),
            "last_updated": registry.get("last_updated"),
            "features": list(registry["features"].keys()),
            "categories": list(
                set(
                    feature.get("category", "general")
                    for feature in registry["features"].values()
                )
            ),
        }

    def auto_document_feature(self, file_path: str) -> bool:
        """Automatically document a feature based on code analysis."""
        try:
            path = Path(file_path)
            if not path.exists():
                logger.error(f"File not found: {file_path}")
                return False

            # Simple code analysis (can be enhanced with AST parsing)
            with open(path, "r") as f:
                content = f.read()

            # Extract basic information
            feature_name = path.stem.replace("_", " ").title()

            feature_data = {
                "description": f"Feature implemented in {path.name}",
                "category": "auto-generated",
                "features": self._extract_features_from_code(content),
                "examples": self._extract_examples_from_code(content),
                "configuration": self._extract_config_from_code(content),
                "tags": ["auto-documented"],
            }

            return self.register_feature(feature_name, feature_data)

        except Exception as e:
            logger.error(f"❌ Auto-documentation failed for {file_path}: {e}")
            return False

    def _extract_features_from_code(self, content: str) -> List[str]:
        """Extract feature descriptions from code comments."""
        features = []
        lines = content.split("\n")

        for line in lines:
            line = line.strip()
            if line.startswith("#") and any(
                keyword in line.lower()
                for keyword in ["feature:", "function:", "purpose:"]
            ):
                features.append(line.replace("#", "").strip())

        return features[:5]  # Limit to 5 features

    def _extract_examples_from_code(self, content: str) -> List[Dict[str, str]]:
        """Extract usage examples from code."""
        examples = []

        # Look for example functions or main blocks
        if "def main()" in content or 'if __name__ == "__main__"' in content:
            examples.append(
                {
                    "title": "Basic Usage",
                    "description": "Run the module directly",
                    "code": (
                        "python " + content.split("\n")[-1].strip()
                        if content.split("\n")[-1].strip()
                        else "# No example"
                    ),
                }
            )

        return examples

    def _extract_config_from_code(self, content: str) -> Dict[str, Any]:
        """Extract configuration from code."""
        config = {}

        # Look for configuration patterns
        lines = content.split("\n")
        for line in lines:
            if "=" in line and not line.strip().startswith("#"):
                parts = line.split("=")
                if len(parts) == 2:
                    param = parts[0].strip()
                    if not param.startswith("_") and param.isupper():
                        config[param] = {
                            "type": "string",
                            "default": parts[1].strip(),
                            "description": f"Configuration parameter: {param}",
                        }

        return config


# Initialize Documentation Agent
doc_agent = DocumentationAgent(PROJECT_ROOT)


# Auto-document existing features
def auto_document_system():
    """Automatically document all system features."""
    logger.info("📚 Auto-documenting system features...")

    # Document Harvester
    harvester_data = {
        "description": "Knowledge Harvester - Fetches and distills insights from external sources like GitHub repos, blogs, and documentation.",
        "purpose": "Enable the AQUAL system to learn from the outside world and continuously expand its capabilities.",
        "category": "knowledge",
        "features": [
            "URL content fetching with multiple fallback strategies",
            "AI-powered insight extraction and distillation",
            "Knowledge base integration and storage",
            "Research mode for topic-based discovery",
            "Manager AI command integration",
        ],
        "quick_start": "python3 src/ai/knowledge/harvester.py",
        "configuration": {
            "MAX_CONTENT_SIZE": {
                "type": "int",
                "default": "10000",
                "description": "Maximum content size to fetch",
            },
            "TIMEOUT": {
                "type": "int",
                "default": "30",
                "description": "Request timeout in seconds",
            },
        },
        "examples": [
            {
                "title": "Harvest from GitHub",
                "description": "Fetch and analyze a GitHub repository",
                "code": "from src.ai.knowledge.harvester import HarvesterAgent\nharvester = HarvesterAgent(PROJECT_ROOT)\nresult = await harvester.harvest('https://git1file.com/user/repo')",
            }
        ],
        "troubleshooting": [
            {
                "problem": "Content fetch fails",
                "solution": "Check URL accessibility and network connection",
                "prevention": "Use raw GitHub URLs for repositories",
            }
        ],
        "api": {
            "/harvest": {
                "method": "POST",
                "description": "Harvest knowledge from URL",
                "parameters": "url (required)",
            }
        },
        "related_features": ["AI Agents", "Knowledge Manager"],
        "tags": ["knowledge", "learning", "ai", "external"],
    }

    doc_agent.register_feature("Knowledge Harvester", harvester_data)

    # Document AI Agents
    agents_data = {
        "description": "AI Agents Management - Comprehensive monitoring and control system for AQUAL's autonomous agents.",
        "purpose": "Provide real-time oversight and management of all AI agents in the system.",
        "category": "management",
        "features": [
            "Real-time agent status monitoring",
            "Performance metrics and analytics",
            "Agent configuration management",
            "Activity log tracking",
            "Agent control and restart capabilities",
        ],
        "quick_start": "streamlit run pages/ai_agents.py --server.port 8503",
        "configuration": {
            "REFRESH_INTERVAL": {
                "type": "int",
                "default": "5",
                "description": "Status refresh interval in seconds",
            },
            "MAX_LOG_ENTRIES": {
                "type": "int",
                "default": "10",
                "description": "Maximum log entries to display",
            },
        },
        "examples": [
            {
                "title": "Monitor Agents",
                "description": "Access the AI agents dashboard",
                "code": "# Navigate to http://localhost:8503/ai_agents",
            }
        ],
        "troubleshooting": [
            {
                "problem": "Agent shows offline",
                "solution": "Check supervisor service and network connectivity",
                "prevention": "Enable auto-restart in configuration",
            }
        ],
        "api": {
            "/agents/status": {
                "method": "GET",
                "description": "Get all agent statuses",
                "parameters": "None",
            }
        },
        "related_features": ["Knowledge Harvester", "Dashboard"],
        "tags": ["agents", "monitoring", "management", "ai"],
    }

    doc_agent.register_feature("AI Agents", agents_data)

    logger.info("✅ Auto-documentation completed")


if __name__ == "__main__":
    auto_document_system()
