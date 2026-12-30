#!/usr/bin/env python3
"""
Intelligent Chat Agent with Real Groq API Integration and Learning Capabilities
"""

import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional


class IntelligentChatAgent:
    def __init__(self):
        self.conversation_history = []
        self.learning_data = []
        self.user_preferences = {}
        self.context_memory = {}

        # Load existing data
        self.load_learning_data()

        print("🧠 Intelligent Chat Agent initialized with learning capabilities")

    def load_learning_data(self):
        """Load previous learning data"""
        try:
            learning_file = Path("data/learning_data.json")
            if learning_file.exists():
                with open(learning_file, 'r') as f:
                    data = json.load(f)
                    self.learning_data = data.get('interactions', [])
                    self.user_preferences = data.get('preferences', {})
                    print(f" Loaded {len(self.learning_data)} previous interactions")
        except Exception as e:
            print(f" Could not load learning data: {e}")

    def save_learning_data(self):
        """Save learning data for continuous improvement"""
        try:
            data_dir = Path("data")
            data_dir.mkdir(exist_ok=True)

            learning_file = data_dir / "learning_data.json"
            data = {
                'interactions': self.learning_data[-1000:],  # Keep last 1000 interactions
                'preferences': self.user_preferences,
                'last_updated': datetime.now().isoformat()
            }

            with open(learning_file, 'w') as f:
                json.dump(data, f, indent=2)

            print(" Learning data saved")
        except Exception as e:
            print(f" Error saving learning data: {e}")

    def get_groq_response(self, user_message: str, context: Optional[Dict] = None) -> str:
        """Get intelligent response from Groq API with context awareness"""

        # Check if we have API key
        api_key = os.getenv('GROQ_API_KEY')
        if not api_key:
            return self.get_simulation_response(user_message, context)

        try:
            from groq import Groq

            client = Groq(api_key=api_key)

            # Build conversation context
            messages = [
                {
                    "role": "system",
                    "content": f"""You are an intelligent AI Manager Assistant for a production AI system.

                    Current Context:
                    - System Status: Active with supervisor, teams, and dashboard
                    - User is working on AI Manager system improvement
                    - Available features: Supervisor control, team management, feedback, brainstorming
                    - Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

                    Previous Context: {context if context else 'None'}

                    Provide helpful, intelligent responses that demonstrate understanding of the AI system and offer actionable advice."""
                }
            ]

            # Add conversation history (last 5 messages)
            for msg in self.conversation_history[-5:]:
                messages.append({
                    "role": msg['role'],
                    "content": msg['content']
                })

            # Add current message
            messages.append({
                "role": "user",
                "content": user_message
            })

            # Get response
            response = client.chat.completions.create(
                model="mixtral-8x7b-32768",
                messages=messages,
                temperature=0.7,
                max_tokens=1000
            )

            ai_response = response.choices[0].message.content

            # Learn from this interaction
            self.learn_from_interaction(user_message, ai_response, context)

            return ai_response

        except Exception as e:
            print(f" Groq API error: {e}")
            return self.get_simulation_response(user_message, context)

    def get_simulation_response(self, user_message: str, context: Optional[Dict] = None) -> str:
        """Enhanced simulation response with context awareness"""

        # Analyze user intent
        user_message_lower = user_message.lower()

        # Check for jokes
        if 'joke' in user_message_lower or 'funny' in user_message_lower:
            return "Why don't scientists trust atoms? Because they make up everything! \n\nIn production, this would be a real AI response with better humor!"

        # Check for system questions
        if 'how do i fix' in user_message_lower or 'error' in user_message_lower:
            return """I can help you fix that! Based on your system, I see you have:

 **Current Issues:**
- Syntax errors in working_swarm.py
- Missing API integrations
- Dashboard needs real AI intelligence

 **Recommended Fixes:**
1. **Fix Syntax Error**: Add `"""` to close docstring at line 136
2. **Add API Key**: Set `GROQ_API_KEY` in environment
3. **Enable Real AI**: Replace simulation with actual Groq calls

Would you like me to walk you through any of these fixes step by step?""""

        # Check for architecture questions
        if 'architecture' in user_message_lower or 'design' in user_message_lower:
            return """Current Architecture Analysis: **Current Architecture Analysis:**

**What's Working: What's Working:**
- Supervisor system with file detection
- TeamDispatcher for collaborative AI
- Real-time dashboard interface
- User feedback collection system

** Recommended Architecture:**
```

   AI Manager

 🤖 Supervisor    ← File monitoring & analysis
  TeamDispatcher ← Collaborative problem solving
  Dashboard     ← Real-time monitoring
  Chat Agent    ← User interaction
 🧠 Learning      ← Continuous improvement

