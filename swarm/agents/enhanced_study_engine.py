#!/usr/bin/env python3
"""
🎓 Enhanced Study Engine V2 - Compound Intelligence System
Integrates SkillGainer, Confidence Tracking, and Multi-Agent Learning

Key Concepts:
- Skill Level Mapping (learning → competent → mastered)
- Compound Learning (skills accumulate across cycles)
- Confidence Scoring (0.0-1.0 per skill)
- Multi-Agent Coordination (each agent has skill profile)
- Knowledge → Skill → Confidence pipeline
"""

import asyncio
import json
import hashlib
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
import sys

# Add parent paths
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from swarm.agents.study_engine import (
    StudyEngine, TeachableMoment, TeachableCategory, 
    CurriculumModule, DataSourceCrawler, TeachableMomentExtractor,
    CurriculumBuilder
)


class SkillLevel(Enum):
    """Skill mastery levels with confidence thresholds"""
    UNKNOWN = "unknown"          # 0.0 - 0.2
    LEARNING = "learning"        # 0.2 - 0.5
    COMPETENT = "competent"      # 0.5 - 0.8
    MASTERED = "mastered"        # 0.8 - 1.0


@dataclass
class AgentSkill:
    """Individual skill with confidence and learning history"""
    
    skill_name: str
    level: SkillLevel
    confidence: float = 0.0
    first_learned: datetime = field(default_factory=datetime.now)
    last_practiced: Optional[datetime] = None
    practice_count: int = 0
    successful_applications: int = 0
    failed_applications: int = 0
    learning_sessions: List[str] = field(default_factory=list)
    teachable_moments: List[str] = field(default_factory=list)
    
    def update_confidence(self, success: bool, boost: float = 0.05):
        """Update confidence based on success/failure"""
        if success:
            self.confidence = min(1.0, self.confidence + boost)
            self.successful_applications += 1
        else:
            self.confidence = max(0.0, self.confidence - (boost * 0.5))
            self.failed_applications += 1
        
        self.practice_count += 1
        self.last_practiced = datetime.now()
        self._recalculate_level()
    
    def _recalculate_level(self):
        """Recalculate skill level based on confidence"""
        if self.confidence >= 0.8:
            self.level = SkillLevel.MASTERED
        elif self.confidence >= 0.5:
            self.level = SkillLevel.COMPETENT
        elif self.confidence >= 0.2:
            self.level = SkillLevel.LEARNING
        else:
            self.level = SkillLevel.UNKNOWN
    
    def get_mastery_percentage(self) -> float:
        """Return mastery percentage for progress bars"""
        return self.confidence * 100


@dataclass
class AgentSkillProfile:
    """Complete skill profile for an agent"""
    
    agent_handle: str
    agent_name: str
    skills: Dict[str, AgentSkill] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    last_updated: datetime = field(default_factory=datetime.now)
    total_learning_sessions: int = 0
    compound_learning_score: float = 0.0
    
    def get_skill(self, skill_name: str) -> Optional[AgentSkill]:
        """Get or create skill entry"""
        if skill_name not in self.skills:
            self.skills[skill_name] = AgentSkill(
                skill_name=skill_name,
                level=SkillLevel.UNKNOWN,
                confidence=0.0
            )
        return self.skills.get(skill_name)
    
    def get_overall_confidence(self) -> float:
        """Calculate overall agent confidence across all skills"""
        if not self.skills:
            return 0.0
        return sum(s.confidence for s in self.skills.values()) / len(self.skills)
    
    def get_skills_by_level(self, level: SkillLevel) -> List[AgentSkill]:
        """Get all skills at a specific level"""
        return [s for s in self.skills.values() if s.level == level]
    
    def get_recommended_skills(self) -> List[Tuple[str, float]]:
        """Get skills that need improvement (low confidence)"""
        weak_skills = [(name, skill.confidence) 
                      for name, skill in self.skills.items() 
                      if skill.confidence < 0.7]
        return sorted(weak_skills, key=lambda x: x[1])


