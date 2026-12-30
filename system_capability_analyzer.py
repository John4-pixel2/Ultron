#!/usr/bin/env python3
"""
System Capability Analyzer & Optimizer Somalier.

Analyzes all learned techniques, tracks system growth, and provides
accurate capability assessments with confidence scores and optimization recommendations.
"""

import asyncio
import json
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class CapabilityType(Enum):
    """Types of system capabilities."""

    TECHNICAL = "technical"
    ANALYTICAL = "analytical"
    CREATIVE = "creative"
    OPTIMIZATION = "optimization"
    LEARNING = "learning"
    INTEGRATION = "integration"
    SECURITY = "security"
    PERFORMANCE = "performance"


class CapabilityLevel(Enum):
    """Capability proficiency levels."""

    BASIC = "basic"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"
    MASTER = "master"


@dataclass
class SystemCapability:
    """Represents a system capability."""

    capability_id: str
    name: str
    type: CapabilityType
    level: CapabilityLevel
    confidence: float  # 0.0 to 1.0
    description: str
    learned_from: List[str] = field(default_factory=list)
    applications: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)
    improvement_suggestions: List[str] = field(default_factory=list)
    last_updated: datetime = field(default_factory=datetime.now)


@dataclass
class FrameworkAnalysis:
    """Represents framework capability analysis."""

    analysis_id: str
    framework_name: str
    overall_confidence: float
    capability_breakdown: Dict[str, float]
    strengths: List[str]
    weaknesses: List[str]
    optimization_opportunities: List[Dict[str, Any]]
    growth_potential: float
    recommendations: List[str]
    analyzed_at: datetime = field(default_factory=datetime.now)


@dataclass
class ProjectGoalAssessment:
    """Represents project goal feasibility assessment."""

    assessment_id: str
    project_goal: str
    feasibility_score: float
    required_capabilities: List[str]
    available_capabilities: List[str]
    capability_gaps: List[str]
    implementation_confidence: float
    estimated_effort: str
    risks: List[str]
    recommendations: List[str]
    assessed_at: datetime = field(default_factory=datetime.now)


