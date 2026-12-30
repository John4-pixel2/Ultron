"""
Phase 3: Memory & Personalization System
Context-aware interactions with user preferences and conversation memory
"""

import json
import hashlib
from dataclasses import dataclass, asdict, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional
from collections import defaultdict
import uuid


@dataclass
class UserPreference:
    """User preference settings"""
    language: str = "en"
    theme: str = "dark"
    auto_suggestions: bool = True
    typing_animation: bool = True
    notification_enabled: bool = True
    preferred_agents: List[str] = field(default_factory=list)
    custom_shortcuts: Dict[str, str] = field(default_factory=dict)


@dataclass
class ConversationMemory:
    """Memory of a conversation session"""
    session_id: str
    user_id: str
    agent_name: str
    messages: List[Dict[str, Any]] = field(default_factory=list)
    context_summary: str = ""
    extracted_facts: List[str] = field(default_factory=list)
    user_intent_history: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class AgentPersonalityAdaptation:
    """How an agent adapts its personality for a user"""
    user_id: str
    agent_name: str
    formality_level: float = 0.5  # 0 = casual, 1 = formal
    verbosity_level: float = 0.5  # 0 = concise, 1 = detailed
    technical_depth: float = 0.5  # 0 = simple, 1 = technical
    humor_level: float = 0.3  # 0 = serious, 1 = humorous
    response_speed: str = "balanced"  # fast, balanced, thorough
    learned_patterns: List[str] = field(default_factory=list)
    successful_approaches: List[str] = field(default_factory=list)


@dataclass
class SkillLearningRecord:
    """Record of skill learning progress"""
    user_id: str
    skill_name: str
    exposure_count: int = 0
    practice_count: int = 0
    mastery_level: float = 0.0  # 0.0 to 1.0
    last_practiced: Optional[str] = None
    learning_resources_used: List[str] = field(default_factory=list)


class UserProfileManager:
    """Manages user profiles and preferences"""
    
    def __init__(self, project_root: Path = None):
        self.project_root = project_root or Path(__file__).parent.parent
        self.profiles_path = self.project_root / ".knowledge" / "user_profiles"
        self.profiles_path.mkdir(parents=True, exist_ok=True)
        self._cache: Dict[str, Dict[str, Any]] = {}
    
    def _get_user_file_path(self, user_id: str) -> Path:
        """Get storage path for a user profile"""
        hashed_id = hashlib.sha256(user_id.encode()).hexdigest()[:16]
        return self.profiles_path / f"user_{hashed_id}.json"
    
    def get_user_profile(self, user_id: str) -> Dict[str, Any]:
        """Load or create user profile"""
        if user_id in self._cache:
            return self._cache[user_id]
        
        file_path = self._get_user_file_path(user_id)
        
        if file_path.exists():
            with open(file_path, 'r') as f:
                profile = json.load(f)
        else:
            profile = self._create_default_profile(user_id)
        
        self._cache[user_id] = profile
        return profile
    
    def _create_default_profile(self, user_id: str) -> Dict[str, Any]:
        """Create default profile for new user"""
        return {
            "user_id": user_id,
            "created_at": datetime.now().isoformat(),
            "preferences": asdict(UserPreference()),
            "interaction_stats": {
                "total_sessions": 0,
                "total_messages": 0,
                "favorite_agent": None,
                "most_used_skills": []
            },
            "agent_adaptations": {},
            "skill_learning": {},
            "conversation_history": []
        }
    
    def update_preferences(self, user_id: str, preferences: Dict[str, Any]):
        """Update user preferences"""
        profile = self.get_user_profile(user_id)
        profile["preferences"].update(preferences)
        profile["last_updated"] = datetime.now().isoformat()
        self._save_profile(user_id, profile)
    
    def _save_profile(self, user_id: str, profile: Dict[str, Any]):
        """Save profile to disk"""
        file_path = self._get_user_file_path(user_id)
        with open(file_path, 'w') as f:
            json.dump(profile, f, indent=2)
        self._cache[user_id] = profile
    
    def record_interaction(self, user_id: str, agent_name: str, message_type: str):
        """Record user interaction statistics"""
        profile = self.get_user_profile(user_id)
        stats = profile["interaction_stats"]
        
        if message_type == "session_start":
            stats["total_sessions"] += 1
        else:
            stats["total_messages"] += 1
        
        # Update favorite agent
        if "agent_usage" not in stats:
            stats["agent_usage"] = defaultdict(int)
        stats["agent_usage"][agent_name] += 1
        
        # Find favorite
        favorite = max(stats["agent_usage"].items(), key=lambda x: x[1])[0]
        stats["favorite_agent"] = favorite
        
        self._save_profile(user_id, profile)


