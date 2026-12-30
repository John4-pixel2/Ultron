"""
Phase 2: Agent Capabilities Expansion
Enhanced agent features: Skill registry, capability badges, task suggestions, auto-selection
"""

import json
import asyncio
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from enum import Enum


class CapabilityLevel(Enum):
    NOVICE = "novice"
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


@dataclass
class AgentCapability:
    """Individual capability/skill of an agent"""
    name: str
    description: str
    level: CapabilityLevel
    confidence: float  # 0.0 to 1.0
    usage_count: int
    success_rate: float
    last_used: Optional[str] = None
    related_skills: List[str] = None
    
    def __post_init__(self):
        if self.related_skills is None:
            self.related_skills = []


@dataclass
class TaskSuggestion:
    """Suggested task for an agent"""
    task: str
    confidence: float
    estimated_time: str
    required_capabilities: List[str]
    auto_select_eligible: bool


class AgentCapabilityRegistry:
    """Central registry for all agent capabilities"""
    
    def __init__(self, project_root: Path = None):
        self.project_root = project_root or Path(__file__).parent.parent
        self.registry_path = self.project_root / ".knowledge" / "agent_capabilities.json"
        self.registry: Dict[str, List[AgentCapability]] = {}
        self._load_registry()
    
    def _load_registry(self):
        """Load capability registry from disk"""
        if self.registry_path.exists():
            with open(self.registry_path, 'r') as f:
                data = json.load(f)
                for agent_name, caps in data.items():
                    self.registry[agent_name] = [
                        AgentCapability(**cap) for cap in caps
                    ]
        else:
            self._initialize_default_capabilities()
    
    def _initialize_default_capabilities(self):
        """Initialize default capabilities for all agents"""
        self.registry = {
            "Sommelier": [
                AgentCapability("orchestration", "Coordinate multi-agent tasks", 
                              CapabilityLevel.EXPERT, 0.95, 142, 0.94),
                AgentCapability("strategy", "System-wide strategic planning",
                              CapabilityLevel.EXPERT, 0.92, 89, 0.91),
                AgentCapability("system_health", "Monitor and diagnose system issues",
                              CapabilityLevel.ADVANCED, 0.88, 67, 0.89),
                AgentCapability("agent_coordination", "Manage agent collaboration",
                              CapabilityLevel.EXPERT, 0.93, 156, 0.95),
            ],
            "Architect": [
                AgentCapability("api_research", "Research and design APIs",
                              CapabilityLevel.EXPERT, 0.91, 78, 0.88),
                AgentCapability("technical_design", "Design technical architectures",
                              CapabilityLevel.EXPERT, 0.94, 95, 0.92),
                AgentCapability("implementation_planning", "Create implementation plans",
                              CapabilityLevel.ADVANCED, 0.89, 112, 0.90),
                AgentCapability("code_generation", "Generate production code",
                              CapabilityLevel.INTERMEDIATE, 0.82, 45, 0.85),
            ],
            "Writer": [
                AgentCapability("documentation", "Create technical documentation",
                              CapabilityLevel.EXPERT, 0.95, 134, 0.96),
                AgentCapability("communication", "Draft emails and messages",
                              CapabilityLevel.ADVANCED, 0.90, 89, 0.91),
                AgentCapability("creative_writing", "Write creative content",
                              CapabilityLevel.ADVANCED, 0.88, 56, 0.87),
                AgentCapability("editing", "Edit and improve text",
                              CapabilityLevel.EXPERT, 0.92, 167, 0.94),
            ],
            "Analyst": [
                AgentCapability("data_analysis", "Analyze data and trends",
                              CapabilityLevel.EXPERT, 0.93, 78, 0.90),
                AgentCapability("external_research", "Research external sources",
                              CapabilityLevel.ADVANCED, 0.87, 89, 0.88),
                AgentCapability("pattern_recognition", "Identify patterns in data",
                              CapabilityLevel.EXPERT, 0.91, 67, 0.92),
                AgentCapability("competitive_analysis", "Analyze competitors",
                              CapabilityLevel.INTERMEDIATE, 0.84, 34, 0.86),
            ],
            "Auditor": [
                AgentCapability("code_audit", "Review code for quality",
                              CapabilityLevel.EXPERT, 0.94, 123, 0.93),
                AgentCapability("security_analysis", "Identify security issues",
                              CapabilityLevel.EXPERT, 0.95, 89, 0.96),
                AgentCapability("quality_assurance", "Ensure quality standards",
                              CapabilityLevel.ADVANCED, 0.90, 112, 0.91),
                AgentCapability("compliance_check", "Verify compliance requirements",
                              CapabilityLevel.ADVANCED, 0.88, 45, 0.89),
            ]
        }
        self._save_registry()
    
    def _save_registry(self):
        """Save registry to disk"""
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            agent: [asdict(cap) for cap in caps]
            for agent, caps in self.registry.items()
        }
        with open(self.registry_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get_agent_capabilities(self, agent_name: str) -> List[AgentCapability]:
        """Get all capabilities for an agent"""
        return self.registry.get(agent_name, [])
    
    def get_capability_level(self, agent_name: str, capability: str) -> CapabilityLevel:
        """Get the level of a specific capability"""
        caps = self.registry.get(agent_name, [])
        for cap in caps:
            if cap.name == capability:
                return cap.level
        return CapabilityLevel.NOVICE
    
    def update_capability(self, agent_name: str, capability: str, 
                         success: bool, execution_time: float = None):
        """Update capability stats after task execution"""
        caps = self.registry.get(agent_name, [])
        for cap in caps:
            if cap.name == capability:
                cap.usage_count += 1
                if success:
                    cap.success_rate = (cap.success_rate * (cap.usage_count - 1) + 1) / cap.usage_count
                else:
                    cap.success_rate = (cap.success_rate * (cap.usage_count - 1)) / cap.usage_count
                cap.last_used = datetime.now().isoformat()
                break
        self._save_registry()
    
    def get_best_agent_for_task(self, required_capabilities: List[str]) -> Dict[str, Any]:
        """Find the best agent for a set of required capabilities"""
        best_agent = None
        best_score = 0
        
        for agent_name, caps in self.registry.items():
            score = 0
            matched_caps = 0
            
            for req_cap in required_capabilities:
                for cap in caps:
                    if cap.name == req_cap:
                        # Score based on level and confidence
                        level_scores = {
                            CapabilityLevel.NOVICE: 1,
                            CapabilityLevel.BEGINNER: 2,
                            CapabilityLevel.INTERMEDIATE: 3,
                            CapabilityLevel.ADVANCED: 4,
                            CapabilityLevel.EXPERT: 5
                        }
                        score += level_scores[cap.level] * cap.confidence * cap.success_rate
                        matched_caps += 1
            
            # Normalize by number of required capabilities
            if required_capabilities:
                score = score / len(required_capabilities)
                coverage = matched_caps / len(required_capabilities)
                score *= coverage  # Penalize incomplete capability coverage
            
            if score > best_score:
                best_score = score
                best_agent = agent_name
        
        return {
            "agent": best_agent,
            "score": best_score,
            "confidence": "high" if best_score > 4 else "medium" if best_score > 2 else "low"
        }
    
    def get_capability_badges(self, agent_name: str) -> List[Dict[str, Any]]:
        """Get formatted capability badges for UI"""
        caps = self.registry.get(agent_name, [])
        badges = []
        
        for cap in caps:
            level_colors = {
                CapabilityLevel.NOVICE: "⚪",
                CapabilityLevel.BEGINNER: "🟢",
                CapabilityLevel.INTERMEDIATE: "🔵",
                CapabilityLevel.ADVANCED: "🟣",
                CapabilityLevel.EXPERT: "🟡"
            }
            
            badges.append({
                "name": cap.name,
                "level": cap.level.value,
                "emoji": level_colors[cap.level],
                "confidence": f"{cap.confidence:.0%}",
                "success_rate": f"{cap.success_rate:.0%}",
                "usage_count": cap.usage_count
            })
        
        return badges


class TaskSuggestionEngine:
    """Generate intelligent task suggestions based on agent capabilities"""
    
    def __init__(self, registry: AgentCapabilityRegistry):
        self.registry = registry
        self.task_patterns = self._load_task_patterns()
    
    def _load_task_patterns(self) -> Dict[str, List[Dict]]:
        """Load task pattern definitions"""
        return {
            "Sommelier": [
                {
                    "task": "Coordinate multi-agent analysis",
                    "required_caps": ["orchestration", "agent_coordination"],
                    "estimated_time": "5-10 min",
                    "context_keywords": ["analyze", "coordinate", "team", "multiple"]
                },
                {
                    "task": "Review strategic goals",
                    "required_caps": ["strategy", "system_health"],
                    "estimated_time": "3-5 min",
                    "context_keywords": ["strategy", "goal", "plan", "direction"]
                },
                {
                    "task": "System health check",
                    "required_caps": ["system_health"],
                    "estimated_time": "2-3 min",
                    "context_keywords": ["health", "status", "check", "diagnose"]
                }
            ],
            "Architect": [
                {
                    "task": "Design API endpoint",
                    "required_caps": ["api_research", "technical_design"],
                    "estimated_time": "10-15 min",
                    "context_keywords": ["api", "endpoint", "design", "interface"]
                },
                {
                    "task": "Create implementation plan",
                    "required_caps": ["implementation_planning"],
                    "estimated_time": "5-8 min",
                    "context_keywords": ["plan", "implement", "steps", "how to"]
                },
                {
                    "task": "Generate code component",
                    "required_caps": ["code_generation"],
                    "estimated_time": "5-10 min",
                    "context_keywords": ["code", "generate", "write", "function"]
                }
            ],
            "Writer": [
                {
                    "task": "Draft documentation",
                    "required_caps": ["documentation"],
                    "estimated_time": "10-20 min",
                    "context_keywords": ["document", "docs", "explain", "guide"]
                },
                {
                    "task": "Write professional email",
                    "required_caps": ["communication"],
                    "estimated_time": "3-5 min",
                    "context_keywords": ["email", "write", "message", "draft"]
                },
                {
                    "task": "Edit and improve content",
                    "required_caps": ["editing"],
                    "estimated_time": "5-8 min",
                    "context_keywords": ["edit", "improve", "review", "polish"]
                }
            ],
            "Analyst": [
                {
                    "task": "Analyze data patterns",
                    "required_caps": ["data_analysis", "pattern_recognition"],
                    "estimated_time": "10-15 min",
                    "context_keywords": ["analyze", "data", "pattern", "trend"]
                },
                {
                    "task": "Research external sources",
                    "required_caps": ["external_research"],
                    "estimated_time": "15-20 min",
                    "context_keywords": ["research", "find", "search", "learn"]
                },
                {
                    "task": "Competitive analysis",
                    "required_caps": ["competitive_analysis"],
                    "estimated_time": "20-30 min",
                    "context_keywords": ["competitor", "compare", "market", "analysis"]
                }
            ],
            "Auditor": [
                {
                    "task": "Security audit",
                    "required_caps": ["security_analysis"],
                    "estimated_time": "15-25 min",
                    "context_keywords": ["security", "audit", "vulnerability", "check"]
                },
                {
                    "task": "Code quality review",
                    "required_caps": ["code_audit", "quality_assurance"],
                    "estimated_time": "10-15 min",
                    "context_keywords": ["code", "review", "quality", "audit"]
                },
                {
                    "task": "Compliance verification",
                    "required_caps": ["compliance_check"],
                    "estimated_time": "10-20 min",
                    "context_keywords": ["compliance", "verify", "regulation", "legal"]
                }
            ]
        }
    
    def suggest_tasks(self, agent_name: str, context: str = "", 
                     limit: int = 4) -> List[TaskSuggestion]:
        """Generate task suggestions for an agent"""
        patterns = self.task_patterns.get(agent_name, [])
        agent_caps = self.registry.get_agent_capabilities(agent_name)
        
        suggestions = []
        
        for pattern in patterns:
            # Calculate confidence based on capability match
            confidence = 0.5  # Base confidence
            
            # Check if agent has required capabilities at sufficient level
            has_all_caps = True
            for req_cap in pattern["required_caps"]:
                cap_level = self.registry.get_capability_level(agent_name, req_cap)
                if cap_level in [CapabilityLevel.NOVICE, CapabilityLevel.BEGINNER]:
                    has_all_caps = False
                    confidence -= 0.1
            
            if has_all_caps:
                confidence += 0.3
            
            # Context matching
            if context:
                context_lower = context.lower()
                for keyword in pattern["context_keywords"]:
                    if keyword in context_lower:
                        confidence += 0.1
            
            confidence = min(confidence, 0.95)  # Cap at 95%
            
            # Check auto-select eligibility
            auto_select = confidence > 0.8 and has_all_caps
            
            suggestions.append(TaskSuggestion(
                task=pattern["task"],
                confidence=confidence,
                estimated_time=pattern["estimated_time"],
                required_capabilities=pattern["required_caps"],
                auto_select_eligible=auto_select
            ))
        
        # Sort by confidence and return top N
        suggestions.sort(key=lambda x: x.confidence, reverse=True)
        return suggestions[:limit]
    
    def auto_select_agent(self, task_description: str) -> Dict[str, Any]:
        """Automatically select the best agent for a task"""
        # Extract keywords from task
        task_lower = task_description.lower()
        
        # Score each agent based on keyword matches
        agent_scores = {}
        
        for agent_name, patterns in self.task_patterns.items():
            score = 0
            matched_patterns = []
            
            for pattern in patterns:
                pattern_score = 0
                for keyword in pattern["context_keywords"]:
                    if keyword in task_lower:
                        pattern_score += 1
                
                if pattern_score > 0:
                    score += pattern_score
                    matched_patterns.append(pattern["task"])
            
            if score > 0:
                agent_scores[agent_name] = {
                    "score": score,
                    "patterns": matched_patterns
                }
        
        # Find best agent
        if agent_scores:
            best_agent = max(agent_scores.items(), key=lambda x: x[1]["score"])
            return {
                "agent": best_agent[0],
                "confidence": min(best_agent[1]["score"] / 3, 0.95),
                "matched_patterns": best_agent[1]["patterns"][:3],
                "suggested": True
            }
        
        # Default to Sommelier if no clear match
        return {
            "agent": "Sommelier",
            "confidence": 0.5,
            "matched_patterns": [],
            "suggested": False,
            "reason": "No clear capability match found"
        }


class EnhancedAgentSystem:
    """Main class combining registry and suggestion engine"""
    
    def __init__(self, project_root: Path = None):
        self.project_root = project_root or Path(__file__).parent.parent
        self.registry = AgentCapabilityRegistry(self.project_root)
        self.suggestion_engine = TaskSuggestionEngine(self.registry)
    
    def get_enhanced_agent_data(self, agent_name: str) -> Dict[str, Any]:
        """Get complete agent data with capabilities and suggestions"""
        caps = self.registry.get_agent_capabilities(agent_name)
        badges = self.registry.get_capability_badges(agent_name)
        suggestions = self.suggestion_engine.suggest_tasks(agent_name)
        
        return {
            "name": agent_name,
            "capabilities": [asdict(cap) for cap in caps],
            "badges": badges,
            "suggestions": [
                {
                    "task": s.task,
                    "confidence": f"{s.confidence:.0%}",
                    "estimated_time": s.estimated_time,
                    "auto_select": s.auto_select_eligible
                }
                for s in suggestions
            ],
            "total_capabilities": len(caps),
            "average_success_rate": sum(cap.success_rate for cap in caps) / len(caps) if caps else 0
        }
    
    def auto_route_task(self, task_description: str) -> Dict[str, Any]:
        """Intelligently route a task to the best agent"""
        # First try capability-based selection
        selection = self.suggestion_engine.auto_select_agent(task_description)
        
        # Get suggested tasks for the selected agent
        suggestions = self.suggestion_engine.suggest_tasks(
            selection["agent"], 
            context=task_description
        )
        
        return {
            "selected_agent": selection["agent"],
            "confidence": selection["confidence"],
            "reasoning": selection.get("reason", "Capability-based matching"),
            "suggested_tasks": [s.task for s in suggestions[:2]],
            "alternative_agents": self._get_alternatives(selection["agent"], task_description)
        }
    
    def _get_alternatives(self, primary_agent: str, task: str) -> List[Dict[str, Any]]:
        """Get alternative agents that could also handle the task"""
        alternatives = []
        
        for agent_name in self.registry.registry.keys():
            if agent_name != primary_agent:
                # Check if this agent has any matching patterns
                alt_selection = self.suggestion_engine.auto_select_agent(task)
                if alt_selection["agent"] == agent_name and alt_selection["confidence"] > 0.4:
                    alternatives.append({
                        "agent": agent_name,
                        "confidence": alt_selection["confidence"]
                    })
        
        return sorted(alternatives, key=lambda x: x["confidence"], reverse=True)[:2]


# Demo function
def demo_phase_2():
    """Demo the enhanced agent capabilities"""
    print("🚀 Phase 2: Agent Capabilities Expansion Demo")
    print("=" * 60)
    
    system = EnhancedAgentSystem()
    
    # Show capabilities for each agent
    for agent_name in ["Sommelier", "Architect", "Writer", "Analyst", "Auditor"]:
        print(f"\n🤖 {agent_name}:")
        data = system.get_enhanced_agent_data(agent_name)
        
        print(f"   Capabilities: {data['total_capabilities']}")
        print(f"   Avg Success Rate: {data['average_success_rate']:.1%}")
        print("   Badges:")
        for badge in data['badges'][:3]:
            print(f"      {badge['emoji']} {badge['name']} ({badge['level']})")
        
        print("   Suggested Tasks:")
        for sugg in data['suggestions'][:2]:
            auto = "[AUTO]" if sugg['auto_select'] else ""
            print(f"      ⚡ {sugg['task']} ({sugg['confidence']}) {auto}")
    
    # Demo auto-routing
    print("\n🎯 Task Auto-Routing Demo:")
    test_tasks = [
        "Design a new API endpoint for user authentication",
        "Review the code for security vulnerabilities",
        "Write documentation for the new feature",
        "Coordinate a multi-agent analysis task"
    ]
    
    for task in test_tasks:
        print(f"\n📝 Task: {task}")
        result = system.auto_route_task(task)
        print(f"   → Routed to: {result['selected_agent']} ({result['confidence']:.0%} confidence)")
        print(f"   → Reasoning: {result['reasoning']}")
        if result['alternative_agents']:
            print(f"   → Alternatives: {', '.join(a['agent'] for a in result['alternative_agents'])}")


if __name__ == "__main__":
    demo_phase_2()
