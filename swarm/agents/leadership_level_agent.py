#!/usr/bin/env python3
"""
🎯 Leadership Level Agent - Self-Improving Swarm
Implementiert die 5 Levels of Leadership nach John Maxwell für Telegram Nutzer
"""

import asyncio
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, field
from enum import Enum


class LeadershipLevel(Enum):
    """Die 5 Levels of Leadership nach John Maxwell"""
    POSITION = 1      # 📋 Rechte - People follow because they have to
    PERMISSION = 2    # 🤝 Beziehungen - People follow because they want to
    PRODUCTION = 3    # 📈 Ergebnisse - People follow because of what you've done
    PEOPLE_DEV = 4    # 🌱 Reproduktion - People follow because of what you've done for them
    PINNACLE = 5      # 🏔️ Respekt - People follow because of who you are


@dataclass
class LevelRequirements:
    """Anforderungen für ein Leadership Level"""
    min_xp: int
    required_actions: List[str]
    optional_actions: List[str]
    description: str
    benefits: List[str]
    emoji: str


@dataclass
class UserLeadershipProfile:
    """Leadership Profil eines Nutzers"""
    user_id: str
    current_level: LeadershipLevel = LeadershipLevel.POSITION
    xp: int = 0
    badges: List[str] = field(default_factory=list)
    completed_actions: Set[str] = field(default_factory=set)
    mentor_for: List[str] = field(default_factory=list)  # User IDs
    mentored_by: Optional[str] = None
    joined_at: datetime = field(default_factory=datetime.now)
    last_active: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        return {
            "user_id": self.user_id,
            "current_level": self.current_level.value,
            "xp": self.xp,
            "badges": self.badges,
            "completed_actions": list(self.completed_actions),
            "mentor_for": self.mentor_for,
            "mentored_by": self.mentored_by,
            "joined_at": self.joined_at.isoformat(),
            "last_active": self.last_active.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'UserLeadershipProfile':
        return cls(
            user_id=data["user_id"],
            current_level=LeadershipLevel(data.get("current_level", 1)),
            xp=data.get("xp", 0),
            badges=data.get("badges", []),
            completed_actions=set(data.get("completed_actions", [])),
            mentor_for=data.get("mentor_for", []),
            mentored_by=data.get("mentored_by"),
            joined_at=datetime.fromisoformat(data.get("joined_at", datetime.now().isoformat())),
            last_active=datetime.fromisoformat(data.get("last_active", datetime.now().isoformat()))
        )


class LeadershipLevelAgent:
    """
    🎯 Leadership Level Agent - John Maxwell 5 Levels Implementation
    
    Verantwortlich für:
    - Assessment der aktuellen Leadership-Level
    - Tracking von XP und Fortschritt
    - Level-Up Logik
    - Mentoring-Beziehungen
    - Gamification der Leadership-Entwicklung
    """
    
    # Die 5 Levels mit detaillierten Anforderungen
    LEVELS = {
        LeadershipLevel.POSITION: LevelRequirements(
            min_xp=0,
            required_actions=["first_interaction", "complete_onboarding"],
            optional_actions=["explore_help", "view_agents"],
            description="Position - Die Basis des Leadership",
            benefits=["Grundzugriff zu Bot-Funktionen", "Explorer Badge"],
            emoji="📋"
        ),
        LeadershipLevel.PERMISSION: LevelRequirements(
            min_xp=100,
            required_actions=["rate_agent", "share_resource", "help_user"],
            optional_actions=["join_community", "invite_friend"],
            description="Permission - Aufbau von Beziehungen",
            benefits=["Affiliate-Link Zugang", "Community Features", "Contributor Badge"],
            emoji="🤝"
        ),
        LeadershipLevel.PRODUCTION: LevelRequirements(
            min_xp=500,
            required_actions=["create_swarm_task", "share_results", "complete_project"],
            optional_actions=["optimize_workflow", "automation_win"],
            description="Production - Ergebnisse liefern",
            benefits=["Early-Access zu Features", "Advanced Analytics", "Producer Badge"],
            emoji="📈"
        ),
        LeadershipLevel.PEOPLE_DEV: LevelRequirements(
            min_xp=1500,
            required_actions=["mentor_novice", "create_guide", "lead_project"],
            optional_actions=["coach_multiple", "develop_curriculum"],
            description="People Development - Andere entwickeln",
            benefits=["Mentor Status", "Backoffice Zugang", "Mentor Badge", "Revenue Share"],
            emoji="🌱"
        ),
        LeadershipLevel.PINNACLE: LevelRequirements(
            min_xp=5000,
            required_actions=["transform_community", "inspire_leaders", "create_legacy"],
            optional_actions=["strategic_influence", "vision_setting"],
            description="Pinnacle - Höchster Respekt",
            benefits=["Visionary Badge", "Direkte Entwicklungseinfluss", "Exklusive Events", "Revenue Share+"],
            emoji="🏔️"
        )
    }
    
    # XP Belohnungen für Aktionen
    XP_REWARDS = {
        # Basis Interaktionen
        "first_interaction": 10,
        "complete_onboarding": 20,
        "explore_help": 5,
        "view_agents": 5,
        
        # Level 2 - Community
        "rate_agent": 25,
        "share_resource": 30,
        "help_user": 40,
        "join_community": 15,
        "invite_friend": 50,
        
        # Level 3 - Produktion
        "create_swarm_task": 60,
        "share_results": 40,
        "complete_project": 100,
        "optimize_workflow": 80,
        "automation_win": 120,
        
        # Level 4 - Entwicklung
        "mentor_novice": 150,
        "create_guide": 100,
        "lead_project": 200,
        "coach_multiple": 250,
        "develop_curriculum": 300,
        
        # Level 5 - Vision
        "transform_community": 500,
        "inspire_leaders": 400,
        "create_legacy": 1000,
        "strategic_influence": 350,
        "vision_setting": 450
    }
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.profiles_path = self.workspace_path / ".knowledge" / "leadership_profiles.json"
        self.profiles: Dict[str, UserLeadershipProfile] = {}
        self._load_profiles()
    
    def _load_profiles(self):
        """Lade alle Nutzerprofile"""
        if self.profiles_path.exists():
            try:
                with open(self.profiles_path, 'r') as f:
                    data = json.load(f)
                    for user_id, profile_data in data.items():
                        self.profiles[user_id] = UserLeadershipProfile.from_dict(profile_data)
            except Exception as e:
                print(f"⚠️ Could not load leadership profiles: {e}")
                self.profiles = {}
    
    def _save_profiles(self):
        """Speichere alle Nutzerprofile"""
        try:
            self.profiles_path.parent.mkdir(parents=True, exist_ok=True)
            data = {uid: profile.to_dict() for uid, profile in self.profiles.items()}
            with open(self.profiles_path, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"⚠️ Could not save leadership profiles: {e}")
    
    def get_or_create_profile(self, user_id: str) -> UserLeadershipProfile:
        """Hole oder erstelle ein Nutzerprofil"""
        if user_id not in self.profiles:
            self.profiles[user_id] = UserLeadershipProfile(user_id=user_id)
            self._save_profiles()
        return self.profiles[user_id]
    
    async def assess_user_level(self, user_id: str) -> Dict[str, Any]:
        """
        Assess current leadership level based on XP and completed actions
        """
        profile = self.get_or_create_profile(user_id)
        current_level_req = self.LEVELS[profile.current_level]
        
        # Prüfe Level-Up Kriterien
        can_level_up = await self._check_level_up_criteria(profile)
        
        # Berechne Fortschritt zum nächsten Level
        progress = await self._calculate_progress(profile)
        
        return {
            "user_id": user_id,
            "current_level": {
                "value": profile.current_level.value,
                "name": profile.current_level.name,
                "emoji": current_level_req.emoji,
                "description": current_level_req.description
            },
            "xp": profile.xp,
            "badges": profile.badges,
            "can_level_up": can_level_up,
            "progress": progress,
            "completed_actions": len(profile.completed_actions),
            "next_level_requirements": await self._get_next_level_requirements(profile)
        }
    
    async def _check_level_up_criteria(self, profile: UserLeadershipProfile) -> bool:
        """Prüfe ob Nutzer das nächste Level erreichen kann"""
        current_level = profile.current_level
        
        # Max Level erreicht?
        if current_level == LeadershipLevel.PINNACLE:
            return False
        
        # Nächstes Level bestimmen
        next_level = LeadershipLevel(current_level.value + 1)
        requirements = self.LEVELS[next_level]
        
        # XP Check
        if profile.xp < requirements.min_xp:
            return False
        
        # Required Actions Check
        for action in requirements.required_actions:
            if action not in profile.completed_actions:
                return False
        
        return True
    
    async def _calculate_progress(self, profile: UserLeadershipProfile) -> Dict[str, Any]:
        """Berechne Fortschritt zum nächsten Level"""
        current_level = profile.current_level
        
        if current_level == LeadershipLevel.PINNACLE:
            return {"percentage": 100, "status": "max_level"}
        
        next_level = LeadershipLevel(current_level.value + 1)
        requirements = self.LEVELS[next_level]
        
        # XP Progress
        xp_progress = min(100, int((profile.xp / requirements.min_xp) * 100))
        
        # Actions Progress
        completed_required = sum(1 for a in requirements.required_actions if a in profile.completed_actions)
        actions_progress = int((completed_required / len(requirements.required_actions)) * 100)
        
        # Gesamtfortschritt (gewichtet: 60% XP, 40% Actions)
        overall_progress = int((xp_progress * 0.6) + (actions_progress * 0.4))
        
        return {
            "percentage": overall_progress,
            "xp_progress": xp_progress,
            "actions_progress": actions_progress,
            "xp_needed": max(0, requirements.min_xp - profile.xp),
            "actions_needed": [a for a in requirements.required_actions if a not in profile.completed_actions]
        }
    
    async def _get_next_level_requirements(self, profile: UserLeadershipProfile) -> Optional[Dict]:
        """Hole Anforderungen für das nächste Level"""
        current_level = profile.current_level
        
        if current_level == LeadershipLevel.PINNACLE:
            return None
        
        next_level = LeadershipLevel(current_level.value + 1)
        requirements = self.LEVELS[next_level]
        
        return {
            "level": next_level.value,
            "name": next_level.name,
            "emoji": requirements.emoji,
            "description": requirements.description,
            "min_xp": requirements.min_xp,
            "required_actions": requirements.required_actions,
            "optional_actions": requirements.optional_actions,
            "benefits": requirements.benefits
        }
    
    async def award_xp(self, user_id: str, action: str, multiplier: float = 1.0) -> Dict[str, Any]:
        """
        Vergebe XP für eine Aktion
        """
        profile = self.get_or_create_profile(user_id)
        
        base_xp = self.XP_REWARDS.get(action, 5)
        awarded_xp = int(base_xp * multiplier)
        
        # Add XP
        old_xp = profile.xp
        profile.xp += awarded_xp
        profile.completed_actions.add(action)
        profile.last_active = datetime.now()
        
        # Check für Level-Up
        leveled_up = False
        old_level = profile.current_level
        
        while await self._check_level_up_criteria(profile):
            profile.current_level = LeadershipLevel(profile.current_level.value + 1)
            leveled_up = True
            # Add Level-Up Badge
            level_name = profile.current_level.name.lower()
            badge = f"{profile.current_level.emoji}_{level_name}_level"
            if badge not in profile.badges:
                profile.badges.append(badge)
        
        self._save_profiles()
        
        result = {
            "user_id": user_id,
            "action": action,
            "xp_awarded": awarded_xp,
            "total_xp": profile.xp,
            "old_level": old_level.name,
            "current_level": profile.current_level.name,
            "leveled_up": leveled_up,
            "badges_earned": profile.badges
        }
        
        if leveled_up:
            result["level_up_message"] = self._generate_level_up_message(profile, old_level)
        
        return result
    
    def _generate_level_up_message(self, profile: UserLeadershipProfile, old_level: LeadershipLevel) -> str:
        """Generiere Level-Up Nachricht"""
        new_level = profile.current_level
        requirements = self.LEVELS[new_level]
        
        messages = {
            LeadershipLevel.PERMISSION: (
                f"🎉 **Level Up!** {requirements.emoji} Du hast Level 2 erreicht!\n\n"
                f"*People follow because they want to*\n\n"
                f"✨ Neue Vorteile:\n" + "\n".join(f"• {b}" for b in requirements.benefits)
            ),
            LeadershipLevel.PRODUCTION: (
                f"🚀 **Level Up!** {requirements.emoji} Du hast Level 3 erreicht!\n\n"
                f"*People follow because of what you've done*\n\n"
                f"✨ Neue Vorteile:\n" + "\n".join(f"• {b}" for b in requirements.benefits)
            ),
            LeadershipLevel.PEOPLE_DEV: (
                f"🌟 **Level Up!** {requirements.emoji} Du hast Level 4 erreicht!\n\n"
                f"*People follow because of what you've done for them*\n\n"
                f"✨ Neue Vorteile:\n" + "\n".join(f"• {b}" for b in requirements.benefits)
            ),
            LeadershipLevel.PINNACLE: (
                f"👑 **PINNACLE REACHED!** {requirements.emoji} Du hast das höchste Level erreicht!\n\n"
                f"*People follow because of who you are*\n\n"
                f"✨ Alle Vorteile freigeschaltet:\n" + "\n".join(f"• {b}" for b in requirements.benefits)
            )
        }
        
        return messages.get(new_level, "🎉 Level Up!")
    
    async def establish_mentorship(self, mentor_id: str, mentee_id: str) -> Dict[str, Any]:
        """
        Establish a mentorship relationship
        """
        mentor = self.get_or_create_profile(mentor_id)
        mentee = self.get_or_create_profile(mentee_id)
        
        # Prüfe ob Mentor Level 4+ erreicht hat
        if mentor.current_level.value < LeadershipLevel.PEOPLE_DEV.value:
            return {
                "success": False,
                "error": f"Mentor must be Level 4+ (People Development). Current: {mentor.current_level.name}"
            }
        
        # Prüfe ob Mentee nicht bereits einen Mentor hat
        if mentee.mentored_by:
            return {
                "success": False,
                "error": f"Mentee already has a mentor: {mentee.mentored_by}"
            }
        
        # Establish relationship
        if mentee_id not in mentor.mentor_for:
            mentor.mentor_for.append(mentee_id)
        mentee.mentored_by = mentor_id
        
        # Award XP for mentorship
        await self.award_xp(mentor_id, "mentor_novice")
        
        self._save_profiles()
        
        return {
            "success": True,
            "mentor_id": mentor_id,
            "mentee_id": mentee_id,
            "mentor_level": mentor.current_level.name,
            "mentee_level": mentee.current_level.name
        }
    
    async def get_leaderboard(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get leaderboard of top users
        """
        sorted_profiles = sorted(
            self.profiles.values(),
            key=lambda p: (p.current_level.value, p.xp),
            reverse=True
        )
        
        return [
            {
                "rank": i + 1,
                "user_id": p.user_id,
                "level": p.current_level.name,
                "level_emoji": self.LEVELS[p.current_level].emoji,
                "xp": p.xp,
                "badges": len(p.badges)
            }
            for i, p in enumerate(sorted_profiles[:limit])
        ]
    
    async def get_recommended_actions(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get recommended next actions for a user
        """
        profile = self.get_or_create_profile(user_id)
        current_level = profile.current_level
        
        if current_level == LeadershipLevel.PINNACLE:
            return []
        
        next_level = LeadershipLevel(current_level.value + 1)
        requirements = self.LEVELS[next_level]
        
        # Finde fehlende required actions
        missing_required = [
            action for action in requirements.required_actions
            if action not in profile.completed_actions
        ]
        
        # Finde optional actions die noch nicht gemacht wurden
        missing_optional = [
            action for action in requirements.optional_actions
            if action not in profile.completed_actions
        ]
        
        recommendations = []
        
        for action in missing_required:
            recommendations.append({
                "action": action,
                "type": "required",
                "xp_reward": self.XP_REWARDS.get(action, 5),
                "priority": "high"
            })
        
        for action in missing_optional[:2]:  # Max 2 optionale
            recommendations.append({
                "action": action,
                "type": "optional",
                "xp_reward": self.XP_REWARDS.get(action, 5),
                "priority": "medium"
            })
        
        return recommendations


# Convenience functions for direct usage
def get_leadership_agent(workspace_path: Optional[Path] = None) -> LeadershipLevelAgent:
    """Factory function to get leadership agent instance"""
    return LeadershipLevelAgent(workspace_path)


async def test_leadership_agent():
    """Test the leadership agent"""
    agent = LeadershipLevelAgent()
    
    # Test user
    user_id = "test_user_123"
    
    # Award some XP
    print("\n🎯 Testing Leadership Level Agent\n")
    
    result = await agent.award_xp(user_id, "first_interaction")
    print(f"✅ First interaction: +{result['xp_awarded']} XP")
    
    result = await agent.award_xp(user_id, "complete_onboarding")
    print(f"✅ Onboarding: +{result['xp_awarded']} XP")
    
    # Check status
    status = await agent.assess_user_level(user_id)
    print(f"\n📊 User Status:")
    print(f"   Level: {status['current_level']['emoji']} {status['current_level']['name']}")
    print(f"   XP: {status['xp']}")
    print(f"   Progress: {status['progress']['percentage']}%")
    
    # Award more XP to level up
    for action in ["rate_agent", "share_resource", "help_user"]:
        result = await agent.award_xp(user_id, action)
        print(f"✅ {action}: +{result['xp_awarded']} XP")
        if result.get('leveled_up'):
            print(f"\n{result['level_up_message']}\n")
    
    # Final assessment
    final_status = await agent.assess_user_level(user_id)
    print(f"\n🏆 Final Status:")
    print(f"   Level: {final_status['current_level']['name']}")
    print(f"   Total XP: {final_status['xp']}")
    print(f"   Badges: {', '.join(final_status['badges_earned'])}")
    
    # Get recommendations
    recs = await agent.get_recommended_actions(user_id)
    print(f"\n💡 Recommended Actions:")
    for rec in recs[:3]:
        print(f"   • {rec['action']} (+{rec['xp_reward']} XP) [{rec['type']}]")


if __name__ == "__main__":
    asyncio.run(test_leadership_agent())
