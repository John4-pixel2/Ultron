#!/usr/bin/env python3
"""
Enhanced CLI with Smart Defaults and Explain Mode
Intelligent command routing with auto-detection and transparency
"""

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SmartCLI:
    """
    Enhanced CLI with intelligent defaults and explain mode.
    
    Features:
    - Auto-detection of request type and specialist
    - Smart defaults based on project context
    - Explain mode for transparency
    - Interactive approval workflow
    - Configuration management
    """
    
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)
        self.config = self._load_config()
        self.agent_router = None
        self._init_agent_router()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load project configuration with smart defaults"""
        config_file = self.project_root / ".aqual" / "config.yaml"
        
        # Default smart configuration
        default_config = {
            "defaults": {
                "ci_optimization": {
                    "auto_apply_risk_threshold": "LOW",
                    "require_approval_for": ["memory_changes", "dependency_updates"],
                    "cache_solutions": True,
                    "parallel_threshold": 10
                },
                "error_learning": {
                    "auto_apply_risk_threshold": "LOW",
                    "use_ipc_for_complex_errors": True,
                    "confidence_threshold": 0.7
                },
                "routing": {
                    "explain_by_default": False,
                    "show_confidence_scores": True,
                    "interactive_approval": True
                }
            },
            "keywords": {
                "ci": ["ci", "workflow", "build", "test", "github actions", "yaml", "yml"],
                "code": ["error", "bug", "fix", "refactor", "optimize", "performance"],
                "security": ["security", "auth", "permission", "vulnerability", "rls"],
                "learning": ["learn", "train", "improve", "adapt", "optimize"],
                "architecture": ["architecture", "design", "pattern", "structure", "impact"]
            }
        }
        
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    import yaml
                    user_config = yaml.safe_load(f)
                    # Merge with defaults
                    return self._merge_configs(default_config, user_config)
            except Exception as e:
                logger.warning(f"Could not load config, using defaults: {e}")
        
        return default_config
    
    def _merge_configs(self, default: Dict, user: Dict) -> Dict:
        """Deep merge user config with defaults"""
        result = default.copy()
        
        for key, value in user.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def _init_agent_router(self):
        """Initialize agent router"""
        try:
            from core.agent_router import AgentRouter
            self.agent_router = AgentRouter(self.project_root)
        except Exception as e:
            logger.error(f"Could not initialize agent router: {e}")
            self.agent_router = None
    
    def route_command(self, user_input: str, explain: bool = None, auto_apply: bool = False) -> Dict[str, Any]:
        """
        Route user command with intelligent analysis and explanation.
        
        Args:
            user_input: User's command/request
            explain: Force explanation mode
            auto_apply: Auto-apply low-risk suggestions
        
        Returns:
            Routing result with analysis and recommendations
        """
        logger.info(f"🎯 Routing command: {user_input}")
        
        # 1. Analyze user input
        analysis = self._analyze_user_input(user_input)
        
        # 2. Determine if explanation is needed
        should_explain = explain or self.config["defaults"]["routing"]["explain_by_default"]
        
        # 3. Route to appropriate specialist
        if self.agent_router:
            routing_result = self._route_to_specialist(analysis)
        else:
            routing_result = {"error": "Agent router not available"}
        
        # 4. Generate response
        response = {
            "user_input": user_input,
            "analysis": analysis,
            "routing": routing_result,
            "explanation": self._generate_explanation(analysis, routing_result) if should_explain else None,
            "recommendations": self._generate_recommendations(analysis, routing_result),
            "auto_apply_suggestions": self._get_auto_apply_suggestions(routing_result, auto_apply),
            "next_steps": self._generate_next_steps(analysis, routing_result),
            "config_used": self._get_relevant_config(analysis["category"])
        }
        
        return response
    
    def _analyze_user_input(self, user_input: str) -> Dict[str, Any]:
        """Analyze user input to determine category and intent"""
        input_lower = user_input.lower()
        
        # Category detection
        category = None
        confidence = 0.0
        keywords_found = []
        
        for category_name, keywords in self.config["keywords"].items():
            matches = sum(1 for kw in keywords if kw in input_lower)
            if matches > 0:
                category_confidence = matches / len(keywords)
                if category_confidence > confidence:
                    confidence = category_confidence
                    category = category_name
                    keywords_found = [kw for kw in keywords if kw in input_lower]
        
        # Risk level assessment
        risk_level = self._assess_risk_level(input_lower)
        
        # Complexity assessment
        complexity = self._assess_complexity(user_input)
        
        return {
            "category": category,
            "confidence": confidence,
            "keywords_found": keywords_found,
            "risk_level": risk_level,
            "complexity": complexity,
            "input_length": len(user_input),
            "specific_elements": self._extract_specific_elements(user_input)
        }
    
    def _assess_risk_level(self, input_lower: str) -> str:
        """Assess risk level of the request"""
        high_risk_keywords = ["delete", "remove", "production", "deploy", "security", "auth"]
        medium_risk_keywords = ["modify", "update", "change", "optimize", "refactor"]
        
        if any(kw in input_lower for kw in high_risk_keywords):
            return "HIGH"
        elif any(kw in input_lower for kw in medium_risk_keywords):
            return "MEDIUM"
        else:
            return "LOW"
    
    def _assess_complexity(self, user_input: str) -> str:
        """Assess complexity of the request"""
        if len(user_input) > 200:
            return "HIGH"
        elif len(user_input) > 100:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _extract_specific_elements(self, user_input: str) -> List[str]:
        """Extract specific elements like file names, patterns, etc."""
        elements = []
        
        # File patterns
        import re
        file_patterns = re.findall(r'[\w\-_]+\.(py|js|yaml|yml|json|md)', user_input)
        elements.extend(file_patterns)
        
        # Workflow names
        workflow_patterns = re.findall(r'[\w\-_]+\.ya?ml', user_input)
        elements.extend(workflow_patterns)
        
        # Error types
        error_patterns = re.findall(r'[A-Z][a-zA-Z]*Error', user_input)
        elements.extend(error_patterns)
        
        return list(set(elements))
    
    def _route_to_specialist(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Route to appropriate specialist based on analysis"""
        if not self.agent_router:
            return {"error": "Agent router not available"}
        
        category = analysis["category"]
        risk_level = analysis["risk_level"]
        
        # Map categories to specialists
        specialist_mapping = {
            "ci": "ci_optimization",
            "code": "error_learning",
            "security": "security_agent",
            "learning": "self_awareness",
            "architecture": "architecture_analyzer"
        }
        
        specialist = specialist_mapping.get(category, "general")
        
        # Check if specialist is available
        try:
            if hasattr(self.agent_router, 'agents') and specialist in self.agent_router.agents:
                agent = self.agent_router.agents[specialist]
                
                # Handle both single agents and specialist dictionaries
                if isinstance(agent, dict):
                    agent_name = list(agent.keys())[0]
                    agent_instance = agent[agent_name]
                else:
                    agent_name = specialist
                    agent_instance = agent
                
                return {
                    "specialist": agent_name,
                    "agent": agent_instance,
                    "available": True,
                    "confidence": analysis["confidence"],
                    "risk_level": risk_level
                }
            else:
                return {
                    "specialist": specialist,
                    "available": False,
                    "reason": f"Specialist {specialist} not available"
                }
        except Exception as e:
            return {"error": f"Routing failed: {e}"}
    
    def _generate_explanation(self, analysis: Dict[str, Any], routing: Dict[str, Any]) -> str:
        """Generate explanation of the routing decision"""
        explanation = []
        
        explanation.append("🔍 **Input Analysis:**")
        explanation.append(f"   • Category: {analysis['category'] or 'Unknown'}")
        explanation.append(f"   • Confidence: {analysis['confidence']:.2f}")
        explanation.append(f"   • Risk Level: {analysis['risk_level']}")
        explanation.append(f"   • Keywords found: {', '.join(analysis['keywords_found'])}")
        
        if analysis['specific_elements']:
            explanation.append(f"   • Specific elements: {', '.join(analysis['specific_elements'])}")
        
        explanation.append("")
        explanation.append("🎯 **Routing Decision:**")
        
        if "error" in routing:
            explanation.append(f"   • Error: {routing['error']}")
        else:
            explanation.append(f"   • Selected Specialist: {routing['specialist']}")
            explanation.append(f"   • Available: {'✅' if routing['available'] else '❌'}")
            explanation.append(f"   • Confidence: {routing.get('confidence', 0):.2f}")
        
        explanation.append("")
        explanation.append("⚙️ **Configuration Applied:**")
        
        relevant_config = self._get_relevant_config(analysis["category"])
        for key, value in relevant_config.items():
            explanation.append(f"   • {key}: {value}")
        
        return "\n".join(explanation)
    
    def _generate_recommendations(self, analysis: Dict[str, Any], routing: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Risk-based recommendations
        if analysis["risk_level"] == "HIGH":
            recommendations.append("⚠️ High risk detected - manual review recommended")
            recommendations.append("📋 Create backup before applying changes")
        elif analysis["risk_level"] == "MEDIUM":
            recommendations.append("⚡ Medium risk - consider testing in staging first")
        
        # Category-specific recommendations
        if analysis["category"] == "ci":
            recommendations.append("🚀 Check workflow syntax before applying")
            recommendations.append("📊 Monitor build performance after changes")
        elif analysis["category"] == "code":
            recommendations.append("🧪 Run tests after applying fixes")
            recommendations.append("📚 Check for similar error patterns")
        elif analysis["category"] == "security":
            recommendations.append("🔐 Review security implications carefully")
            recommendations.append("🛡️ Ensure compliance with security policies")
        
        # Specialist availability
        if not routing.get("available", True):
            recommendations.append(f"🔧 Consider installing {routing.get('specialist', 'unknown')} specialist")
        
        return recommendations
    
    def _get_auto_apply_suggestions(self, routing: Dict[str, Any], auto_apply: bool) -> List[Dict[str, Any]]:
        """Get suggestions that can be auto-applied"""
        suggestions = []
        
        if not auto_apply:
            return suggestions
        
        risk_level = routing.get("risk_level", "LOW")
        category = routing.get("specialist", "")
        
        # Check configuration for auto-apply threshold
        if category in self.config["defaults"]:
            category_config = self.config["defaults"][category]
            threshold = category_config.get("auto_apply_risk_threshold", "LOW")
            
            if risk_level.upper() <= threshold.upper():
                # Low-risk suggestions can be auto-applied
                suggestions.append({
                    "action": "auto_apply",
                    "description": f"Auto-applying {category} suggestions",
                    "risk_level": risk_level,
                    "safe": True
                })
            else:
                # Higher-risk suggestions need approval
                suggestions.append({
                    "action": "requires_approval",
                    "description": f"Manual approval required for {category}",
                    "risk_level": risk_level,
                    "safe": False
                })
        
        return suggestions
    
    def _generate_next_steps(self, analysis: Dict[str, Any], routing: Dict[str, Any]) -> List[str]:
        """Generate next steps for the user"""
        steps = []
        
        specialist = routing.get("specialist", "")
        
        if specialist == "ci_optimization":
            steps.extend([
                "1. Review current workflow files",
                "2. Test optimization in staging",
                "3. Monitor performance metrics",
                "4. Apply to production with monitoring"
            ])
        elif specialist == "error_learning":
            steps.extend([
                "1. Analyze error patterns and context",
                "2. Review suggested solutions",
                "3. Test fixes in development environment",
                "4. Apply and monitor for recurrence"
            ])
        elif specialist == "security_agent":
            steps.extend([
                "1. Validate security vulnerability",
                "2. Review fix for side effects",
                "3. Test in isolated environment",
                "4. Deploy with security monitoring"
            ])
        else:
            steps.extend([
                "1. Review analysis results",
                "2. Consult relevant documentation",
                "3. Test proposed changes",
                "4. Monitor after implementation"
            ])
        
        return steps
    
    def _get_relevant_config(self, category: Optional[str]) -> Dict[str, Any]:
        """Get relevant configuration for the category"""
        if not category or category not in self.config["defaults"]:
            return {}
        
        return self.config["defaults"][category]
    
    def interactive_approval(self, response: Dict[str, Any]) -> bool:
        """Interactive approval workflow for user"""
        if not self.config["defaults"]["routing"]["interactive_approval"]:
            return True
        
        print("\n🤔 **Interactive Approval Required:**")
        print(f"Specialist: {response['routing'].get('specialist', 'unknown')}")
        print(f"Risk Level: {response['routing'].get('risk_level', 'unknown')}")
        
        auto_suggestions = response.get("auto_apply_suggestions", [])
        if auto_suggestions:
            print("\n📋 **Auto-Apply Suggestions:**")
            for i, suggestion in enumerate(auto_suggestions, 1):
                status = "✅ SAFE" if suggestion["safe"] else "⚠️ REQUIRES REVIEW"
                print(f"  {i}. {suggestion['description']} [{status}]")
        
        print("\nOptions:")
        print("  1. Proceed with all suggestions")
        print("  2. Review each suggestion individually")
        print("  3. Cancel operation")
        
        while True:
            choice = input("\nYour choice (1-3): ").strip()
            if choice == "1":
                return True
            elif choice == "2":
                return self._detailed_approval(auto_suggestions)
            elif choice == "3":
                return False
            else:
                print("Invalid choice. Please enter 1, 2, or 3.")
    
    def _detailed_approval(self, suggestions: List[Dict[str, Any]]) -> bool:
        """Detailed approval for each suggestion"""
        approved = []
        
        for i, suggestion in enumerate(suggestions, 1):
            print(f"\n📝 Suggestion {i}: {suggestion['description']}")
            print(f"   Risk Level: {suggestion['risk_level']}")
            print(f"   Safe: {'✅' if suggestion['safe'] else '❌'}")
            
            choice = input(f"Approve this suggestion? (y/n): ").strip().lower()
            if choice == 'y':
                approved.append(i)
                print(f"✅ Approved suggestion {i}")
            else:
                print(f"❌ Rejected suggestion {i}")
        
        return len(approved) > 0

def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(description="Enhanced AQUAL CLI with Smart Defaults")
    parser.add_argument("command", help="Command or request to process")
    parser.add_argument("--explain", action="store_true", help="Explain routing decision")
    parser.add_argument("--auto-apply", action="store_true", help="Auto-apply low-risk suggestions")
    parser.add_argument("--config", help="Show configuration for category")
    parser.add_argument("--interactive", action="store_true", help="Interactive approval mode")
    
    args = parser.parse_args()
    
    # Initialize CLI
    cli = SmartCLI(Path("."))
    
    # Handle config request
    if args.config:
        config = cli._get_relevant_config(args.config)
        print(f"Configuration for '{args.config}':")
        print(json.dumps(config, indent=2))
        return
    
    # Route command
    response = cli.route_command(args.command, explain=args.explain, auto_apply=args.auto_apply)
    
    # Display explanation if requested
    if response.get("explanation"):
        print(response["explanation"])
        print()
    
    # Display routing result
    routing = response.get("routing", {})
    if "error" in routing:
        print(f"❌ Error: {routing['error']}")
        return
    
    print(f"🎯 Routed to: {routing.get('specialist', 'unknown')}")
    print(f"📊 Confidence: {routing.get('confidence', 0):.2f}")
    print(f"⚠️ Risk Level: {routing.get('risk_level', 'unknown')}")
    
    # Display recommendations
    recommendations = response.get("recommendations", [])
    if recommendations:
        print("\n💡 **Recommendations:**")
        for rec in recommendations:
            print(f"   {rec}")
    
    # Display auto-apply suggestions
    auto_suggestions = response.get("auto_apply_suggestions", [])
    if auto_suggestions:
        print("\n🚀 **Auto-Apply Suggestions:**")
        for suggestion in auto_suggestions:
            status = "✅" if suggestion["safe"] else "⚠️"
            print(f"   {status} {suggestion['description']}")
    
    # Interactive approval
    if args.interactive or not args.auto_apply:
        approved = cli.interactive_approval(response)
        if approved:
            print("\n✅ Approved - proceeding with implementation")
        else:
            print("\n❌ Cancelled - no changes made")
            return
    
    # Display next steps
    next_steps = response.get("next_steps", [])
    if next_steps:
        print("\n📋 **Next Steps:**")
        for step in next_steps:
            print(f"   {step}")
    
    print(f"\n🎉 Command processed successfully!")

if __name__ == "__main__":
    main()