class ConversationMemoryManager:
    """Manages conversation memory and context"""
    
    def __init__(self, project_root: Path = None):
        self.project_root = project_root or Path(__file__).parent.parent
        self.memory_path = self.project_root / ".knowledge" / "conversations"
        self.memory_path.mkdir(parents=True, exist_ok=True)
        self.active_sessions: Dict[str, ConversationMemory] = {}
    
    def start_session(self, user_id: str, agent_name: str) -> str:
        """Start a new conversation session"""
        session_id = f"{user_id}_{agent_name}_{uuid.uuid4().hex[:8]}"
        
        memory = ConversationMemory(
            session_id=session_id,
            user_id=user_id,
            agent_name=agent_name
        )
        
        self.active_sessions[session_id] = memory
        return session_id
    
    def add_message(self, session_id: str, role: str, content: str, 
                   metadata: Dict[str, Any] = None):
        """Add a message to the conversation"""
        if session_id not in self.active_sessions:
            raise ValueError(f"Session {session_id} not found")
        
        memory = self.active_sessions[session_id]
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        memory.messages.append(message)
        memory.last_updated = datetime.now().isoformat()
        
        # Extract facts from user messages
        if role == "user":
            self._extract_facts(memory, content)
            self._track_intent(memory, content)
    
    def _extract_facts(self, memory: ConversationMemory, content: str):
        """Extract key facts from user message (simplified)"""
        # Simple pattern-based fact extraction
        content_lower = content.lower()
        
        # Look for preference statements
        if "i prefer" in content_lower or "i like" in content_lower:
            memory.extracted_facts.append(f"User preference: {content}")
        
        # Look for capability mentions
        if "i'm good at" in content_lower or "i know" in content_lower:
            memory.extracted_facts.append(f"User capability: {content}")
        
        # Look for goal statements
        if "i want" in content_lower or "i need" in content_lower:
            memory.extracted_facts.append(f"User goal: {content}")
    
    def _track_intent(self, memory: ConversationMemory, content: str):
        """Track user intent patterns"""
        content_lower = content.lower()
        
        intent_patterns = {
            "question": ["?", "how", "what", "why", "when", "where"],
            "action": ["do", "create", "make", "build", "implement"],
            "analysis": ["analyze", "review", "check", "audit", "examine"],
            "learning": ["learn", "understand", "explain", "teach"],
            "help": ["help", "assist", "support", "guide"]
        }
        
        for intent, patterns in intent_patterns.items():
            if any(p in content_lower for p in patterns):
                memory.user_intent_history.append(intent)
                break
    
    def get_context_summary(self, session_id: str) -> str:
        """Generate context summary for an ongoing session"""
        if session_id not in self.active_sessions:
            return "No active session"
        
        memory = self.active_sessions[session_id]
        
        summary_parts = []
        
        # Recent message count
        recent_count = min(5, len(memory.messages))
        summary_parts.append(f"Recent {recent_count} messages in conversation")
        
        # User intent pattern
        if memory.user_intent_history:
            most_common = max(set(memory.user_intent_history), 
                            key=memory.user_intent_history.count)
            summary_parts.append(f"User primarily seeking: {most_common}")
        
        # Key facts
        if memory.extracted_facts:
            summary_parts.append(f"Key facts learned: {len(memory.extracted_facts)}")
        
        return " | ".join(summary_parts)
    
    def get_relevant_context(self, session_id: str, query: str, 
                            max_messages: int = 3) -> List[Dict[str, Any]]:
        """Get relevant previous messages for context"""
        if session_id not in self.active_sessions:
            return []
        
        memory = self.active_sessions[session_id]
        
        # Simple relevance scoring based on keyword overlap
        query_words = set(query.lower().split())
        scored_messages = []
        
        for msg in memory.messages[:-1]:  # Exclude last message (current query)
            msg_words = set(msg["content"].lower().split())
            overlap = len(query_words & msg_words)
            if overlap > 0:
                scored_messages.append((overlap, msg))
        
        # Sort by relevance and return top N
        scored_messages.sort(key=lambda x: x[0], reverse=True)
        return [msg for _, msg in scored_messages[:max_messages]]
    
    def save_session(self, session_id: str):
        """Save session to persistent storage"""
        if session_id not in self.active_sessions:
            return
        
        memory = self.active_sessions[session_id]
        
        # Save to file
        file_path = self.memory_path / f"session_{session_id}.json"
        with open(file_path, 'w') as f:
            json.dump(asdict(memory), f, indent=2)
    
    def load_previous_sessions(self, user_id: str, agent_name: str, 
                              limit: int = 5) -> List[Dict[str, Any]]:
        """Load previous conversation sessions"""
        sessions = []
        
        for file_path in self.memory_path.glob(f"session_{user_id}_{agent_name}_*.json"):
            with open(file_path, 'r') as f:
                session_data = json.load(f)
                sessions.append(session_data)
        
        # Sort by last updated and return recent ones
        sessions.sort(key=lambda x: x.get("last_updated", ""), reverse=True)
        return sessions[:limit]