class SkillGainer:
    """
    🧠 SkillGainer - Tracks skill acquisition and confidence growth
    
    Core Philosophy:
    - Every teachable moment is a potential skill
    - Confidence grows through successful application
    - Skills compound across learning cycles
    - Multi-agent skill coordination
    """
    
    def __init__(self, workspace_path: Path):
        self.workspace = workspace_path
        self.agent_profiles: Dict[str, AgentSkillProfile] = {}
        self.skill_registry: Set[str] = set()
        self.learning_cycles: List[Dict] = []
        
        # Persistence
        self.skills_path = workspace_path / ".knowledge" / "skill_gainer"
        self.skills_path.mkdir(parents=True, exist_ok=True)
        
        self._load_profiles()
    
    def _load_profiles(self):
        """Load existing skill profiles"""
        for profile_file in self.skills_path.glob("*_skills.json"):
            try:
                data = json.loads(profile_file.read_text())
                agent_handle = data.get("agent_handle")
                if agent_handle:
                    self.agent_profiles[agent_handle] = self._deserialize_profile(data)
            except Exception:
                continue
    
    def _deserialize_profile(self, data: Dict) -> AgentSkillProfile:
        """Deserialize skill profile from JSON"""
        profile = AgentSkillProfile(
            agent_handle=data["agent_handle"],
            agent_name=data.get("agent_name", data["agent_handle"]),
            created_at=datetime.fromisoformat(data["created_at"]),
            last_updated=datetime.fromisoformat(data["last_updated"]),
            total_learning_sessions=data.get("total_learning_sessions", 0),
            compound_learning_score=data.get("compound_learning_score", 0.0),
        )
        
        for skill_name, skill_data in data.get("skills", {}).items():
            profile.skills[skill_name] = AgentSkill(
                skill_name=skill_name,
                level=SkillLevel(skill_data.get("level", "unknown")),
                confidence=skill_data.get("confidence", 0.0),
                first_learned=datetime.fromisoformat(skill_data["first_learned"]),
                last_practiced=datetime.fromisoformat(skill_data["last_practiced"]) if skill_data.get("last_practiced") else None,
                practice_count=skill_data.get("practice_count", 0),
                successful_applications=skill_data.get("successful_applications", 0),
                failed_applications=skill_data.get("failed_applications", 0),
                learning_sessions=skill_data.get("learning_sessions", []),
                teachable_moments=skill_data.get("teachable_moments", []),
            )
        
        return profile
    
    def get_or_create_profile(self, agent_handle: str, agent_name: Optional[str] = None) -> AgentSkillProfile:
        """Get or create agent skill profile"""
        if agent_handle not in self.agent_profiles:
            self.agent_profiles[agent_handle] = AgentSkillProfile(
                agent_handle=agent_handle,
                agent_name=agent_name or agent_handle
            )
        return self.agent_profiles[agent_handle]
    
    def extract_skills_from_teachable(
        self, moment: TeachableMoment
    ) -> List[str]:
        """Extract skill names from a teachable moment"""
        base_skills = moment.suggested_learning.copy()
        
        # Add category-based skills
        category_skills = {
            TeachableCategory.ERROR_PATTERN: ["error_handling", "debugging", "pattern_recognition"],
            TeachableCategory.KNOWLEDGE_GAP: ["research", "eli5_learning", "concept_mastery"],
            TeachableCategory.OPTIMIZATION: ["performance_tuning", "profiling", "efficiency"],
            TeachableCategory.BEST_PRACTICE: ["clean_code", "pattern_application", "code_quality"],
            TeachableCategory.SECURITY: ["security_patterns", "vulnerability_detection", "secure_coding"],
            TeachableCategory.REFACTORING: ["refactoring", "code_modernization", "technical_debt"],
            TeachableCategory.ARCHITECTURE: ["design_patterns", "system_design", "architecture"],
        }
        
        base_skills.extend(category_skills.get(moment.category, []))
        
        # Add severity-based skill for critical items
        if moment.severity == "critical":
            base_skills.append("critical_thinking")
            base_skills.append("urgent_problem_solving")
        
        return list(set(base_skills))  # Deduplicate
    
    def register_learning_session(
        self,
        agent_handle: str,
        session_id: str,
        teachable_moments: List[TeachableMoment],
        knowledge_gaps_closed: int,
        total_gaps: int,
    ) -> Dict[str, Any]:
        """
        🎯 Register a learning session and update skills
        
        Returns:
            Dict with skill updates, confidence changes, and recommendations
        """
        profile = self.get_or_create_profile(agent_handle)
        profile.total_learning_sessions += 1
        
        # Calculate base confidence from session success
        if total_gaps == 0:
            session_confidence = 0.5
        else:
            session_confidence = knowledge_gaps_closed / total_gaps
        
        skill_updates = []
        
        # Extract and update skills from teachable moments
        for moment in teachable_moments:
            skills = self.extract_skills_from_teachable(moment)
            
            for skill_name in skills:
                self.skill_registry.add(skill_name)
                skill = profile.get_skill(skill_name)
                
                # Record this moment contributed to this skill
                if moment.moment_id not in skill.teachable_moments:
                    skill.teachable_moments.append(moment.moment_id)
                
                if session_id not in skill.learning_sessions:
                    skill.learning_sessions.append(session_id)
                
                # Boost confidence based on session success
                confidence_boost = session_confidence * 0.1  # Up to 0.1 boost
                skill.update_confidence(success=True, boost=confidence_boost)
                
                skill_updates.append({
                    "skill": skill_name,
                    "old_level": skill.level.value,
                    "new_level": skill.level.value,
                    "confidence": skill.confidence,
                    "mastery_pct": skill.get_mastery_percentage(),
                })
        
        # Update compound learning score
        profile.compound_learning_score = self._calculate_compound_score(profile)
        profile.last_updated = datetime.now()
        
        # Persist changes
        self._save_profile(profile)
        
        # Record cycle
        cycle_record = {
            "timestamp": datetime.now().isoformat(),
            "agent": agent_handle,
            "session_id": session_id,
            "moments_processed": len(teachable_moments),
            "skills_updated": len(skill_updates),
            "confidence_delta": sum(u.get("confidence", 0) for u in skill_updates) / max(len(skill_updates), 1),
            "compound_score": profile.compound_learning_score,
        }
        self.learning_cycles.append(cycle_record)
        
        return {
            "agent": agent_handle,
            "overall_confidence": profile.get_overall_confidence(),
            "skills_updated": skill_updates,
            "skills_by_level": {
                "mastered": len(profile.get_skills_by_level(SkillLevel.MASTERED)),
                "competent": len(profile.get_skills_by_level(SkillLevel.COMPETENT)),
                "learning": len(profile.get_skills_by_level(SkillLevel.LEARNING)),
                "unknown": len(profile.get_skills_by_level(SkillLevel.UNKNOWN)),
            },
            "compound_learning_score": profile.compound_learning_score,
            "recommendations": self._generate_recommendations(profile),
        }
    
    def _calculate_compound_score(self, profile: AgentSkillProfile) -> float:
        """
        Calculate compound learning score
        
        Factors:
        - Number of skills (breadth)
        - Average confidence (depth)
        - Practice count (experience)
        - Success rate (quality)
        """
        if not profile.skills:
            return 0.0
        
        # Breadth: number of skills (max 50 skills = 100%)
        breadth = min(len(profile.skills) / 50, 1.0) * 25
        
        # Depth: average confidence
        depth = profile.get_overall_confidence() * 25
        
        # Experience: total practice count (max 100 = 100%)
        total_practice = sum(s.practice_count for s in profile.skills.values())
        experience = min(total_practice / 100, 1.0) * 25
        
        # Quality: success rate
        total_success = sum(s.successful_applications for s in profile.skills.values())
        total_attempts = total_success + sum(s.failed_applications for s in profile.skills.values())
        quality = (total_success / max(total_attempts, 1)) * 25
        
        return breadth + depth + experience + quality
    
    def _generate_recommendations(self, profile: AgentSkillProfile) -> List[Dict]:
        """Generate skill improvement recommendations"""
        recommendations = []
        
        # Recommend weak skills to focus on
        weak_skills = profile.get_recommended_skills()[:3]
        for skill_name, confidence in weak_skills:
            recommendations.append({
                "type": "improve",
                "skill": skill_name,
                "current_confidence": confidence,
                "target": 0.7,
                "reason": f"Confidence below 70% ({confidence:.1%})",
            })
        
        # Recommend mastering competent skills
        competent_skills = profile.get_skills_by_level(SkillLevel.COMPETENT)
        for skill in competent_skills[:2]:
            gap_to_mastered = 0.8 - skill.confidence
            recommendations.append({
                "type": "master",
                "skill": skill.skill_name,
                "current_confidence": skill.confidence,
                "target": 0.8,
                "reason": f"Close to mastery, needs {gap_to_mastered:.1%} more confidence",
            })
        
        return recommendations
    
    def _save_profile(self, profile: AgentSkillProfile):
        """Save skill profile to disk"""
        profile_file = self.skills_path / f"{profile.agent_handle}_skills.json"
        
        data = {
            "agent_handle": profile.agent_handle,
            "agent_name": profile.agent_name,
            "created_at": profile.created_at.isoformat(),
            "last_updated": profile.last_updated.isoformat(),
            "total_learning_sessions": profile.total_learning_sessions,
            "compound_learning_score": profile.compound_learning_score,
            "overall_confidence": profile.get_overall_confidence(),
            "skills": {
                name: {
                    "skill_name": skill.skill_name,
                    "level": skill.level.value,
                    "confidence": skill.confidence,
                    "first_learned": skill.first_learned.isoformat(),
                    "last_practiced": skill.last_practiced.isoformat() if skill.last_practiced else None,
                    "practice_count": skill.practice_count,
                    "successful_applications": skill.successful_applications,
                    "failed_applications": skill.failed_applications,
                    "learning_sessions": skill.learning_sessions,
                    "teachable_moments": skill.teachable_moments,
                    "mastery_percentage": skill.get_mastery_percentage(),
                }
                for name, skill in profile.skills.items()
            },
        }
        
        profile_file.write_text(json.dumps(data, indent=2))
    
    def get_skill_leaderboard(self) -> List[Dict]:
        """Get leaderboard of agents by skill metrics"""
        leaderboard = []
        
        for handle, profile in self.agent_profiles.items():
            mastered = len(profile.get_skills_by_level(SkillLevel.MASTERED))
            competent = len(profile.get_skills_by_level(SkillLevel.COMPETENT))
            
            leaderboard.append({
                "agent": handle,
                "overall_confidence": profile.get_overall_confidence(),
                "compound_score": profile.compound_learning_score,
                "mastered_skills": mastered,
                "competent_skills": competent,
                "total_skills": len(profile.skills),
                "sessions": profile.total_learning_sessions,
            })
        
        # Sort by compound score
        leaderboard.sort(key=lambda x: x["compound_score"], reverse=True)
        return leaderboard
    
    def find_skill_experts(self, skill_name: str, min_confidence: float = 0.7) -> List[Dict]:
        """Find agents that are experts in a specific skill"""
        experts = []
        
        for handle, profile in self.agent_profiles.items():
            skill = profile.skills.get(skill_name)
            if skill and skill.confidence >= min_confidence:
                experts.append({
                    "agent": handle,
                    "confidence": skill.confidence,
                    "level": skill.level.value,
                    "practice_count": skill.practice_count,
                    "success_rate": skill.successful_applications / max(skill.practice_count, 1),
                })
        
        experts.sort(key=lambda x: x["confidence"], reverse=True)
        return experts