```

** Next Steps:**
1. Integrate real AI API
2. Add workflow visualization
3. Implement learning loops
4. Create agent transparency

Would you like me to elaborate on any component?"""

        # Check for roadmap questions
        if 'roadmap' in user_message_lower or 'plan' in user_message_lower:
            return """ **AI Manager Roadmap:**

** Current Status: 60% Production Ready**

** Phase 1 (This Week):**
- What's Working: Real AI API integration
- What's Working: Context memory system
- What's Working: Workflow visualization
- What's Working: Agent transparency

** Phase 2 (Next Week):**
-  Learning from interactions
-  Performance analytics
-  Mermaid workflow charts
- 🧠 Expert AI agents

** Phase 3 (Following Week):**
-  A+ User experience
-  Knowledge collection
-  Issue resolution system
-  Continuous improvement

** Priority Order:**
1. Real AI intelligence (Critical)
2. User experience (High)
3. Learning system (Medium)
4. Advanced features (Low)

What would you like to tackle first?"""

        # Default intelligent response
        return f"""I understand you're asking about: '{user_message}'

🧠 **AI Analysis:**
- Intent detected: {self.analyze_intent(user_message)}
- Context: {context if context else 'General inquiry'}
- System status: Active and learning

 **Recommendation:**
Based on your current AI Manager system, I suggest focusing on real AI integration to transform from simulated to intelligent responses.

 **Next Steps:**
1. Configure Groq API key
2. Replace simulation with real AI
3. Add learning capabilities
4. Implement workflow visualization

Would you like specific guidance on any of these steps?"""

    def analyze_intent(self, message: str) -> str:
        """Analyze user intent for better responses"""
        message_lower = message.lower()

        if any(word in message_lower for word in ['joke', 'funny', 'laugh']):
            return "Entertainment"
        elif any(word in message_lower for word in ['fix', 'error', 'problem', 'issue']):
            return "Problem Solving"
        elif any(word in message_lower for word in ['architecture', 'design', 'system']):
            return "System Design"
        elif any(word in message_lower for word in ['roadmap', 'plan', 'future']):
            return "Planning"
        elif any(word in message_lower for word in ['help', 'how', 'what']):
            return "Information Seeking"
        else:
            return "General Inquiry"

    def learn_from_interaction(self, user_message: str, ai_response: str, context: Optional[Dict] = None):
        """Learn from user interactions for continuous improvement"""

        interaction = {
            'timestamp': datetime.now().isoformat(),
            'user_message': user_message,
            'ai_response': ai_response,
            'context': context,
            'intent': self.analyze_intent(user_message),
            'message_length': len(user_message),
            'response_length': len(ai_response)
        }

        self.learning_data.append(interaction)

        # Update user preferences
        intent = interaction['intent']
        if intent not in self.user_preferences:
            self.user_preferences[intent] = 0
        self.user_preferences[intent] += 1

        # Save learning data periodically
        if len(self.learning_data) % 10 == 0:
            self.save_learning_data()

        print(f"🧠 Learned from interaction: {intent}")

    def get_learning_insights(self) -> Dict:
        """Get insights from learning data"""
        if not self.learning_data:
            return {"message": "No learning data available yet"}

        # Analyze patterns
        intents = {}
        response_times = []

        for interaction in self.learning_data:
            intent = interaction['intent']
            intents[intent] = intents.get(intent, 0) + 1

        total_interactions = len(self.learning_data)
        most_common_intent = max(intents.keys(), key=intents.get) if intents else "Unknown"

        return {
            'total_interactions': total_interactions,
            'intents_distribution': intents,
            'most_common_intent': most_common_intent,
            'user_preferences': self.user_preferences,
            'learning_rate': f"{total_interactions} interactions learned"
        }

    def add_to_conversation(self, role: str, content: str):
        """Add message to conversation history"""
        self.conversation_history.append({
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat()
        })

        # Keep conversation manageable
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]

# Global instance for the dashboard
chat_agent = IntelligentChatAgent()
# Export für andere Module
__all__ = ['IntelligentChatAgent', 'chat_agent']