class AgentPersonalityEngine:
    """Manages agent personality adaptation per user"""
    
    def __init__(self, project_root: Path = None):
        self.project_root = project_root or Path(__file__).parent.parent
        self.adaptations_path = self.project_root / ".knowledge" / "agent_adaptations.json"
        self.adaptations: Dict[str, AgentPersonalityAdaptation] = {}
        self._load_adaptations()
    
    def _load_adaptations(self):
        """Load saved adaptations"""
        if self.adaptations_path.exists():
            with open(self.adaptations_path, 'r') as f:
                data = json.load(f)
                for key, adaptation_data in data.items():
                    self.adaptations[key] = AgentPersonalityAdaptation(**adaptation_data)
    
    def _get_adaptation_key(self, user_id: str, agent_name: str) -> str:
        """Generate key for user-agent pair"""
        return f"{user_id}:{agent_name}"
    
    def get_adaptation(self, user_id: str, agent_name: str) -> AgentPersonalityAdaptation:
        """Get or create personality adaptation"""
        key = self._get_adaptation_key(user_id, agent_name)
        
        if key not in self.adaptations:
            self.adaptations[key] = AgentPersonalityAdaptation(
                user_id=user_id,
                agent_name=agent_name
            )
        
        return self.adaptations[key]
    
    def learn_from_interaction(self, user_id: str, agent_name: str, 
                             user_message: str, agent_response: str,
                             user_feedback: Optional[str] = None):
        """Learn from user interaction to adapt personality"""
        adaptation = self.get_adaptation(user_id, agent_name)
        
        user_lower = user_message.lower()
        
        # Adjust formality based on user language
        if any(word in user_lower for word in ["hey", "hi", "yo", "dude"]):
            adaptation.formality_level = max(0.2, adaptation.formality_level - 0.05)
        elif any(word in user_lower for word in ["dear", "please", "would you", "could you"]):
            adaptation.formality_level = min(0.9, adaptation.formality_level + 0.05)
        
        # Adjust verbosity based on message length
        msg_length = len(user_message.split())
        if msg_length < 5:
            adaptation.verbosity_level = max(0.2, adaptation.verbosity_level - 0.03)
        elif msg_length > 30:
            adaptation.verbosity_level = min(0.9, adaptation.verbosity_level + 0.03)
        
        # Track successful approaches
        if user_feedback == "positive" or any(word in user_lower for word in ["thanks", "great", "perfect", "exactly"]):
            adaptation.successful_approaches.append(agent_response[:100])
            if len(adaptation.successful_approaches) > 10:
                adaptation.successful_approaches.pop(0)
        
        self._save_adaptations()
    
    def _save_adaptations(self):
        """Save adaptations to disk"""
        self.adaptations_path.parent.mkdir(parents=True, exist_ok=True)
        data = {key: asdict(adaptation) for key, adaptation in self.adaptations.items()}
        with open(self.adaptations_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get_personality_prompt(self, user_id: str, agent_name: str) -> str:
        """Generate personality adjustment prompt for agent"""
        adaptation = self.get_adaptation(user_id, agent_name)
        
        adjustments = []
        
        # Formality
        if adaptation.formality_level < 0.3:
            adjustments.append("Use casual, friendly language")
        elif adaptation.formality_level > 0.7:
            adjustments.append("Use formal, professional language")
        
        # Verbosity
        if adaptation.verbosity_level < 0.3:
            adjustments.append("Be concise and to-the-point")
        elif adaptation.verbosity_level > 0.7:
            adjustments.append("Provide detailed, comprehensive explanations")
        
        # Technical depth
        if adaptation.technical_depth < 0.3:
            adjustments.append("Use simple, non-technical language")
        elif adaptation.technical_depth > 0.7:
            adjustments.append("Use technical terminology appropriate for experts")
        
        # Humor
        if adaptation.humor_level > 0.6:
            adjustments.append("Include occasional light humor when appropriate")
        
        if adjustments:
            return "Personality adaptation: " + " | ".join(adjustments)
        return ""


class SkillLearningTracker:
    """Tracks skill learning progress for users"""
    
    def __init__(self, project_root: Path = None):
        self.project_root = project_root or Path(__file__).parent.parent
        self.tracker_path = self.project_root / ".knowledge" / "skill_learning.json"
        self.records: Dict[str, SkillLearningRecord] = {}
        self._load_records()
    
    def _load_records(self):
        """Load learning records"""
        if self.tracker_path.exists():
            with open(self.tracker_path, 'r') as f:
                data = json.load(f)
                for key, record_data in data.items():
                    self.records[key] = SkillLearningRecord(**record_data)
    
    def _get_record_key(self, user_id: str, skill_name: str) -> str:
        return f"{user_id}:{skill_name}"
    
    def get_record(self, user_id: str, skill_name: str) -> SkillLearningRecord:
        """Get or create learning record"""
        key = self._get_record_key(user_id, skill_name)
        
        if key not in self.records:
            self.records[key] = SkillLearningRecord(
                user_id=user_id,
                skill_name=skill_name
            )
        
        return self.records[key]
    
    def record_exposure(self, user_id: str, skill_name: str, 
                       resource: Optional[str] = None):
        """Record user exposure to a skill"""
        record = self.get_record(user_id, skill_name)
        record.exposure_count += 1
        
        if resource:
            record.learning_resources_used.append(resource)
        
        self._save_records()
    
    def record_practice(self, user_id: str, skill_name: str, 
                       success: bool):
        """Record practice attempt"""
        record = self.get_record(user_id, skill_name)
        record.practice_count += 1
        record.last_practiced = datetime.now().isoformat()
        
        # Update mastery level with exponential moving average
        success_value = 1.0 if success else 0.0
        alpha = 0.3  # Learning rate
        record.mastery_level = (alpha * success_value + 
                               (1 - alpha) * record.mastery_level)
        
        self._save_records()
    
    def get_skill_recommendations(self, user_id: str) -> List[Dict[str, Any]]:
        """Get skill recommendations based on learning progress"""
        user_records = [
            record for key, record in self.records.items()
            if record.user_id == user_id
        ]
        
        # Find skills ready for practice (exposed but not mastered)
        recommendations = []
        for record in user_records:
            if record.exposure_count > 0 and record.mastery_level < 0.7:
                recommendations.append({
                    "skill": record.skill_name,
                    "mastery_level": record.mastery_level,
                    "exposures": record.exposure_count,
                    "practices": record.practice_count,
                    "priority": "practice"
                })
        
        # Sort by mastery level (ascending)
        recommendations.sort(key=lambda x: x["mastery_level"])
        return recommendations[:5]
    
    def _save_records(self):
        """Save records to disk"""
        self.tracker_path.parent.mkdir(parents=True, exist_ok=True)
        data = {key: asdict(record) for key, record in self.records.items()}
        with open(self.tracker_path, 'w') as f:
            json.dump(data, f, indent=2)


class MemoryPersonalizationSystem:
    """Main system combining all Phase 3 components"""
    
    def __init__(self, project_root: Path = None):
        self.project_root = project_root or Path(__file__).parent.parent
        self.user_profiles = UserProfileManager(self.project_root)
        self.conversation_memory = ConversationMemoryManager(self.project_root)
        self.personality_engine = AgentPersonalityEngine(self.project_root)
        self.skill_tracker = SkillLearningTracker(self.project_root)
    
    def start_personalized_session(self, user_id: str, agent_name: str) -> Dict[str, Any]:
        """Start a personalized session with all context loaded"""
        # Get user profile
        profile = self.user_profiles.get_user_profile(user_id)
        
        # Start conversation session
        session_id = self.conversation_memory.start_session(user_id, agent_name)
        
        # Get personality adaptation
        adaptation = self.personality_engine.get_adaptation(user_id, agent_name)
        personality_prompt = self.personality_engine.get_personality_prompt(user_id, agent_name)
        
        # Load previous sessions for context
        previous_sessions = self.conversation_memory.load_previous_sessions(
            user_id, agent_name, limit=3
        )
        
        # Get skill recommendations
        skill_recommendations = self.skill_tracker.get_skill_recommendations(user_id)
        
        return {
            "session_id": session_id,
            "user_preferences": profile["preferences"],
            "personality_prompt": personality_prompt,
            "previous_sessions": len(previous_sessions),
            "skill_recommendations": skill_recommendations,
            "adaptation_stats": {
                "formality": adaptation.formality_level,
                "verbosity": adaptation.verbosity_level,
                "technical_depth": adaptation.technical_depth
            }
        }
    
    def process_message(self, user_id: str, session_id: str, 
                       agent_name: str, message: str) -> Dict[str, Any]:
        """Process user message with full personalization"""
        # Add to conversation memory
        self.conversation_memory.add_message(session_id, "user", message)
        
        # Get relevant context
        relevant_context = self.conversation_memory.get_relevant_context(
            session_id, message
        )
        
        # Learn from interaction
        self.personality_engine.learn_from_interaction(user_id, agent_name, message, "")
        
        # Update user stats
        self.user_profiles.record_interaction(user_id, agent_name, "message")
        
        # Get current context summary
        context_summary = self.conversation_memory.get_context_summary(session_id)
        
        return {
            "relevant_context": relevant_context,
            "context_summary": context_summary,
            "personality_prompt": self.personality_engine.get_personality_prompt(
                user_id, agent_name
            )
        }
    
    def get_user_dashboard(self, user_id: str) -> Dict[str, Any]:
        """Get comprehensive user dashboard data"""
        profile = self.user_profiles.get_user_profile(user_id)
        skill_recommendations = self.skill_tracker.get_skill_recommendations(user_id)
        
        # Get all adaptations for this user
        user_adaptations = {}
        for key, adaptation in self.personality_engine.adaptations.items():
            if adaptation.user_id == user_id:
                user_adaptations[adaptation.agent_name] = {
                    "formality": adaptation.formality_level,
                    "verbosity": adaptation.verbosity_level,
                    "successful_approaches": len(adaptation.successful_approaches)
                }
        
        return {
            "user_id": user_id,
            "preferences": profile["preferences"],
            "interaction_stats": profile["interaction_stats"],
            "skill_recommendations": skill_recommendations,
            "agent_adaptations": user_adaptations,
            "joined_at": profile.get("created_at", "Unknown")
        }


# Demo function
def demo_phase_3():
    """Demo the memory and personalization system"""
    print("🧠 Phase 3: Memory & Personalization Demo")
    print("=" * 60)
    
    system = MemoryPersonalizationSystem()
    
    # Simulate user session
    user_id = "demo_user_123"
    agent_name = "Sommelier"
    
    print(f"\n👤 Starting personalized session for {user_id}")
    session_data = system.start_personalized_session(user_id, agent_name)
    
    print(f"✅ Session ID: {session_data['session_id']}")
    print(f"🎨 Preferences: {session_data['user_preferences']['language']}")
    print(f"🎯 Personality Prompt: {session_data['personality_prompt'][:80]}...")
    print(f"📚 Previous Sessions: {session_data['previous_sessions']}")
    
    # Simulate conversation
    messages = [
        "Hey, can you help me understand the system architecture?",
        "Great! Now I need to design a new API endpoint.",
        "Thanks! That was really helpful."
    ]
    
    print("\n💬 Processing messages:")
    for msg in messages:
        print(f"   User: {msg[:50]}...")
        result = system.process_message(user_id, session_data['session_id'], 
                                        agent_name, msg)
        print(f"   → Context: {result['context_summary']}")
    
    # Show user dashboard
    print("\n📊 User Dashboard:")
    dashboard = system.get_user_dashboard(user_id)
    print(f"   Total Sessions: {dashboard['interaction_stats']['total_sessions']}")
    print(f"   Total Messages: {dashboard['interaction_stats']['total_messages']}")
    print(f"   Favorite Agent: {dashboard['interaction_stats']['favorite_agent']}")
    print(f"   Agent Adaptations: {len(dashboard['agent_adaptations'])}")


if __name__ == "__main__":
    demo_phase_3()