class SystemCapabilityAnalyzer:
    """System Capability Analyzer & Optimizer Somalier."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.capabilities_db = (
            project_root / ".mission_data" / "system_capabilities.json"
        )
        self.framework_analysis_db = (
            project_root / ".mission_data" / "framework_analysis.json"
        )
        self.learning_patterns_db = (
            project_root / ".mission_data" / "learning_patterns.json"
        )

        self._initialize_analyzer()
        self._load_existing_capabilities()
        self._analyze_system_growth()

    def _initialize_analyzer(self):
        """Initialize capability analyzer."""
        self.capabilities_db.parent.mkdir(exist_ok=True)
        self.framework_analysis_db.parent.mkdir(exist_ok=True)
        self.learning_patterns_db.parent.mkdir(exist_ok=True)

        if not self.capabilities_db.exists():
            initial_caps = {
                "capabilities": {},
                "capability_history": [],
                "learning_milestones": {},
                "created_at": datetime.now().isoformat(),
            }
            with open(self.capabilities_db, "w") as f:
                json.dump(initial_caps, f, indent=2)

        if not self.framework_analysis_db.exists():
            initial_analysis = {
                "framework_analyses": [],
                "optimization_history": [],
                "growth_metrics": {},
                "created_at": datetime.now().isoformat(),
            }
            with open(self.framework_analysis_db, "w") as f:
                json.dump(initial_analysis, f, indent=2)

        if not self.learning_patterns_db.exists():
            initial_patterns = {
                "learning_patterns": {},
                "skill_progression": {},
                "knowledge_integration": {},
                "created_at": datetime.now().isoformat(),
            }
            with open(self.learning_patterns_db, "w") as f:
                json.dump(initial_patterns, f, indent=2)

    def _load_existing_capabilities(self):
        """Load capabilities from existing system components."""
        self.capabilities = []

        # 1. Load from knowledge base
        kb_path = self.project_root / ".mission_data" / "knowledge_base.json"
        if kb_path.exists():
            with open(kb_path, "r") as f:
                kb_data = json.load(f)

            # Extract capabilities from framework analyses
            if "framework_analyses" in kb_data:
                for analysis in kb_data["framework_analyses"]:
                    self._extract_capability_from_analysis(analysis)

        # 2. Load from clean code lessons
        clean_code_path = (
            self.project_root / ".mission_data" / "clean_code_lessons.json"
        )
        if clean_code_path.exists():
            with open(clean_code_path, "r") as f:
                clean_data = json.load(f)

            for lesson in clean_data.get("user_insights", []):
                self._extract_capability_from_lesson(lesson)

        # 3. Load from orchestrator improvements
        improvements_path = (
            self.project_root / ".mission_data" / "orchestrator_improvements.json"
        )
        if improvements_path.exists():
            with open(improvements_path, "r") as f:
                imp_data = json.load(f)

            for improvement in imp_data.get("improvements_applied", []):
                self._extract_capability_from_improvement(improvement)

        # 4. Analyze code capabilities
        self._analyze_code_capabilities()

    def _extract_capability_from_analysis(self, analysis: Dict[str, Any]):
        """Extract capability from framework analysis."""
        if "credibility" in analysis and "value" in analysis:
            capability = SystemCapability(
                capability_id=str(uuid.uuid4()),
                name=f"Framework Analysis: {analysis.get('name', 'Unknown')}",
                type=CapabilityType.ANALYTICAL,
                level=CapabilityLevel.ADVANCED,
                confidence=analysis.get("credibility", {}).get("score", 0.5),
                description=f"Analysis of {analysis.get('name', 'unknown framework')}",
                learned_from=["framework_analysis"],
                applications=["framework_evaluation", "integration_planning"],
                limitations=["depends on external data", "subjective assessment"],
                improvement_suggestions=[
                    "add quantitative metrics",
                    "automated testing",
                ],
            )
            self.capabilities.append(capability)

    def _extract_capability_from_lesson(self, lesson: Dict[str, Any]):
        """Extract capability from clean code lesson."""
        principle = lesson.get("principle", "unknown")
        capability = SystemCapability(
            capability_id=str(uuid.uuid4()),
            name=f"Clean Code: {principle.replace('_', ' ').title()}",
            type=CapabilityType.TECHNICAL,
            level=CapabilityLevel.INTERMEDIATE,
            confidence=0.8,
            description=lesson.get("description", ""),
            learned_from=["clean_code_lesson"],
            applications=["code_quality", "framework_improvement"],
            limitations=["requires manual application", "context-dependent"],
            improvement_suggestions=["automated detection", "IDE integration"],
        )
        self.capabilities.append(capability)

    def _extract_capability_from_improvement(self, improvement: Dict[str, Any]):
        """Extract capability from orchestrator improvement."""
        component = improvement.get("component", "unknown")
        capability = SystemCapability(
            capability_id=str(uuid.uuid4()),
            name=f"System Optimization: {component}",
            type=CapabilityType.OPTIMIZATION,
            level=CapabilityLevel.ADVANCED,
            confidence=0.9,
            description=f"Optimization of {component} with clean code principles",
            learned_from=["orchestrator_improvement"],
            applications=["performance_optimization", "code_quality"],
            limitations=["component-specific", "requires refactoring"],
            improvement_suggestions=["automated refactoring", "continuous integration"],
        )
        self.capabilities.append(capability)

    def _analyze_code_capabilities(self):
        """Analyze code files for capabilities."""
        code_files = [
            "master_somalier_system.py",
            "documentation_somalier_agent.py",
            "harvester_file_system.py",
            "file_upload_system.py",
            "proactive_manager_cli.py",
        ]

        for file_name in code_files:
            file_path = self.project_root / file_name
            if file_path.exists():
                capability = self._analyze_file_capabilities(file_path)
                if capability:
                    self.capabilities.append(capability)

    def _analyze_file_capabilities(self, file_path: Path) -> Optional[SystemCapability]:
        """Analyze individual file for capabilities."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Analyze file content
            lines = content.split("\n")
            classes = len(re.findall(r"^class\s+\w+", content, re.MULTILINE))
            functions = len(re.findall(r"^def\s+\w+", content, re.MULTILINE))
            async_functions = len(
                re.findall(r"^async def\s+\w+", content, re.MULTILINE)
            )

            # Determine capability type and level
            if "agent" in file_path.name.lower() or "swarm" in content.lower():
                cap_type = CapabilityType.INTEGRATION
                cap_level = (
                    CapabilityLevel.ADVANCED
                    if classes > 3
                    else CapabilityLevel.INTERMEDIATE
                )
            elif "analyzer" in content.lower() or "analysis" in content.lower():
                cap_type = CapabilityType.ANALYTICAL
                cap_level = (
                    CapabilityLevel.EXPERT
                    if functions > 10
                    else CapabilityLevel.ADVANCED
                )
            elif "optimization" in content.lower() or "performance" in content.lower():
                cap_type = CapabilityType.OPTIMIZATION
                cap_level = CapabilityLevel.ADVANCED
            elif "security" in content.lower():
                cap_type = CapabilityType.SECURITY
                cap_level = CapabilityLevel.INTERMEDIATE
            else:
                cap_type = CapabilityType.TECHNICAL
                cap_level = CapabilityLevel.INTERMEDIATE

            # Calculate confidence based on code quality
            confidence = min(0.5 + (classes * 0.1) + (functions * 0.05), 1.0)

            capability = SystemCapability(
                capability_id=str(uuid.uuid4()),
                name=f"Code Capability: {file_path.stem}",
                type=cap_type,
                level=cap_level,
                confidence=confidence,
                description=f"Analysis of {file_path.name} with {classes} classes, {functions} functions",
                learned_from=["code_analysis"],
                applications=[f"file_processing", f"system_integration"],
                limitations=["file-specific", "static analysis only"],
                improvement_suggestions=["dynamic analysis", "performance testing"],
            )

            return capability

        except Exception as e:
            print(f"Error analyzing {file_path}: {e}")
            return None

    def _analyze_system_growth(self):
        """Analyze system growth patterns."""
        with open(self.capabilities_db, "r") as f:
            caps_data = json.load(f)

        # Track capability growth over time
        current_time = datetime.now()
        capability_count = len(self.capabilities)

        growth_metrics = {
            "total_capabilities": capability_count,
            "capability_types": {},
            "average_confidence": 0.0,
            "growth_rate": 0.0,
            "learning_velocity": 0.0,
            "analyzed_at": current_time.isoformat(),
        }

        # Calculate metrics
        if self.capabilities:
            growth_metrics["average_confidence"] = sum(
                cap.confidence for cap in self.capabilities
            ) / len(self.capabilities)

            # Count by type
            for cap in self.capabilities:
                cap_type = cap.type.value
                if cap_type not in growth_metrics["capability_types"]:
                    growth_metrics["capability_types"][cap_type] = 0
                growth_metrics["capability_types"][cap_type] += 1

        # Save growth metrics
        with open(self.framework_analysis_db, "r") as f:
            analysis_data = json.load(f)

        analysis_data["growth_metrics"] = growth_metrics
        with open(self.framework_analysis_db, "w") as f:
            json.dump(analysis_data, f, indent=2)

    async def analyze_framework_capabilities(self) -> FrameworkAnalysis:
        """Analyze overall framework capabilities."""
        print("🔍 Analyzing framework capabilities...")

        # Calculate overall confidence
        if self.capabilities:
            overall_confidence = sum(cap.confidence for cap in self.capabilities) / len(
                self.capabilities
            )
        else:
            overall_confidence = 0.0

        # Capability breakdown
        capability_breakdown = {}
        for cap in self.capabilities:
            cap_type = cap.type.value
            if cap_type not in capability_breakdown:
                capability_breakdown[cap_type] = []
            capability_breakdown[cap_type].append(cap.confidence)

        # Calculate average confidence by type
        for cap_type, confidences in capability_breakdown.items():
            capability_breakdown[cap_type] = sum(confidences) / len(confidences)

        # Identify strengths and weaknesses
        strengths = []
        weaknesses = []

        for cap_type, avg_conf in capability_breakdown.items():
            if avg_conf >= 0.8:
                strengths.append(f"Strong {cap_type} capabilities ({avg_conf:.1%})")
            elif avg_conf < 0.6:
                weaknesses.append(f"Weak {cap_type} capabilities ({avg_conf:.1%})")

        # Optimization opportunities
        optimization_opportunities = []
        for weakness in weaknesses:
            cap_type = weakness.split(" ")[1].lower()
            optimization_opportunities.append(
                {
                    "area": cap_type,
                    "current_confidence": capability_breakdown.get(cap_type, 0.0),
                    "target_confidence": 0.8,
                    "improvement_actions": [
                        f"Study {cap_type} best practices",
                        f"Implement {cap_type} patterns",
                        f"Add {cap_type} testing",
                    ],
                }
            )

        # Calculate growth potential
        growth_potential = (
            len(weaknesses) * 0.2
        )  # Each weakness is a 20% growth opportunity

        # Generate recommendations
        recommendations = []
        if weaknesses:
            recommendations.append("Focus on improving weak capability areas")
        if overall_confidence < 0.8:
            recommendations.append(
                "Increase overall capability confidence through practice"
            )
        if len(self.capabilities) < 10:
            recommendations.append("Expand capability portfolio through learning")

        analysis = FrameworkAnalysis(
            analysis_id=str(uuid.uuid4()),
            framework_name="AQUAL Multi-Layer Agentic Framework",
            overall_confidence=overall_confidence,
            capability_breakdown=capability_breakdown,
            strengths=strengths,
            weaknesses=weaknesses,
            optimization_opportunities=optimization_opportunities,
            growth_potential=growth_potential,
            recommendations=recommendations,
        )

        # Save analysis
        with open(self.framework_analysis_db, "r") as f:
            analysis_data = json.load(f)

        analysis_data["framework_analyses"].append(
            {
                "analysis_id": analysis.analysis_id,
                "framework_name": analysis.framework_name,
                "overall_confidence": analysis.overall_confidence,
                "capability_breakdown": analysis.capability_breakdown,
                "strengths": analysis.strengths,
                "weaknesses": analysis.weaknesses,
                "optimization_opportunities": analysis.optimization_opportunities,
                "growth_potential": analysis.growth_potential,
                "recommendations": analysis.recommendations,
                "analyzed_at": analysis.analyzed_at.isoformat(),
            }
        )

        with open(self.framework_analysis_db, "w") as f:
            json.dump(analysis_data, f, indent=2)

        return analysis

    async def assess_project_goal_feasibility(
        self, project_goal: str
    ) -> ProjectGoalAssessment:
        """Assess feasibility of a project goal based on capabilities."""
        print(f"🎯 Assessing project goal: {project_goal}")

        # Extract required capabilities from goal
        required_capabilities = self._extract_required_capabilities(project_goal)

        # Check available capabilities
        available_capabilities = []
        capability_gaps = []

        for req_cap in required_capabilities:
            matching_caps = [
                cap
                for cap in self.capabilities
                if req_cap.lower() in cap.name.lower() or cap.type.value == req_cap
            ]
            if matching_caps:
                available_capabilities.extend([cap.name for cap in matching_caps])
            else:
                capability_gaps.append(req_cap)

        # Calculate feasibility score
        if required_capabilities:
            available_count = 0
            for req_cap in required_capabilities:
                matching_caps = [
                    cap
                    for cap in self.capabilities
                    if req_cap.lower() in cap.name.lower() or cap.type.value == req_cap
                ]
                if matching_caps:
                    available_count += 1

            feasibility_score = min(available_count / len(required_capabilities), 1.0)
        else:
            feasibility_score = 0.5  # Default for unclear requirements

        # Calculate implementation confidence
        if available_capabilities:
            implementation_confidence = sum(
                next(
                    cap.confidence
                    for cap in self.capabilities
                    if cap.name in available_capabilities
                )
                for _ in available_capabilities
            ) / len(available_capabilities)
        else:
            implementation_confidence = 0.0

        # Estimate effort
        if feasibility_score >= 0.8:
            estimated_effort = "Low (1-2 weeks)"
        elif feasibility_score >= 0.6:
            estimated_effort = "Medium (2-4 weeks)"
        elif feasibility_score >= 0.4:
            estimated_effort = "High (1-2 months)"
        else:
            estimated_effort = "Very High (2+ months)"

        # Identify risks
        risks = []
        if capability_gaps:
            risks.append(f"Missing capabilities: {', '.join(capability_gaps)}")
        if implementation_confidence < 0.7:
            risks.append("Low implementation confidence may cause delays")
        if feasibility_score < 0.6:
            risks.append("Low feasibility may require additional learning")

        # Generate recommendations
        recommendations = []
        if capability_gaps:
            recommendations.append(
                f"Develop missing capabilities: {', '.join(capability_gaps)}"
            )
        if implementation_confidence < 0.8:
            recommendations.append("Increase capability confidence through practice")
        if feasibility_score < 0.7:
            recommendations.append("Consider breaking project into smaller phases")

        assessment = ProjectGoalAssessment(
            assessment_id=str(uuid.uuid4()),
            project_goal=project_goal,
            feasibility_score=feasibility_score,
            required_capabilities=required_capabilities,
            available_capabilities=list(set(available_capabilities)),
            capability_gaps=capability_gaps,
            implementation_confidence=implementation_confidence,
            estimated_effort=estimated_effort,
            risks=risks,
            recommendations=recommendations,
        )

        return assessment

    def _extract_required_capabilities(self, project_goal: str) -> List[str]:
        """Extract required capabilities from project goal."""
        goal_lower = project_goal.lower()

        # Capability keywords mapping
        capability_keywords = {
            "technical": [
                "code",
                "develop",
                "implement",
                "system",
                "architecture",
                "banking",
            ],
            "analytical": [
                "analyze",
                "research",
                "study",
                "evaluate",
                "assess",
                "analytics",
            ],
            "creative": [
                "design",
                "create",
                "innovate",
                "imagine",
                "generate",
                "platform",
            ],
            "optimization": [
                "optimize",
                "improve",
                "enhance",
                "performance",
                "efficiency",
                "framework",
            ],
            "learning": [
                "learn",
                "train",
                "adapt",
                "evolve",
                "improve",
                "machine learning",
            ],
            "integration": [
                "integrate",
                "connect",
                "combine",
                "merge",
                "interface",
                "real-time",
            ],
            "security": [
                "secure",
                "protect",
                "authenticate",
                "authorize",
                "encrypt",
                "ai banking",
            ],
            "performance": [
                "fast",
                "scalable",
                "responsive",
                "efficient",
                "speed",
                "microservices",
            ],
        }

        required_capabilities = []
        for capability, keywords in capability_keywords.items():
            if any(keyword in goal_lower for keyword in keywords):
                required_capabilities.append(capability)

        return required_capabilities

    async def generate_optimization_recommendations(self) -> List[Dict[str, Any]]:
        """Generate optimization recommendations for the framework."""
        print("🚀 Generating optimization recommendations...")

        recommendations = []

        # Analyze capability distribution
        capability_types = {}
        for cap in self.capabilities:
            cap_type = cap.type.value
            if cap_type not in capability_types:
                capability_types[cap_type] = []
            capability_types[cap_type].append(cap.confidence)

        # Generate recommendations for each capability type
        for cap_type, confidences in capability_types.items():
            avg_confidence = sum(confidences) / len(confidences)

            if avg_confidence < 0.7:
                recommendations.append(
                    {
                        "capability_type": cap_type,
                        "current_confidence": avg_confidence,
                        "target_confidence": 0.8,
                        "priority": "high" if avg_confidence < 0.5 else "medium",
                        "actions": [
                            f"Study {cap_type} best practices",
                            f"Implement {cap_type} patterns in real projects",
                            f"Add {cap_type} testing and validation",
                        ],
                        "estimated_improvement": 0.3,
                        "time_to_implement": "2-4 weeks",
                    }
                )

        # Sort by priority and potential impact
        recommendations.sort(
            key=lambda x: (x["priority"] == "high", x["estimated_improvement"]),
            reverse=True,
        )

        return recommendations

    async def learn_new_capability(
        self, capability_name: str, description: str, source: str
    ) -> SystemCapability:
        """Learn and integrate a new capability."""
        print(f"🎓 Learning new capability: {capability_name}")

        # Determine capability type and level
        cap_type = self._determine_capability_type(capability_name, description)
        cap_level = self._determine_capability_level(description)

        # Calculate initial confidence
        confidence = min(
            0.5 + len(description.split()) * 0.01, 0.8
        )  # Based on description detail

        new_capability = SystemCapability(
            capability_id=str(uuid.uuid4()),
            name=capability_name,
            type=cap_type,
            level=cap_level,
            confidence=confidence,
            description=description,
            learned_from=[source],
            applications=["new_capability"],
            limitations=["newly learned", "needs validation"],
            improvement_suggestions=[
                "practice application",
                "seek feedback",
                "study advanced techniques",
            ],
        )

        # Add to capabilities
        self.capabilities.append(new_capability)

        # Save to database
        with open(self.capabilities_db, "r") as f:
            caps_data = json.load(f)

        caps_data["capabilities"][new_capability.capability_id] = {
            "name": new_capability.name,
            "type": new_capability.type.value,
            "level": new_capability.level.value,
            "confidence": new_capability.confidence,
            "description": new_capability.description,
            "learned_from": new_capability.learned_from,
            "applications": new_capability.applications,
            "limitations": new_capability.limitations,
            "improvement_suggestions": new_capability.improvement_suggestions,
            "last_updated": new_capability.last_updated.isoformat(),
        }

        with open(self.capabilities_db, "w") as f:
            json.dump(caps_data, f, indent=2)

        print(
            f"✅ Learned new capability: {capability_name} (confidence: {confidence:.1%})"
        )

        return new_capability

    def _determine_capability_type(self, name: str, description: str) -> CapabilityType:
        """Determine capability type from name and description."""
        text = f"{name} {description}".lower()

        if any(
            word in text for word in ["code", "system", "architecture", "implement"]
        ):
            return CapabilityType.TECHNICAL
        elif any(
            word in text for word in ["analyze", "research", "evaluate", "assess"]
        ):
            return CapabilityType.ANALYTICAL
        elif any(word in text for word in ["design", "create", "innovate", "generate"]):
            return CapabilityType.CREATIVE
        elif any(
            word in text
            for word in ["optimize", "improve", "performance", "efficiency"]
        ):
            return CapabilityType.OPTIMIZATION
        elif any(word in text for word in ["learn", "train", "adapt", "evolve"]):
            return CapabilityType.LEARNING
        elif any(
            word in text for word in ["integrate", "connect", "combine", "interface"]
        ):
            return CapabilityType.INTEGRATION
        elif any(
            word in text for word in ["secure", "protect", "authenticate", "encrypt"]
        ):
            return CapabilityType.SECURITY
        else:
            return CapabilityType.TECHNICAL  # Default

    def _determine_capability_level(self, description: str) -> CapabilityLevel:
        """Determine capability level from description."""
        desc_length = len(description.split())

        if desc_length < 10:
            return CapabilityLevel.BASIC
        elif desc_length < 20:
            return CapabilityType.INTERMEDIATE
        elif desc_length < 30:
            return CapabilityLevel.ADVANCED
        else:
            return CapabilityLevel.EXPERT

    def get_capability_summary(self) -> Dict[str, Any]:
        """Get comprehensive capability summary."""
        if not self.capabilities:
            return {
                "total_capabilities": 0,
                "average_confidence": 0.0,
                "capability_types": {},
                "growth_stage": "initial",
            }

        # Calculate metrics
        total_capabilities = len(self.capabilities)
        average_confidence = (
            sum(cap.confidence for cap in self.capabilities) / total_capabilities
        )

        # Count by type
        capability_types = {}
        for cap in self.capabilities:
            cap_type = cap.type.value
            if cap_type not in capability_types:
                capability_types[cap_type] = {"count": 0, "avg_confidence": 0.0}
            capability_types[cap_type]["count"] += 1
            capability_types[cap_type]["avg_confidence"] += cap.confidence

        # Calculate average confidence by type
        for cap_type, data in capability_types.items():
            data["avg_confidence"] = data["avg_confidence"] / data["count"]

        # Determine growth stage
        if total_capabilities < 5:
            growth_stage = "initial"
        elif total_capabilities < 15:
            growth_stage = "developing"
        elif total_capabilities < 30:
            growth_stage = "advanced"
        else:
            growth_stage = "mature"

        return {
            "total_capabilities": total_capabilities,
            "average_confidence": average_confidence,
            "capability_types": capability_types,
            "growth_stage": growth_stage,
            "last_updated": datetime.now().isoformat(),
        }