class MultiAgentLearningCoordinator:
    """
    🐝 Coordinates learning across multiple agents
    
    Features:
    - Skill gap analysis across agents
    - Recommended learning paths per agent
    - Cross-agent skill mentoring
    - Collective intelligence tracking
    """
    
    def __init__(self, skill_gainer: SkillGainer):
        self.skill_gainer = skill_gainer
        self.coordination_log: List[Dict] = []
    
    def analyze_skill_gaps(self) -> Dict[str, Any]:
        """Analyze skill gaps across all agents"""
        all_skills = self.skill_gainer.skill_registry
        
        if not all_skills:
            return {"status": "no_skills_registered"}
        
        # Find skills each agent is missing
        skill_coverage = {}
        for skill in all_skills:
            skill_coverage[skill] = []
            for handle, profile in self.skill_gainer.agent_profiles.items():
                if skill in profile.skills:
                    skill_coverage[skill].append({
                        "agent": handle,
                        "confidence": profile.skills[skill].confidence,
                        "level": profile.skills[skill].level.value,
                    })
        
        # Find gaps (skills with <2 experts)
        gaps = {
            skill: agents for skill, agents in skill_coverage.items()
            if len([a for a in agents if a["confidence"] >= 0.7]) < 2
        }
        
        return {
            "total_skills": len(all_skills),
            "skill_coverage": skill_coverage,
            "critical_gaps": gaps,
            "gap_count": len(gaps),
        }
    
    def recommend_cross_training(self) -> List[Dict]:
        """Recommend agents to learn from each other"""
        recommendations = []
        
        for handle, profile in self.skill_gainer.agent_profiles.items():
            weak_skills = profile.get_recommended_skills()
            
            for skill_name, confidence in weak_skills[:3]:
                # Find experts for this skill
                experts = self.skill_gainer.find_skill_experts(skill_name, min_confidence=0.7)
                
                if experts:
                    # Recommend learning from top expert
                    top_expert = experts[0]
                    if top_expert["agent"] != handle:  # Don't recommend self-learning
                        recommendations.append({
                            "learner": handle,
                            "mentor": top_expert["agent"],
                            "skill": skill_name,
                            "learner_confidence": confidence,
                            "mentor_confidence": top_expert["confidence"],
                            "potential_improvement": top_expert["confidence"] - confidence,
                        })
        
        # Sort by potential improvement
        recommendations.sort(key=lambda x: x["potential_improvement"], reverse=True)
        return recommendations[:5]  # Top 5 recommendations
    
    def get_collective_intelligence_report(self) -> Dict[str, Any]:
        """Generate collective intelligence metrics"""
        if not self.skill_gainer.agent_profiles:
            return {"status": "no_agents"}
        
        total_agents = len(self.skill_gainer.agent_profiles)
        total_skills = len(self.skill_gainer.skill_registry)
        
        # Coverage: what % of skills have at least one competent agent
        covered_skills = 0
        for skill in self.skill_gainer.skill_registry:
            for handle, profile in self.skill_gainer.agent_profiles.items():
                if skill in profile.skills and profile.skills[skill].confidence >= 0.5:
                    covered_skills += 1
                    break
        
        coverage_pct = covered_skills / max(total_skills, 1)
        
        # Redundancy: what % of skills have multiple experts
        redundant_skills = 0
        for skill in self.skill_gainer.skill_registry:
            experts = sum(
                1 for handle, profile in self.skill_gainer.agent_profiles.items()
                if skill in profile.skills and profile.skills[skill].confidence >= 0.7
            )
            if experts >= 2:
                redundant_skills += 1
        
        redundancy_pct = redundant_skills / max(total_skills, 1)
        
        # Average confidence across all agents
        avg_confidence = sum(
            p.get_overall_confidence() 
            for p in self.skill_gainer.agent_profiles.values()
        ) / total_agents
        
        return {
            "total_agents": total_agents,
            "total_skills": total_skills,
            "skill_coverage": coverage_pct,
            "expert_redundancy": redundancy_pct,
            "average_confidence": avg_confidence,
            "collective_intelligence_score": (coverage_pct + redundancy_pct + avg_confidence) / 3,
            "skill_gaps": self.analyze_skill_gaps(),
            "cross_training_opportunities": len(self.recommend_cross_training()),
        }


