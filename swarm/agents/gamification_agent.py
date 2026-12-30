#!/usr/bin/env python3
"""
🎮 Gamification Agent - Self-Improving Swarm
XP-System, Badges, Belohnungen und visuelle Fortschrittsanzeigen
"""

import asyncio
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import random


class BadgeTier(Enum):
    """Badge Schwierigkeitsgrade"""
    BRONZE = "🥉"
    SILVER = "🥈"
    GOLD = "🥇"
    PLATINUM = "💎"
    LEGENDARY = "👑"


@dataclass
class Badge:
    """Ein Badge im Gamification System"""
    id: str
    name: str
    description: str
    emoji: str
    tier: BadgeTier
    xp_bonus: int
    required_actions: List[str]
    icon_url: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "emoji": self.emoji,
            "tier": self.tier.value,
            "xp_bonus": self.xp_bonus,
            "required_actions": self.required_actions
        }


@dataclass
class UserGamificationProfile:
    """Gamification Profil eines Nutzers"""
    user_id: str
    xp: int = 0
    level: int = 1
    badges: List[str] = field(default_factory=list)
    streak_days: int = 0
    last_active: datetime = field(default_factory=datetime.now)
    achievements_unlocked: List[str] = field(default_factory=list)
    daily_tasks_completed: int = 0
    weekly_points: int = 0
    total_interactions: int = 0
    favorite_commands: Dict[str, int] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "user_id": self.user_id,
            "xp": self.xp,
            "level": self.level,
            "badges": self.badges,
            "streak_days": self.streak_days,
            "last_active": self.last_active.isoformat(),
            "achievements_unlocked": self.achievements_unlocked,
            "daily_tasks_completed": self.daily_tasks_completed,
            "weekly_points": self.weekly_points,
            "total_interactions": self.total_interactions,
            "favorite_commands": self.favorite_commands
        }


