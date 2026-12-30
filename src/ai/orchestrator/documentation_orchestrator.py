"""
Documentation Orchestrator - Smart Help Integration

Integrates Documentation Agent with the Orchestrator system for intelligent help and guidance.
"""

import asyncio
import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.agents.documentation_agent import DocumentationAgent

logger = logging.getLogger(__name__)


class DocumentationOrchestrator:
    """
    Smart Documentation Orchestrator

    Bridges the gap between features and users by:
    - Automatically detecting when new features need documentation
    - Providing contextual help based on user actions
    - Updating documentation when features change
    - Offering intelligent suggestions and guidance
    """

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.doc_agent = DocumentationAgent(project_root)
        self.interactions_log = (
            project_root / "logs" / "documentation_interactions.json"
        )
        self._ensure_log_exists()

        logger.info("📚 Documentation Orchestrator initialized")

    def _ensure_log_exists(self):
        """Ensure interactions log exists."""
        self.interactions_log.parent.mkdir(parents=True, exist_ok=True)
        if not self.interactions_log.exists():
            initial_log = {
                "interactions": [],
                "last_updated": datetime.now().isoformat(),
                "total_interactions": 0,
            }
            with open(self.interactions_log, "w") as f:
                json.dump(initial_log, f, indent=2)

    def _log_interaction(self, interaction: Dict[str, Any]):
        """Log a documentation interaction."""
        try:
            with open(self.interactions_log, "r") as f:
                log_data = json.load(f)

            interaction["timestamp"] = datetime.now().isoformat()
            log_data["interactions"].append(interaction)
            log_data["total_interactions"] = len(log_data["interactions"])
            log_data["last_updated"] = datetime.now().isoformat()

            with open(self.interactions_log, "w") as f:
                json.dump(log_data, f, indent=2)

        except Exception as e:
            logger.error(f"Failed to log interaction: {e}")

    async def provide_contextual_help(
        self, feature_name: str, user_action: str, context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Provide contextual help based on user action.

        Args:
            feature_name: The feature being used
            user_action: What the user is trying to do
            context: Additional context about the situation

        Returns:
            Help response with guidance and suggestions
        """
        logger.info(f"📚 Providing contextual help for {feature_name}: {user_action}")

        # Get feature documentation
        infobox = self.doc_agent.get_infobox(feature_name)

        # Analyze user intent
        intent = self._analyze_intent(user_action, context)

        # Generate contextual response
        response = {
            "feature": feature_name,
            "action": user_action,
            "intent": intent,
            "help_type": "contextual",
            "timestamp": datetime.now().isoformat(),
            "guidance": self._generate_guidance(feature_name, intent, infobox),
            "suggestions": self._generate_suggestions(feature_name, intent, infobox),
            "next_steps": self._generate_next_steps(feature_name, intent),
            "related_features": self._find_related_features(feature_name),
        }

        # Log interaction
        self._log_interaction(
            {
                "type": "contextual_help",
                "feature": feature_name,
                "action": user_action,
                "intent": intent,
                "response": response,
            }
        )

        return response

    def _analyze_intent(self, user_action: str, context: Dict[str, Any] = None) -> str:
        """Analyze user intent from action and context."""
        action_lower = user_action.lower()

        # Intent mapping
        intents = {
            "error": ["error", "failed", "broken", "not working", "issue"],
            "learn": ["how to", "tutorial", "guide", "learn", "help"],
            "configure": ["config", "settings", "setup", "configure"],
            "troubleshoot": ["fix", "problem", "troubleshoot", "debug"],
            "optimize": ["improve", "optimize", "better", "enhance"],
            "integrate": ["connect", "integrate", "combine", "use with"],
            "monitor": ["status", "monitor", "check", "health"],
            "automate": ["automatic", "auto", "schedule", "trigger"],
        }

        for intent, keywords in intents.items():
            if any(keyword in action_lower for keyword in keywords):
                return intent

        return "general"

    def _generate_guidance(
        self, feature_name: str, intent: str, infobox: Dict[str, Any] = None
    ) -> str:
        """Generate specific guidance based on intent."""
        guidance_map = {
            "error": f"🔧 Let's help you troubleshoot {feature_name}. Check the configuration and logs for any issues.",
            "learn": f"📚 Here's how to get started with {feature_name}. Follow the step-by-step guide below.",
            "configure": f"⚙️ To configure {feature_name}, you'll need to set up the basic parameters first.",
            "troubleshoot": f"🔍 Let's troubleshoot {feature_name} systematically. Check each component in order.",
            "optimize": f"🚀 To optimize {feature_name}, consider these performance improvements.",
            "integrate": f"🔗 To integrate {feature_name} with other components, follow these steps.",
            "monitor": f"📊 To monitor {feature_name}, use the built-in status indicators and metrics.",
            "automate": f"🤖 To automate {feature_name}, set up triggers and schedules.",
            "general": f"💡 Here's some general guidance for using {feature_name} effectively.",
        }

        base_guidance = guidance_map.get(intent, guidance_map["general"])

        # Add infobox-specific guidance
        if infobox:
            if infobox.get("help_text"):
                base_guidance += f"\n\n{infobox['help_text']}"

            if infobox.get("tips"):
                base_guidance += f"\n\n🎯 **Quick Tips:**\n" + "\n".join(
                    f"• {tip}" for tip in infobox["tips"][:2]
                )

        return base_guidance

    def _generate_suggestions(
        self, feature_name: str, intent: str, infobox: Dict[str, Any] = None
    ) -> List[str]:
        """Generate actionable suggestions."""
        suggestions = []

        # Intent-specific suggestions
        if intent == "error":
            suggestions.extend(
                [
                    "Check the system logs for error messages",
                    "Verify all configuration parameters",
                    "Restart the component if needed",
                    "Check network connectivity",
                ]
            )
        elif intent == "learn":
            suggestions.extend(
                [
                    "Start with the basic tutorial",
                    "Try the examples in the documentation",
                    "Experiment with the demo mode",
                    "Join the community forum for tips",
                ]
            )
        elif intent == "configure":
            suggestions.extend(
                [
                    "Review the configuration manual",
                    "Use the configuration wizard",
                    "Test with default settings first",
                    "Backup your current configuration",
                ]
            )

        # Add infobox suggestions
        if infobox and infobox.get("quick_actions"):
            for action in infobox["quick_actions"][:2]:
                suggestions.append(action["description"])

        return suggestions[:5]  # Limit to 5 suggestions

    def _generate_next_steps(self, feature_name: str, intent: str) -> List[str]:
        """Generate recommended next steps."""
        next_steps = []

        if intent == "error":
            next_steps = [
                "1. Identify the specific error message",
                "2. Check the troubleshooting section",
                "3. Try the suggested fixes",
                "4. Contact support if needed",
            ]
        elif intent == "learn":
            next_steps = [
                "1. Read the overview section",
                "2. Try the quick start example",
                "3. Explore the features",
                "4. Practice with real scenarios",
            ]
        else:
            next_steps = [
                "1. Review the documentation",
                "2. Try the suggested actions",
                "3. Monitor the results",
                "4. Iterate and improve",
            ]

        return next_steps

    def _find_related_features(self, feature_name: str) -> List[str]:
        """Find features related to the current feature."""
        # Simple related feature mapping
        related_map = {
            "Knowledge Harvester": ["AI Agents", "Knowledge Manager", "Dashboard"],
            "AI Agents": ["Knowledge Harvester", "Dashboard", "Orchestrator"],
            "Dashboard": ["AI Agents", "Knowledge Harvester", "Learning"],
            "Orchestrator": ["AI Agents", "Documentation Agent", "Knowledge Manager"],
        }

        return related_map.get(feature_name, [])

    async def auto_document_new_feature(self, feature_info: Dict[str, Any]) -> bool:
        """
        Automatically document a new feature.

        Args:
            feature_info: Information about the new feature

        Returns:
            True if successful, False otherwise
        """
        logger.info(
            f"📝 Auto-documenting new feature: {feature_info.get('name', 'Unknown')}"
        )

        # Extract feature information
        feature_name = feature_info.get("name", "Unknown Feature")
        feature_data = {
            "description": feature_info.get(
                "description", "Automatically documented feature"
            ),
            "category": feature_info.get("category", "auto-generated"),
            "purpose": feature_info.get(
                "purpose", "Provides functionality to the AQUAL system"
            ),
            "features": feature_info.get("features", []),
            "quick_start": feature_info.get(
                "quick_start", "# No quick start available"
            ),
            "configuration": feature_info.get("configuration", {}),
            "examples": feature_info.get("examples", []),
            "troubleshooting": feature_info.get("troubleshooting", []),
            "api": feature_info.get("api", {}),
            "related_features": feature_info.get("related_features", []),
            "tags": feature_info.get("tags", ["auto-documented"]),
        }

        # Register with documentation agent
        success = self.doc_agent.register_feature(feature_name, feature_data)

        if success:
            # Log the auto-documentation
            self._log_interaction(
                {
                    "type": "auto_documentation",
                    "feature": feature_name,
                    "feature_info": feature_info,
                    "success": True,
                }
            )

        return success

    async def get_smart_help(self, query: str) -> Dict[str, Any]:
        """
        Provide intelligent help based on natural language query.

        Args:
            query: User's help query

        Returns:
            Smart help response
        """
        logger.info(f"🧠 Processing smart help query: {query}")

        query_lower = query.lower()

        # Analyze query type
        if "how to" in query_lower or "tutorial" in query_lower:
            return await self._provide_tutorial_help(query)
        elif "error" in query_lower or "problem" in query_lower:
            return await self._provide_troubleshooting_help(query)
        elif "configure" in query_lower or "setup" in query_lower:
            return await self._provide_configuration_help(query)
        elif "status" in query_lower or "monitor" in query_lower:
            return await self._provide_monitoring_help(query)
        else:
            return await self._provide_general_help(query)

    async def _provide_tutorial_help(self, query: str) -> Dict[str, Any]:
        """Provide tutorial-based help."""
        return {
            "help_type": "tutorial",
            "response": "📚 **Tutorial Help**\n\nLet me guide you step by step:",
            "steps": [
                "1. Start with the overview to understand the purpose",
                "2. Follow the quick start guide",
                "3. Try the basic examples",
                "4. Explore advanced features",
                "5. Check the troubleshooting guide if needed",
            ],
            "suggestions": [
                "Read the full manual for detailed information",
                "Watch video tutorials if available",
                "Join the community forum for tips",
            ],
        }

    async def _provide_troubleshooting_help(self, query: str) -> Dict[str, Any]:
        """Provide troubleshooting help."""
        return {
            "help_type": "troubleshooting",
            "response": "🔧 **Troubleshooting Help**\n\nLet's solve this issue systematically:",
            "steps": [
                "1. Identify the specific error or symptom",
                "2. Check the error logs for details",
                "3. Try the common solutions below",
                "4. Verify configuration settings",
                "5. Test with minimal setup",
            ],
            "common_issues": [
                "Configuration errors - Check all parameters",
                "Network issues - Verify connectivity",
                "Permission errors - Check access rights",
                "Resource limits - Monitor memory/CPU",
            ],
        }

    async def _provide_configuration_help(self, query: str) -> Dict[str, Any]:
        """Provide configuration help."""
        return {
            "help_type": "configuration",
            "response": "⚙️ **Configuration Help**\n\nLet's get everything set up correctly:",
            "steps": [
                "1. Review the configuration parameters",
                "2. Set required values",
                "3. Validate the configuration",
                "4. Test with new settings",
                "5. Monitor for issues",
            ],
            "tips": [
                "Start with default settings",
                "Change one parameter at a time",
                "Backup your configuration",
                "Document your custom settings",
            ],
        }

    async def _provide_monitoring_help(self, query: str) -> Dict[str, Any]:
        """Provide monitoring help."""
        return {
            "help_type": "monitoring",
            "response": "📊 **Monitoring Help**\n\nHere's how to monitor effectively:",
            "steps": [
                "1. Check the main dashboard",
                "2. Review status indicators",
                "3. Analyze performance metrics",
                "4. Check recent activity logs",
                "5. Set up alerts if needed",
            ],
            "metrics": [
                "System status (online/offline)",
                "Performance indicators",
                "Error rates",
                "Resource usage",
                "Activity levels",
            ],
        }

    async def _provide_general_help(self, query: str) -> Dict[str, Any]:
        """Provide general help."""
        return {
            "help_type": "general",
            "response": "💡 **General Help**\n\nI'm here to help you with the AQUAL system:",
            "capabilities": [
                "📚 Feature documentation and manuals",
                "🔧 Troubleshooting and problem solving",
                "⚙️ Configuration assistance",
                "📊 Monitoring and status checking",
                "🚀 Optimization suggestions",
                "🔗 Integration guidance",
            ],
            "suggestions": [
                "Be specific about what you're trying to do",
                "Include any error messages you see",
                "Describe what you've already tried",
                "Ask for step-by-step guidance",
            ],
        }

    def get_documentation_summary(self) -> Dict[str, Any]:
        """Get comprehensive documentation summary."""
        doc_summary = self.doc_agent.get_documentation_summary()

        # Add orchestrator stats
        try:
            with open(self.interactions_log, "r") as f:
                interaction_data = json.load(f)
        except:
            interaction_data = {"total_interactions": 0, "interactions": []}

        return {
            **doc_summary,
            "orchestrator_stats": {
                "total_help_interactions": interaction_data.get(
                    "total_interactions", 0
                ),
                "last_help_interaction": interaction_data.get("last_updated"),
                "common_intents": self._get_common_intents(
                    interaction_data.get("interactions", [])
                ),
            },
        }

    def _get_common_intents(self, interactions: List[Dict[str, Any]]) -> Dict[str, int]:
        """Analyze common intents from interactions."""
        intents = {}
        for interaction in interactions:
            intent = interaction.get("intent", "unknown")
            intents[intent] = intents.get(intent, 0) + 1

        # Return top 5 intents
        return dict(sorted(intents.items(), key=lambda x: x[1], reverse=True)[:5])


# Global instance
documentation_orchestrator = DocumentationOrchestrator(PROJECT_ROOT)


# Example usage functions
async def get_contextual_help(feature_name: str, user_action: str) -> Dict[str, Any]:
    """Get contextual help for a feature."""
    return await documentation_orchestrator.provide_contextual_help(
        feature_name, user_action
    )


async def get_smart_help(query: str) -> Dict[str, Any]:
    """Get smart help for a query."""
    return await documentation_orchestrator.get_smart_help(query)


def get_documentation_status() -> Dict[str, Any]:
    """Get documentation system status."""
    return documentation_orchestrator.get_documentation_summary()