class EnhancedStudyEngine(StudyEngine):
    """
    🎓 Enhanced Study Engine V2 with SkillGainer Integration
    
    New Capabilities:
    - Automatic skill extraction from teachable moments
    - Multi-agent skill tracking
    - Compound learning across cycles
    - Confidence-based learning prioritization
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        super().__init__(workspace_path)
        
        # Enhanced components
        self.skill_gainer = SkillGainer(self.workspace)
        self.coordinator = MultiAgentLearningCoordinator(self.skill_gainer)
        
        # Multi-agent support
        self.target_agents: List[str] = ["swarm", "learning_agent", "study_engine"]
        self.agent_assignments: Dict[str, List[CurriculumModule]] = {}
    
    async def run_enhanced_study_cycle(
        self,
        target_agents: Optional[List[str]] = None,
        enable_multi_agent: bool = True,
    ) -> Dict[str, Any]:
        """
        🎓 Run enhanced study cycle with skill tracking
        
        Args:
            target_agents: List of agent handles to train
            enable_multi_agent: Enable multi-agent coordination
        """
        print("\n" + "="*70)
        print("🎓 ENHANCED STUDY ENGINE V2 - Compound Intelligence")
        print("="*70)
        
        if target_agents:
            self.target_agents = target_agents
        
        start_time = datetime.now()
        
        # Phase 1-3: Standard study cycle
        base_result = await self.run_study_cycle()
        
        # Phase 4: SKILL EXTRACTION (NEW)
        print("\n🎯 PHASE 4: Skill Extraction & Tracking...")
        skill_results = []
        
        for agent_handle in self.target_agents:
            # Get curriculum for this agent
            curriculum = self.get_curriculum_for_learning_agent()
            
            # Extract skills from teachable moments
            for module in curriculum:
                for moment in module.get("teachable_moments", []):
                    # Create a TeachableMoment from dict
                    tm = TeachableMoment(
                        moment_id="",
                        category=TeachableCategory(moment.get("category", "knowledge_gap")),
                        source=module.get("title", "unknown"),
                        description=moment.get("description", ""),
                        severity=moment.get("severity", "medium"),
                        suggested_learning=module.get("unknown_concepts", []),
                        confidence=0.7,
                    )
                    
                    # Register with SkillGainer
                    skill_result = self.skill_gainer.register_learning_session(
                        agent_handle=agent_handle,
                        session_id=f"study_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                        teachable_moments=[tm],
                        knowledge_gaps_closed=1,
                        total_gaps=1,
                    )
                    skill_results.append(skill_result)
        
        # Phase 5: MULTI-AGENT COORDINATION (NEW)
        if enable_multi_agent and len(self.target_agents) > 1:
            print("\n🐝 PHASE 5: Multi-Agent Learning Coordination...")
            coordination = self.coordinator.get_collective_intelligence_report()
            cross_training = self.coordinator.recommend_cross_training()
            
            print(f"   📊 Collective Intelligence Score: {coordination.get('collective_intelligence_score', 0):.1%}")
            print(f"   📊 Skill Coverage: {coordination.get('skill_coverage', 0):.1%}")
            print(f"   🤝 Cross-Training Opportunities: {len(cross_training)}")
            
            if cross_training:
                print("\n   Top Recommendations:")
                for rec in cross_training[:3]:
                    print(f"      • {rec['learner']} → learn {rec['skill']} from {rec['mentor']}")
        
        # Phase 6: LEADERBOARD & METRICS (NEW)
        print("\n🏆 PHASE 6: Skill Leaderboard...")
        leaderboard = self.skill_gainer.get_skill_leaderboard()
        
        if leaderboard:
            print("   Top Agents by Compound Learning Score:")
            for i, entry in enumerate(leaderboard[:5], 1):
                print(f"      {i}. {entry['agent']}: {entry['compound_score']:.1f} pts")
                print(f"         (Confidence: {entry['overall_confidence']:.1%}, Skills: {entry['total_skills']})")
        
        duration = (datetime.now() - start_time).total_seconds()
        
        # Compile enhanced result
        result = {
            **base_result,
            "enhanced": True,
            "agents_trained": len(self.target_agents),
            "skill_cycles": len(skill_results),
            "skill_leaderboard": leaderboard[:5],
            "collective_intelligence": coordination if enable_multi_agent else None,
            "cross_training_recommendations": cross_training[:5] if enable_multi_agent else [],
            "duration_seconds": duration,
        }
        
        print("\n" + "="*70)
        print(f"✅ Enhanced Cycle Complete")
        print(f"⏱️  Duration: {duration:.1f}s")
        print(f"🎓 Agents Trained: {len(self.target_agents)}")
        print(f"🎯 Skills Tracked: {len(self.skill_gainer.skill_registry)}")
        print("="*70)
        
        return result
    
    def get_agent_skill_dashboard(self, agent_handle: str) -> Dict[str, Any]:
        """Get skill dashboard for a specific agent"""
        profile = self.skill_gainer.get_or_create_profile(agent_handle)
        
        return {
            "agent": agent_handle,
            "overall_confidence": profile.get_overall_confidence(),
            "compound_score": profile.compound_learning_score,
            "skills": {
                "mastered": [
                    {"name": s.skill_name, "confidence": s.confidence}
                    for s in profile.get_skills_by_level(SkillLevel.MASTERED)
                ],
                "competent": [
                    {"name": s.skill_name, "confidence": s.confidence}
                    for s in profile.get_skills_by_level(SkillLevel.COMPETENT)
                ],
                "learning": [
                    {"name": s.skill_name, "confidence": s.confidence}
                    for s in profile.get_skills_by_level(SkillLevel.LEARNING)
                ],
            },
            "recommendations": self.skill_gainer._generate_recommendations(profile),
            "learning_sessions": profile.total_learning_sessions,
        }
    
    def get_system_wide_report(self) -> Dict[str, Any]:
        """Get comprehensive system-wide learning report"""
        return {
            "total_agents": len(self.skill_gainer.agent_profiles),
            "total_skills_in_registry": len(self.skill_gainer.skill_registry),
            "total_learning_cycles": len(self.skill_gainer.learning_cycles),
            "collective_intelligence": self.coordinator.get_collective_intelligence_report(),
            "leaderboard": self.skill_gainer.get_skill_leaderboard(),
            "cross_training_opportunities": self.coordinator.recommend_cross_training(),
            "skill_gaps": self.coordinator.analyze_skill_gaps(),
        }


# Convenience functions
async def run_enhanced_study(
    workspace_path: Optional[Path] = None,
    agents: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    🎓 Quick entry: Run enhanced study cycle with skill tracking
    
    Example:
        result = await run_enhanced_study(
            Path("."),
            agents=["swarm", "learning_agent", "telegram_bot"]
        )
    """
    engine = EnhancedStudyEngine(workspace_path)
    return await engine.run_enhanced_study_cycle(target_agents=agents)


def get_skill_report(agent_handle: str, workspace_path: Optional[Path] = None) -> Dict[str, Any]:
    """Get skill report for a specific agent"""
    engine = EnhancedStudyEngine(workspace_path)
    return engine.get_agent_skill_dashboard(agent_handle)


if __name__ == "__main__":
    async def demo():
        print("\n🎓 Enhanced Study Engine V2 Demo")
        print("Compound Intelligence + SkillGainer Integration")
        print("="*70)
        
        engine = EnhancedStudyEngine()
        
        # Run enhanced cycle with multiple agents
        result = await engine.run_enhanced_study_cycle(
            target_agents=["swarm", "learning_agent"],
            enable_multi_agent=True,
        )
        
        # Show system-wide report
        print("\n\n📊 SYSTEM-WIDE REPORT")
        print("="*70)
        report = engine.get_system_wide_report()
        print(f"Total Agents: {report['total_agents']}")
        print(f"Total Skills: {report['total_skills_in_registry']}")
        
        ci = report.get('collective_intelligence', {})
        if ci:
            print(f"Collective Intelligence Score: {ci.get('collective_intelligence_score', 0):.1%}")
            print(f"Average Confidence: {ci.get('average_confidence', 0):.1%}")
    
    asyncio.run(demo())
