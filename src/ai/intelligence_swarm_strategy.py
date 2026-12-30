#!/usr/bin/env python3
"""
Intelligence Swarm Strategy - Complete Mixture of Experts Implementation
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.chatbot_manager import get_assistant_for_user
from src.ai.expert_agents import ExpertAgentTeam, Expertise
from src.ai.success_manager import SuccessManager


class IntelligenceSwarmStrategy:
    """
    Complete Mixture of Experts implementation following your exact architecture:

    USER INPUT → MANAGER CHATBOT → EXPERT AGENTS → MoE AGGREGATOR → ACTIONABLE RECOMMENDATIONS → TEAM IMPROVEMENT
    """

    def __init__(self):
        self.expert_team = ExpertAgentTeam()
        self.success_manager = SuccessManager()
        self.session_history = []

        print("🧠 Intelligence Swarm Strategy initialized")
        print(
            "🎯 Architecture: User → Manager → Experts → Aggregator → Recommendations → Improvement"
        )

    def process_user_input(self, user_input: str, user_context: Dict = None) -> Dict:
        """
        Complete pipeline following your architecture
        """
        print(f"\n🔥 PROCESSING USER INPUT: '{user_input}'")

        # Step 1: MANAGER CHATBOT (Router/Orchestrator)
        print("\n🤖 STEP 1: Manager Chatbot analyzing request...")
        manager_analysis = self._manager_chatbot_analysis(user_input, user_context)

        # Step 2: EXPERT AGENTS (Specialized Knowledge)
        print("\n👥 STEP 2: Expert Agents providing specialized analysis...")
        expert_analyses = self._get_expert_analyses(manager_analysis)

        # Step 3: MoE AGGREGATOR (Combine Expert Outputs)
        print("\n🔄 STEP 3: MoE Aggregator combining expert insights...")
        aggregated_insights = self._aggregate_expert_outputs(expert_analyses)

        # Step 4: ACTIONABLE RECOMMENDATIONS
        print("\n📋 STEP 4: Generating actionable recommendations...")
        recommendations = self._generate_actionable_recommendations(
            aggregated_insights, expert_analyses, manager_analysis
        )

        # Step 5: TEAM IMPROVEMENT
        print("\n🚀 STEP 5: Planning team improvement...")
        improvement_plan = self._plan_team_improvement(recommendations)

        # Complete result
        result = {
            "user_input": user_input,
            "timestamp": datetime.now().isoformat(),
            "manager_analysis": manager_analysis,
            "expert_analyses": expert_analyses,
            "aggregated_insights": aggregated_insights,
            "actionable_recommendations": recommendations,
            "team_improvement": improvement_plan,
            "success_metrics": self._calculate_success_metrics(),
        }

        # Update success metrics
        self._update_success_metrics(result)

        # Store in session history
        self.session_history.append(result)

        return result

    def _manager_chatbot_analysis(
        self, user_input: str, user_context: Dict = None
    ) -> Dict:
        """
        MANAGER CHATBOT - Routes and orchestrates the request
        """
        # Simulate manager analysis
        analysis = {
            "intent": self._classify_intent(user_input),
            "complexity": self._assess_complexity(user_input),
            "required_experts": self._select_required_experts(user_input),
            "priority": self._assess_priority(user_input),
            "context": user_context or {},
        }

        print(f"   🎯 Intent: {analysis['intent']}")
        print(f"   📊 Complexity: {analysis['complexity']}")
        print(
            f"   👥 Required Experts: {[e.value for e in analysis['required_experts']]}"
        )

        return analysis

    def _get_expert_analyses(self, manager_analysis: Dict) -> List[Dict]:
        """
        EXPERT AGENTS - Provide specialized knowledge
        """
        problem = {
            "title": f"Analysis for: {manager_analysis['intent']}",
            "description": f"User request with {manager_analysis['complexity']} complexity",
            "intent": manager_analysis["intent"],
            "priority": manager_analysis["priority"],
        }

        # Get analyses from selected experts
        expert_analyses = []
        for expertise in manager_analysis["required_experts"]:
            if expertise in self.expert_team.agents:
                analysis = self.expert_team.agents[expertise].analyze_problem(problem)
                expert_analyses.append(analysis)
                print(
                    f"   ✅ {expertise.value}: Confidence {analysis['confidence']:.2f}"
                )

        return expert_analyses

    def _aggregate_expert_outputs(self, expert_analyses: List[Dict]) -> Dict:
        """
        MoE AGGREGATOR - Combine expert outputs
        """
        if not expert_analyses:
            return {"status": "no_expert_analyses"}

        # Use existing collaborative insights method
        aggregated = self.expert_team.generate_collaborative_insights(expert_analyses)

        # Handle both dict and list returns
        if isinstance(aggregated, list):
            aggregated = {
                "collaborative_insights": aggregated,
                "overall_confidence": sum(
                    a.get("confidence", 0) for a in expert_analyses
                )
                / len(expert_analyses),
                "patterns": [],
                "synergies": [],
                "conflicts": [],
            }

        print(f"   🧠 Combined insights from {len(expert_analyses)} experts")
        print(f"   📊 Team confidence: {aggregated.get('overall_confidence', 0):.2f}")

        return aggregated

    def _generate_actionable_recommendations(
        self,
        aggregated_insights: Dict,
        expert_analyses: List[Dict],
        manager_analysis: Dict,
    ) -> List[Dict]:
        """
        ACTIONABLE RECOMMENDATIONS - Convert insights to actions
        """
        recommendations = []

        # Generate recommendations based on expert analyses
        for analysis in expert_analyses:
            expertise = analysis.get("expertise", "Unknown")
            confidence = analysis.get("confidence", 0.0)

            # Generate specific recommendations based on expertise
            if confidence > 0.7:  # Only use high-confidence analyses
                recs = self._generate_expertise_recommendations(
                    expertise, manager_analysis["intent"]
                )
                for rec in recs:
                    recommendations.append(
                        {
                            "rank": len(recommendations) + 1,
                            "action": rec,
                            "priority": "High" if confidence > 0.85 else "Medium",
                            "expertise": expertise,
                            "estimated_impact": f"{int(confidence * 100)}%",
                            "effort": "Low" if confidence > 0.9 else "Medium",
                            "confidence": confidence,
                        }
                    )

        # Add collaborative insights as recommendations
        if "collaborative_insights" in aggregated_insights:
            for insight in aggregated_insights["collaborative_insights"]:
                if isinstance(insight, str) and len(insight) > 10:
                    recommendations.append(
                        {
                            "rank": len(recommendations) + 1,
                            "action": insight,
                            "priority": "Medium",
                            "expertise": "Collaborative",
                            "estimated_impact": "75%",
                            "effort": "Medium",
                            "confidence": 0.8,
                        }
                    )

        # Sort by confidence and rank
        recommendations.sort(key=lambda x: (x["confidence"], x["rank"]), reverse=True)

        # Re-rank after sorting
        for i, rec in enumerate(recommendations):
            rec["rank"] = i + 1

        print(f"   📋 Generated {len(recommendations)} actionable recommendations")

        return recommendations

    def _generate_expertise_recommendations(self, expertise, intent: str) -> List[str]:
        """Generate specific recommendations based on expertise and intent"""
        recommendations = []

        # Performance recommendations
        if expertise == "⚡ Performance":
            recommendations = [
                "Implementiere einen Caching-Layer (Redis/Memcached) für häufig abgerufene Daten",
                "Optimiere Datenbank-Abfragen mit EXPLAIN-Analyse und gezielten Indizes",
                "Nutze asynchrone Tasks für zeitintensive Operationen (Celery/RQ)",
                "Implementiere Connection Pooling für Datenbankverbindungen",
                "Führe Code Profiling durch und optimiere Hotspots",
            ]

        # Security recommendations
        elif expertise == "🔒 Security":
            recommendations = [
                "Implementiere JWT-basierte Authentifizierung mit Token Rotation",
                "Füge Rate Limiting und DDoS Protection hinzu",
                "Nutze HTTPS Everywhere und sichere Header",
                "Implementiere Input Validation und Sanitization",
                "Führe regelmäßige Security Audits durch",
            ]

        # Architecture recommendations
        elif expertise == "🏗️ Architecture":
            recommendations = [
                "Entwerfe eine modulare Microservices-Architektur",
                "Implementiere Event-Driven Architecture mit Message Queues",
                "Führe Domain-Driven Design (DDD) Prinzipien ein",
                "Nutze Containerisierung mit Docker",
                "Implementiere API Gateway Pattern",
            ]

        # UX recommendations
        elif expertise == "🎨 User Experience":
            recommendations = [
                "Implementiere Responsive Design für mobile Geräte",
                "Füge Loading States und Skeleton Screens hinzu",
                "Optimiere User Journey mit A/B Testing",
                "Implementiere Accessibility Standards (WCAG)",
                "Füge Progressive Web App (PWA) Features hinzu",
            ]

        # Integration recommendations
        elif expertise == "🔗 Integration":
            recommendations = [
                "Implementiere RESTful API mit OpenAPI Dokumentation",
                "Nutze GraphQL für flexible Datenabfragen",
                "Führe Webhook Integration für Echtzeit-Updates ein",
                "Implementiere API Versioning Strategy",
                "Nutze Message Broker für Service-Kommunikation",
            ]

        # AI/ML recommendations
        elif expertise == "🤖 AI/ML":
            recommendations = [
                "Implementiere Machine Learning Pipeline mit MLflow",
                "Nutze Feature Engineering für bessere Model Performance",
                "Führe Model Monitoring und Drift Detection ein",
                "Implementiere A/B Testing für Modelle",
                "Nutze Ensemble Methods für bessere Vorhersagen",
            ]

        # DevOps recommendations
        elif expertise == "🚀 DevOps":
            recommendations = [
                "Implementiere CI/CD Pipeline mit GitHub Actions",
                "Nutze Infrastructure as Code (Terraform)",
                "Führe Automated Testing und Code Quality Checks ein",
                "Implementiere Monitoring und Alerting (Prometheus/Grafana)",
                "Nutze Blue-Green Deployment Strategie",
            ]

        # Data recommendations
        elif expertise == "📊 Data":
            recommendations = [
                "Implementiere Data Warehouse mit Snowflake/BigQuery",
                "Nutze ETL Pipeline mit Apache Airflow",
                "Führe Data Governance und Lineage Tracking ein",
                "Implementiere Real-time Analytics mit Kafka",
                "Nutze Data Visualization Tools (Tableau/Power BI)",
            ]

        # Default recommendations
        else:
            recommendations = [
                "Analysiere aktuelle Systemarchitektur und identifiziere Schwachstellen",
                "Implementiere Best Practices für Code Quality und Testing",
                "Führe Performance Monitoring und Optimierung durch",
                "Nutze Agile Methoden für Projektmanagement",
                "Implementiere Continuous Improvement Prozesse",
            ]

        # Filter based on intent
        if intent == "security":
            return [
                r
                for r in recommendations
                if "security" in r.lower() or "auth" in r.lower() or "rate" in r.lower()
            ]
        elif intent == "performance":
            return [
                r
                for r in recommendations
                if "performance" in r.lower()
                or "cache" in r.lower()
                or "optim" in r.lower()
            ]
        elif intent == "architecture":
            return [
                r
                for r in recommendations
                if "architect" in r.lower()
                or "design" in r.lower()
                or "pattern" in r.lower()
            ]

        return recommendations[:3]  # Return top 3 recommendations

    def _plan_team_improvement(self, recommendations: List[Dict]) -> Dict:
        """
        TEAM IMPROVEMENT - Plan how to improve based on recommendations
        """
        improvement_plan = {
            "immediate_actions": [],
            "skill_development": [],
            "process_improvements": [],
            "tool_requirements": [],
        }

        for rec in recommendations:
            if rec["priority"] == "High" and rec["effort"] == "Low":
                improvement_plan["immediate_actions"].append(rec["action"])
            elif "skill" in rec["action"].lower() or "learn" in rec["action"].lower():
                improvement_plan["skill_development"].append(rec["action"])
            elif (
                "process" in rec["action"].lower()
                or "workflow" in rec["action"].lower()
            ):
                improvement_plan["process_improvements"].append(rec["action"])
            elif (
                "tool" in rec["action"].lower() or "implement" in rec["action"].lower()
            ):
                improvement_plan["tool_requirements"].append(rec["action"])

        print(f"   🚀 Team improvement plan created")
        print(f"   ⚡ Immediate actions: {len(improvement_plan['immediate_actions'])}")

        return improvement_plan

    def _classify_intent(self, user_input: str) -> str:
        """Classify user intent"""
        user_input_lower = user_input.lower()

        if any(word in user_input_lower for word in ["fix", "error", "bug", "issue"]):
            return "problem_solving"
        elif any(
            word in user_input_lower for word in ["improve", "optimize", "better"]
        ):
            return "optimization"
        elif any(
            word in user_input_lower for word in ["architecture", "design", "structure"]
        ):
            return "architecture"
        elif any(
            word in user_input_lower for word in ["security", "vulnerability", "threat"]
        ):
            return "security"
        elif any(word in user_input_lower for word in ["performance", "speed", "slow"]):
            return "performance"
        else:
            return "general_inquiry"

    def _assess_complexity(self, user_input: str) -> str:
        """Assess request complexity"""
        if len(user_input) < 20:
            return "Low"
        elif len(user_input) < 100:
            return "Medium"
        else:
            return "High"

    def _select_required_experts(self, user_input: str) -> List[Expertise]:
        """Select required experts based on input"""
        user_input_lower = user_input.lower()
        required = []

        if any(
            word in user_input_lower for word in ["architecture", "design", "structure"]
        ):
            required.append(Expertise.ARCHITECTURE)
        if any(
            word in user_input_lower
            for word in ["user", "ux", "interface", "experience"]
        ):
            required.append(Expertise.USER_EXPERIENCE)
        if any(
            word in user_input_lower
            for word in ["performance", "speed", "slow", "fast"]
        ):
            required.append(Expertise.PERFORMANCE)
        if any(
            word in user_input_lower for word in ["security", "vulnerability", "threat"]
        ):
            required.append(Expertise.SECURITY)
        if any(word in user_input_lower for word in ["integrate", "connect", "api"]):
            required.append(Expertise.INTEGRATION)
        if any(word in user_input_lower for word in ["ai", "ml", "learning", "model"]):
            required.append(Expertise.AI_ML)
        if any(word in user_input_lower for word in ["deploy", "devops", "ci/cd"]):
            required.append(Expertise.DEVOPS)
        if any(word in user_input_lower for word in ["data", "analytics", "metrics"]):
            required.append(Expertise.DATA)

        # Default to architecture and performance if no specific matches
        if not required:
            required = [Expertise.ARCHITECTURE, Expertise.PERFORMANCE]

        return required

    def _assess_priority(self, user_input: str) -> str:
        """Assess request priority"""
        user_input_lower = user_input.lower()

        if any(
            word in user_input_lower
            for word in ["urgent", "critical", "broken", "fail"]
        ):
            return "High"
        elif any(
            word in user_input_lower for word in ["important", "priority", "soon"]
        ):
            return "Medium"
        else:
            return "Low"

    def _calculate_success_metrics(self) -> Dict:
        """Calculate current success metrics"""
        return self.success_manager.get_success_report()

    def _update_success_metrics(self, result: Dict):
        """Update success metrics based on result"""
        # Update autonomous fixes
        attempts = len(result["expert_analyses"])
        successful = len(
            [a for a in result["expert_analyses"] if a.get("confidence", 0) > 0.7]
        )
        self.success_manager.update_autonomous_fixes(attempts, successful)

        # Update learning
        patterns = len(result["aggregated_insights"].get("patterns", []))
        self.success_manager.update_learning(patterns)

    def get_session_summary(self) -> Dict:
        """Get complete session summary"""
        return {
            "total_requests": len(self.session_history),
            "success_rate": self.success_manager.metrics["autonomous_fixes"][
                "success_rate"
            ],
            "expert_utilization": self._get_expert_utilization(),
            "improvement_areas": self._identify_improvement_areas(),
            "overall_status": self.success_manager.calculate_overall_status(),
        }

    def _get_expert_utilization(self) -> Dict:
        """Get expert utilization statistics"""
        utilization = {expertise.value: 0 for expertise in Expertise}

        for session in self.session_history:
            for analysis in session.get("expert_analyses", []):
                expertise = analysis.get("expertise", "")
                if expertise in utilization:
                    utilization[expertise] += 1

        return utilization

    def _identify_improvement_areas(self) -> List[str]:
        """Identify areas needing improvement"""
        areas = []

        success_rate = self.success_manager.metrics["autonomous_fixes"]["success_rate"]
        if success_rate < 95:
            areas.append("Improve expert analysis accuracy")

        if len(self.session_history) < 10:
            areas.append("Increase system usage for learning")

        return areas


if __name__ == "__main__":
    # Test the Intelligence Swarm Strategy
    swarm = IntelligenceSwarmStrategy()

    # Test with various user inputs
    test_inputs = [
        "How can we improve our system architecture?",
        "We have performance issues in our application",
        "Security vulnerabilities need to be addressed",
        "How should we integrate with external APIs?",
    ]

    for user_input in test_inputs:
        print("\n" + "=" * 80)
        result = swarm.process_user_input(user_input)

        print(f"\n🎯 RESULT FOR: '{user_input}'")
        print(f"📊 Manager Intent: {result['manager_analysis']['intent']}")
        print(f"👥 Experts Used: {len(result['expert_analyses'])}")
        print(f"📋 Recommendations: {len(result['actionable_recommendations'])}")
        print(
            f"🚀 Improvement Actions: {len(result['team_improvement']['immediate_actions'])}"
        )

    # Get session summary
    print("\n" + "=" * 80)
    print("📊 SESSION SUMMARY")
    summary = swarm.get_session_summary()
    print(f"Total Requests: {summary['total_requests']}")
    print(f"Success Rate: {summary['success_rate']:.1f}%")
    print(f"Overall Status: {summary['overall_status']}")

    if summary["improvement_areas"]:
        print("\n🔧 Improvement Areas:")
        for area in summary["improvement_areas"]:
            print(f"  • {area}")