class GamificationAgent:
    """
    🎮 Gamification Agent
    
    Verantwortlich für:
    - XP Verwaltung und Level-Berechnung
    - Badge System mit verschiedenen Tiers
    - Daily/Weekly Challenges
    - Streak Tracking
    - Belohnungsmechaniken
    - Visuelle Fortschrittsdarstellung
    """
    
    # Level Thresholds (XP needed)
    LEVEL_THRESHOLDS = [
        0,      # Level 1
        100,    # Level 2
        250,    # Level 3
        500,    # Level 4
        1000,   # Level 5
        2000,   # Level 6
        3500,   # Level 7
        5500,   # Level 8
        8000,   # Level 9
        11000,  # Level 10
    ]
    
    # Badge Definitionen
    BADGES = {
        # Exploration Badges
        "explorer": Badge(
            id="explorer",
            name="Explorer",
            description="Beginne deine Reise mit dem Bot",
            emoji="🧭",
            tier=BadgeTier.BRONZE,
            xp_bonus=50,
            required_actions=["first_interaction"]
        ),
        "socialite": Badge(
            id="socialite",
            name="Socialite",
            description="Interagiere 50 Mal mit dem Bot",
            emoji="💬",
            tier=BadgeTier.SILVER,
            xp_bonus=100,
            required_actions=["interact_50_times"]
        ),
        "power_user": Badge(
            id="power_user",
            name="Power User",
            description="Erreiche Level 5",
            emoji="⚡",
            tier=BadgeTier.GOLD,
            xp_bonus=200,
            required_actions=["reach_level_5"]
        ),
        "legend": Badge(
            id="legend",
            name="Legend",
            description="Erreiche Level 10",
            emoji="🔥",
            tier=BadgeTier.PLATINUM,
            xp_bonus=500,
            required_actions=["reach_level_10"]
        ),
        
        # Contribution Badges
        "sharer": Badge(
            id="sharer",
            name="Knowledge Sharer",
            description="Teile 5 Ressourcen in der Library",
            emoji="📚",
            tier=BadgeTier.BRONZE,
            xp_bonus=75,
            required_actions=["share_5_resources"]
        ),
        "helper": Badge(
            id="helper",
            name="Community Helper",
            description="Hilf 10 anderen Nutzern",
            emoji="🤝",
            tier=BadgeTier.SILVER,
            xp_bonus=150,
            required_actions=["help_10_users"]
        ),
        "mentor": Badge(
            id="mentor",
            name="Mentor",
            description="Mentoriere 3 Nutzer erfolgreich",
            emoji="🎓",
            tier=BadgeTier.GOLD,
            xp_bonus=300,
            required_actions=["mentor_3_users"]
        ),
        "visionary": Badge(
            id="visionary",
            name="Visionary",
            description="Transformiere die Community",
            emoji="🌟",
            tier=BadgeTier.LEGENDARY,
            xp_bonus=1000,
            required_actions=["transform_community"]
        ),
        
        # Achievement Badges
        "streak_master": Badge(
            id="streak_master",
            name="Streak Master",
            description="7-Tage Streak aufrechterhalten",
            emoji="🔥",
            tier=BadgeTier.SILVER,
            xp_bonus=100,
            required_actions=["7_day_streak"]
        ),
        "swarm_commander": Badge(
            id="swarm_commander",
            name="Swarm Commander",
            description="Führe 20 Swarm-Aufgaben aus",
            emoji="🐝",
            tier=BadgeTier.GOLD,
            xp_bonus=250,
            required_actions=["complete_20_swarm_tasks"]
        ),
        "innovator": Badge(
            id="innovator",
            name="Innovator",
            description="Erstelle 5 neue Workflows",
            emoji="💡",
            tier=BadgeTier.GOLD,
            xp_bonus=250,
            required_actions=["create_5_workflows"]
        ),
    }
    
    # XP Rewards für verschiedene Aktionen
    XP_TABLE = {
        # Basis
        "message_sent": 1,
        "command_used": 5,
        "first_interaction": 10,
        "complete_onboarding": 20,
        
        # Community
        "share_resource": 30,
        "help_user": 40,
        "rate_agent": 25,
        "invite_friend": 50,
        
        # Produktion
        "complete_task": 50,
        "create_swarm_task": 60,
        "share_results": 40,
        "optimize_workflow": 80,
        
        # Mentoring
        "mentor_session": 100,
        "create_guide": 100,
        "lead_project": 200,
        
        # Special
        "daily_login": 15,
        "streak_bonus": 25,
        "level_up": 50,
        "unlock_badge": 75,
    }
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.profiles_path = self.workspace_path / ".knowledge" / "gamification_profiles.json"
        self.profiles: Dict[str, UserGamificationProfile] = {}
        self._load_profiles()
    
    def _load_profiles(self):
        """Lade Gamification-Profile"""
        if self.profiles_path.exists():
            try:
                with open(self.profiles_path, 'r') as f:
                    data = json.load(f)
                    for user_id, profile_data in data.items():
                        self.profiles[user_id] = UserGamificationProfile(
                            user_id=profile_data["user_id"],
                            xp=profile_data.get("xp", 0),
                            level=profile_data.get("level", 1),
                            badges=profile_data.get("badges", []),
                            streak_days=profile_data.get("streak_days", 0),
                            last_active=datetime.fromisoformat(profile_data.get("last_active", datetime.now().isoformat())),
                            achievements_unlocked=profile_data.get("achievements_unlocked", []),
                            daily_tasks_completed=profile_data.get("daily_tasks_completed", 0),
                            weekly_points=profile_data.get("weekly_points", 0),
                            total_interactions=profile_data.get("total_interactions", 0),
                            favorite_commands=profile_data.get("favorite_commands", {})
                        )
            except Exception as e:
                print(f"⚠️ Could not load gamification profiles: {e}")
    
    def _save_profiles(self):
        """Speichere Gamification-Profile"""
        try:
            self.profiles_path.parent.mkdir(parents=True, exist_ok=True)
            data = {uid: profile.to_dict() for uid, profile in self.profiles.items()}
            with open(self.profiles_path, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"⚠️ Could not save gamification profiles: {e}")
    
    def get_or_create_profile(self, user_id: str) -> UserGamificationProfile:
        """Hole oder erstelle ein Gamification-Profil"""
        if user_id not in self.profiles:
            self.profiles[user_id] = UserGamificationProfile(user_id=user_id)
            self._save_profiles()
        return self.profiles[user_id]
    
    async def award_xp(self, user_id: str, action: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Vergebe XP für eine Aktion
        """
        profile = self.get_or_create_profile(user_id)
        
        # Base XP
        base_xp = self.XP_TABLE.get(action, 5)
        
        # Multiplier based on streak
        streak_multiplier = min(2.0, 1.0 + (profile.streak_days * 0.1))
        
        # Apply streak bonus for daily login
        if action == "daily_login" and profile.streak_days > 0:
            base_xp += self.XP_TABLE.get("streak_bonus", 25) * profile.streak_days
        
        awarded_xp = int(base_xp * streak_multiplier)
        
        # Add XP
        old_xp = profile.xp
        profile.xp += awarded_xp
        profile.total_interactions += 1
        
        # Track command usage
        if context and "command" in context:
            cmd = context["command"]
            profile.favorite_commands[cmd] = profile.favorite_commands.get(cmd, 0) + 1
        
        # Check for level up
        old_level = profile.level
        new_level = self._calculate_level(profile.xp)
        
        leveled_up = new_level > old_level
        if leveled_up:
            profile.level = new_level
            # Bonus XP for level up
            profile.xp += self.XP_TABLE.get("level_up", 50)
        
        # Update streak
        self._update_streak(profile)
        
        # Check for badges
        new_badges = await self._check_badges(profile)
        
        self._save_profiles()
        
        result = {
            "user_id": user_id,
            "action": action,
            "xp_awarded": awarded_xp,
            "total_xp": profile.xp,
            "old_level": old_level,
            "new_level": profile.level,
            "leveled_up": leveled_up,
            "current_streak": profile.streak_days,
            "new_badges": new_badges,
            "multiplier": streak_multiplier
        }
        
        if leveled_up:
            result["level_up_message"] = self._generate_level_up_message(profile.level)
        
        return result
    
    def _calculate_level(self, xp: int) -> int:
        """Berechne Level basierend auf XP"""
        for i, threshold in enumerate(self.LEVEL_THRESHOLDS):
            if xp < threshold:
                return i
        return len(self.LEVEL_THRESHOLDS)
    
    def _update_streak(self, profile: UserGamificationProfile):
        """Update daily streak"""
        now = datetime.now()
        last_active = profile.last_active
        
        # Check if last active was yesterday
        yesterday = now - timedelta(days=1)
        if last_active.date() == yesterday.date():
            profile.streak_days += 1
        elif last_active.date() < yesterday.date():
            # Streak broken
            profile.streak_days = 0
        
        profile.last_active = now
    
    async def _check_badges(self, profile: UserGamificationProfile) -> List[str]:
        """Prüfe und vergebe neue Badges"""
        new_badges = []
        
        for badge_id, badge in self.BADGES.items():
            if badge_id in profile.badges:
                continue
            
            # Check requirements (simplified - in real system would track counts)
            # This is a placeholder for the actual badge checking logic
            badge_earned = False
            
            # Special badge checks
            if badge_id == "explorer" and profile.total_interactions >= 1:
                badge_earned = True
            elif badge_id == "power_user" and profile.level >= 5:
                badge_earned = True
            elif badge_id == "legend" and profile.level >= 10:
                badge_earned = True
            elif badge_id == "streak_master" and profile.streak_days >= 7:
                badge_earned = True
            elif badge_id == "socialite" and profile.total_interactions >= 50:
                badge_earned = True
            
            if badge_earned:
                profile.badges.append(badge_id)
                profile.xp += badge.xp_bonus
                new_badges.append({
                    "id": badge_id,
                    "name": badge.name,
                    "emoji": badge.emoji,
                    "tier": badge.tier.value,
                    "xp_bonus": badge.xp_bonus
                })
        
        return new_badges
    
    def _generate_level_up_message(self, new_level: int) -> str:
        """Generiere Level-Up Nachricht"""
        messages = {
            2: "🎉 Level Up! Willkommen auf Level 2! Du machst gute Fortschritte!",
            3: "🚀 Level Up! Level 3 erreicht! Du wirst immer stärker!",
            4: "⭐ Level Up! Level 4! Fast ein Meister!",
            5: "🏆 Level Up! Level 5 erreicht! Du bist jetzt ein Power User!",
            6: "💪 Level Up! Level 6! Unglaubliche Leistung!",
            7: "🔥 Level Up! Level 7! Legendärer Status erreicht!",
            8: "⚡ Level Up! Level 8! Du bist unaufhaltsam!",
            9: "👑 Level Up! Level 9! Ein wahrer Champion!",
            10: "🌟 HERZLICHEN GLÜCKWUNSCH! Level 10 - MAXIMUM POWER! Du bist eine Legende!"
        }
        return messages.get(new_level, f"🎉 Level Up! Du hast Level {new_level} erreicht!")
    
    async def get_profile_summary(self, user_id: str) -> Dict[str, Any]:
        """Get zusammenfassende Profil-Information"""
        profile = self.get_or_create_profile(user_id)
        
        # Get badge details
        badge_details = []
        for badge_id in profile.badges:
            if badge_id in self.BADGES:
                badge = self.BADGES[badge_id]
                badge_details.append({
                    "id": badge_id,
                    "name": badge.name,
                    "emoji": badge.emoji,
                    "tier": badge.tier.value
                })
        
        # Calculate XP to next level
        next_level = profile.level + 1
        xp_to_next = 0
        if next_level < len(self.LEVEL_THRESHOLDS):
            xp_to_next = self.LEVEL_THRESHOLDS[next_level] - profile.xp
        
        # Progress percentage
        if next_level < len(self.LEVEL_THRESHOLDS):
            current_threshold = self.LEVEL_THRESHOLDS[profile.level]
            next_threshold = self.LEVEL_THRESHOLDS[next_level]
            xp_in_level = profile.xp - current_threshold
            xp_needed = next_threshold - current_threshold
            progress_pct = min(100, int((xp_in_level / xp_needed) * 100))
        else:
            progress_pct = 100
        
        return {
            "user_id": user_id,
            "level": profile.level,
            "xp": profile.xp,
            "xp_to_next_level": max(0, xp_to_next),
            "progress_percentage": progress_pct,
            "streak_days": profile.streak_days,
            "total_interactions": profile.total_interactions,
            "badges": badge_details,
            "badge_count": len(profile.badges),
            "favorite_commands": sorted(
                profile.favorite_commands.items(),
                key=lambda x: x[1],
                reverse=True
            )[:5]
        }
    
    async def generate_progress_bar(self, percentage: int, length: int = 20) -> str:
        """Generiere einen Fortschrittsbalken"""
        filled = int(length * percentage / 100)
        empty = length - filled
        return "█" * filled + "░" * empty
    
    async def get_daily_challenge(self, user_id: str) -> Dict[str, Any]:
        """Generiere tägliche Challenge für Nutzer"""
        profile = self.get_or_create_profile(user_id)
        
        # Simple daily challenges
        challenges = [
            {"action": "share_resource", "description": "Teile eine Ressource", "reward": 30},
            {"action": "help_user", "description": "Hilf einem anderen Nutzer", "reward": 40},
            {"action": "complete_task", "description": "Schließe eine Aufgabe ab", "reward": 50},
            {"action": "rate_agent", "description": "Bewerte einen Agenten", "reward": 25},
            {"action": "explore_help", "description": "Erkunde das Help-Menü", "reward": 15},
        ]
        
        # Pick a random challenge based on user's level
        challenge = random.choice(challenges)
        
        return {
            "description": challenge["description"],
            "action": challenge["action"],
            "xp_reward": challenge["reward"],
            "bonus_multiplier": min(2.0, 1.0 + (profile.streak_days * 0.1))
        }
    
    async def get_leaderboard(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get XP Leaderboard"""
        sorted_profiles = sorted(
            self.profiles.values(),
            key=lambda p: (p.level, p.xp),
            reverse=True
        )
        
        return [
            {
                "rank": i + 1,
                "user_id": p.user_id,
                "level": p.level,
                "xp": p.xp,
                "badges": len(p.badges),
                "streak": p.streak_days
            }
            for i, p in enumerate(sorted_profiles[:limit])
        ]
    
    async def generate_visual_reward(self, user_id: str, reward_type: str) -> Dict[str, Any]:
        """
        Generiere visuelle Belohnung (für spätere Bild-Generierung)
        """
        profile = self.get_or_create_profile(user_id)
        
        if reward_type == "level_up":
            return {
                "type": "level_up",
                "text": f"🎉 LEVEL {profile.level} ACHIEVED! 🎉",
                "badges": [self.BADGES[b].emoji for b in profile.badges[-3:]],
                "theme": "gold" if profile.level >= 5 else "silver"
            }
        elif reward_type == "badge_earned":
            latest_badge = profile.badges[-1] if profile.badges else None
            if latest_badge and latest_badge in self.BADGES:
                badge = self.BADGES[latest_badge]
                return {
                    "type": "badge_earned",
                    "badge_name": badge.name,
                    "badge_emoji": badge.emoji,
                    "tier": badge.tier.value,
                    "text": f"{badge.emoji} {badge.name} Unlocked!"
                }
        
        return {"type": "generic", "text": "🎉 Achievement Unlocked!"}


# Convenience function
def get_gamification_agent(workspace_path: Optional[Path] = None) -> GamificationAgent:
    """Factory function to get gamification agent instance"""
    return GamificationAgent(workspace_path)


async def test_gamification_agent():
    """Test the gamification agent"""
    agent = GamificationAgent()
    
    user_id = "test_gamer_123"
    
    print("\n🎮 Testing Gamification Agent\n")
    
    # Award various XP
    actions = [
        "first_interaction",
        "complete_onboarding",
        "daily_login",
        "share_resource",
        "help_user",
        "complete_task",
        "rate_agent",
    ]
    
    for action in actions:
        result = await agent.award_xp(user_id, action)
        print(f"✅ {action}: +{result['xp_awarded']} XP (Level {result['new_level']})")
        
        if result.get('leveled_up'):
            print(f"   🎉 {result['level_up_message']}")
        
        if result.get('new_badges'):
            for badge in result['new_badges']:
                print(f"   🏆 Badge earned: {badge['emoji']} {badge['name']}")
    
    # Get profile summary
    summary = await agent.get_profile_summary(user_id)
    print(f"\n📊 Profile Summary:")
    print(f"   Level: {summary['level']}")
    print(f"   XP: {summary['xp']}")
    print(f"   Progress: {await agent.generate_progress_bar(summary['progress_percentage'])} {summary['progress_percentage']}%")
    print(f"   Streak: {summary['streak_days']} days")
    print(f"   Badges: {summary['badge_count']}")
    
    # Daily challenge
    challenge = await agent.get_daily_challenge(user_id)
    print(f"\n💡 Daily Challenge:")
    print(f"   {challenge['description']} (+{challenge['xp_reward']} XP)")


if __name__ == "__main__":
    asyncio.run(test_gamification_agent())