# CLI Interface
async def system_capability_analyzer_cli():
    """Command line interface for System Capability Analyzer."""
    analyzer = SystemCapabilityAnalyzer(Path("."))

    print("🎯 System Capability Analyzer & Optimizer Somalier")
    print("=" * 60)
    print("Analyzing system capabilities and providing optimization insights")
    print()

    # Get capability summary
    summary = analyzer.get_capability_summary()
    print("📊 CAPABILITY SUMMARY")
    print("-" * 30)
    print(f"Total Capabilities: {summary['total_capabilities']}")
    print(f"Average Confidence: {summary['average_confidence']:.1%}")
    print(f"Growth Stage: {summary['growth_stage']}")

    print(f"\n📈 CAPABILITY BREAKDOWN")
    print("-" * 30)
    for cap_type, data in summary["capability_types"].items():
        print(
            f"{cap_type.title()}: {data['count']} capabilities ({data['avg_confidence']:.1%})"
        )

    # Analyze framework
    print(f"\n🔍 FRAMEWORK ANALYSIS")
    print("-" * 30)
    framework_analysis = await analyzer.analyze_framework_capabilities()
    print(f"Overall Confidence: {framework_analysis.overall_confidence:.1%}")
    print(f"Growth Potential: {framework_analysis.growth_potential:.1%}")

    if framework_analysis.strengths:
        print(f"\n💪 Strengths:")
        for strength in framework_analysis.strengths:
            print(f"• {strength}")

    if framework_analysis.weaknesses:
        print(f"\n⚠️  Weaknesses:")
        for weakness in framework_analysis.weaknesses:
            print(f"• {weakness}")

    # Generate optimization recommendations
    print(f"\n🚀 OPTIMIZATION RECOMMENDATIONS")
    print("-" * 30)
    recommendations = await analyzer.generate_optimization_recommendations()

    for i, rec in enumerate(recommendations[:3], 1):  # Show top 3
        print(f"{i}. {rec['capability_type'].title()} Optimization")
        print(
            f"   Current: {rec['current_confidence']:.1%} → Target: {rec['target_confidence']:.1%}"
        )
        print(f"   Priority: {rec['priority']}")
        print(f"   Time: {rec['time_to_implement']}")

    # Example project assessment
    print(f"\n🎯 PROJECT GOAL ASSESSMENT EXAMPLE")
    print("-" * 30)
    example_goals = [
        "Implement a secure AI banking system with real-time analytics",
        "Create a document analysis platform with machine learning",
        "Build a performance optimization framework for microservices",
    ]

    for goal in example_goals:
        assessment = await analyzer.assess_project_goal_feasibility(goal)
        print(f"\nGoal: {goal}")
        print(f"Feasibility: {assessment.feasibility_score:.1%}")
        print(f"Implementation Confidence: {assessment.implementation_confidence:.1%}")
        print(f"Effort: {assessment.estimated_effort}")
        if assessment.risks:
            print(f"Risks: {', '.join(assessment.risks[:2])}")

    print(f"\n✅ Analysis complete - Results saved to .mission_data/")


if __name__ == "__main__":
    asyncio.run(system_capability_analyzer_cli())
