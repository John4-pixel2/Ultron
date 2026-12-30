#!/usr/bin/env python3
"""
Sommelier Intelligence - Contextual Understanding & Personalized Responses

Like a real sommelier:
1. Understand context
2. Read the situation
3. Provide personalized recommendation
4. Explain reasoning
"""

import json
import re
from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, List, Optional


class UserIntent(Enum):
    GREETING = "greeting"
    SEEKING_HELP = "seeking_help"
    PROBLEM_SOLVING = "problem_solving"
    GOAL_SETTING = "goal_setting"
    GENERAL_QUERY = "general_query"


class UserEmotion(Enum):
    FRIENDLY = "friendly"
    CURIOUS = "curious"
    FRUSTRATED = "frustrated"
    MOTIVATED = "motivated"
    NEUTRAL = "neutral"


@dataclass
class IntentAnalysis:
    intent: UserIntent
    emotion: UserEmotion
    confidence: float
    next_action: str
    context_clues: List[str]


class SommelierIntelligence:
    """
    Like a sommelier recommends wine:
    - Understand the customer's taste
    - Read the situation
    - Provide perfect recommendation
    - Explain the reasoning
    """

    def __init__(self):
        self.conversation_context = []
        self.user_preferences = {}
        self.project_state = None
        self.greeting_patterns = [
            r"\b(hi|hello|hey|hallo|guten tag|servus|grüß gott)\b",
            r"\b(guten morgen|guten abend|guten tag)\b",
            r"^\s*(hi|hello|hey)\s*$",
        ]
        self.help_patterns = [
            r"\b(help|hilfe|how|wie|what|was|explain|erklär)\b",
            r"\b(can you|kannst du|could you)\b",
            r"\b(questions|fragen|guide|anleitung)\b",
        ]
        self.problem_patterns = [
            r"\b(problem|error|issue|fehler|problem|bug|crash)\b",
            r"\b(doesn\'t work|funktioniert nicht|geht nicht)\b",
            r"\b(broken|kaputt|defekt|failed)\b",
        ]
        self.goal_patterns = [
            r"\b(want|need|should|must|möchte|brauche|sollte)\b",
            r"\b(create|build|make|erstellen|bauen)\b",
            r"\b(achieve|reach|erreichen)\b",
        ]

    def understand_intent(self, user_input: str) -> IntentAnalysis:
        """Understand what user REALLY wants"""

        user_input_lower = user_input.lower().strip()
        context_clues = []

        # Greeting detection
        for pattern in self.greeting_patterns:
            if re.search(pattern, user_input_lower, re.IGNORECASE):
                return IntentAnalysis(
                    intent=UserIntent.GREETING,
                    emotion=UserEmotion.FRIENDLY,
                    confidence=0.95,
                    next_action="welcome_and_guide",
                    context_clues=["greeting_pattern_matched"],
                )

        # Help seeking
        for pattern in self.help_patterns:
            if re.search(pattern, user_input_lower, re.IGNORECASE):
                return IntentAnalysis(
                    intent=UserIntent.SEEKING_HELP,
                    emotion=UserEmotion.CURIOUS,
                    confidence=0.85,
                    next_action="provide_guidance",
                    context_clues=["help_pattern_matched"],
                )

        # Problem statement
        for pattern in self.problem_patterns:
            if re.search(pattern, user_input_lower, re.IGNORECASE):
                return IntentAnalysis(
                    intent=UserIntent.PROBLEM_SOLVING,
                    emotion=UserEmotion.FRUSTRATED,
                    confidence=0.90,
                    next_action="diagnose_and_solve",
                    context_clues=["problem_pattern_matched"],
                )

        # Goal setting
        for pattern in self.goal_patterns:
            if re.search(pattern, user_input_lower, re.IGNORECASE):
                return IntentAnalysis(
                    intent=UserIntent.GOAL_SETTING,
                    emotion=UserEmotion.MOTIVATED,
                    confidence=0.80,
                    next_action="plan_and_execute",
                    context_clues=["goal_pattern_matched"],
                )

        # Default: general query
        return IntentAnalysis(
            intent=UserIntent.GENERAL_QUERY,
            emotion=UserEmotion.NEUTRAL,
            confidence=0.60,
            next_action="intelligent_response",
            context_clues=["no_specific_pattern"],
        )

    def craft_sommelier_response(self, intent: IntentAnalysis, user_input: str) -> str:
        """Craft response like a sommelier recommends wine"""

        # Store in context
        self.conversation_context.append(
            {
                "user_input": user_input,
                "intent": intent.intent.value,
                "emotion": intent.emotion.value,
                "timestamp": "2026-03-06T18:00:00",
            }
        )

        if intent.intent == UserIntent.GREETING:
            return self._greeting_response()
        elif intent.intent == UserIntent.SEEKING_HELP:
            return self._help_response(user_input)
        elif intent.intent == UserIntent.PROBLEM_SOLVING:
            return self._problem_solving_response(user_input)
        elif intent.intent == UserIntent.GOAL_SETTING:
            return self._goal_setting_response(user_input)
        else:
            return self._intelligent_response(user_input)

    def _greeting_response(self) -> str:
        """Warm, welcoming, guiding"""
        return """
👋 Willkommen! Ich bin dein AI Manager Sommelier.

Wie ein Sommelier den perfekten Wein empfiehlt, helfe ich dir,
die perfekte Lösung für dein Projekt zu finden.

🎯 Was ich für dich tun kann:

1. 💬 **Intelligente Gespräche**
   → Mit 8 Experten-Agenten (Architecture, UX, Security, etc.)

2. 🌾 **Web-Recherche**
   → Lerne von den Besten (Sabrina.dev, GitHub, etc.)

3. 🎯 **Strategische Planung**
   → Auto-generiere Ziele und Workflows

4. 📊 **System-Optimierung**
   → Verbessere Code-Qualität automatisch

🍷 **Meine Empfehlung für dich:**

Erzähl mir kurz:
• Was ist dein aktuelles Projekt?
• Was möchtest du erreichen?
• Wo steckst du fest?

Dann finde ich die perfekte Lösung für dich - wie ein Sommelier
den perfekten Wein für dein Dinner findet. 🎯
"""

    def _help_response(self, user_input: str) -> str:
        """Provide contextual help"""
        return f"""
🤔 Du fragst: "{user_input}"

Lass mich dir helfen - hier sind die besten Optionen:

📚 **Schnelle Hilfe:**
• Tippe 'status' → Zeigt System-Status
• Tippe 'examples' → Zeigt Beispiele
• Tippe 'guide' → Zeigt vollständige Anleitung

🎯 **Oder sag mir direkt:**
• "Analysiere mein Projekt"
• "Verbessere meine Code-Qualität"
• "Plane meine nächsten Schritte"
• "Lerne von [URL]"

💡 **Mein Tipp:**
Starte mit "Analysiere mein Projekt" - dann sehe ich,
wo du stehst und kann dir die beste Empfehlung geben.

Was möchtest du tun? 🍷
"""

    def _problem_solving_response(self, user_input: str) -> str:
        """Diagnose and solve"""
        return f"""
🔍 Problem erkannt: "{user_input}"

Lass mich das analysieren wie ein Sommelier einen Wein prüft:

**Schritt 1: Diagnose** 🔬
→ Ich analysiere dein System...
→ Ich prüfe die Logs...
→ Ich identifiziere die Ursache...

**Schritt 2: Lösung** 💡
→ Ich konsultiere meine 8 Experten...
→ Ich finde die beste Lösung...
→ Ich gebe dir konkrete Schritte...

**Schritt 3: Umsetzung** ✅
→ Ich helfe dir bei der Implementierung...
→ Ich teste die Lösung...
→ Ich stelle sicher, dass es funktioniert...

🎯 **Lass uns starten:**
Beschreibe das Problem genauer, oder tippe 'diagnose'
für eine automatische System-Analyse.
"""

    def _goal_setting_response(self, user_input: str) -> str:
        """Help set and achieve goals"""
        return f"""
🎯 Ziel erkannt: "{user_input}"

Perfekt! Lass uns das wie ein Profi angehen:

**1. Ziel klären** 🎯
→ Was genau möchtest du erreichen?
→ Bis wann soll es fertig sein?
→ Was ist der Erfolgsmaßstab?

**2. Plan erstellen** 📋
→ Ich nutze meinen Proactive Manager
→ Ich generiere konkrete Schritte
→ Ich priorisiere nach Wichtigkeit

**3. Ausführen** 🚀
→ Ich koordiniere meine 8 Experten
→ Ich überwache den Fortschritt
→ Ich passe den Plan an wenn nötig

🍷 **Meine Empfehlung:**
Sag mir mehr über dein Ziel, dann erstelle ich dir
einen maßgeschneiderten Plan - wie ein Sommelier
ein perfektes Menü zusammenstellt.
"""

    def _intelligent_response(self, user_input: str) -> str:
        """Intelligent, context-aware response"""
        # This would use the actual AI agents
        return f"""
🧠 Ich analysiere: "{user_input}"

Moment, ich konsultiere meine Experten...

[Hier würde die echte AI-Antwort kommen]

💡 **Basierend auf meiner Analyse empfehle ich:**
1. [Konkrete Empfehlung 1]
2. [Konkrete Empfehlung 2]
3. [Konkrete Empfehlung 3]

🎯 **Nächster Schritt:**
[Klarer, umsetzbarer nächster Schritt]

Möchtest du mehr Details zu einem dieser Punkte? 🍷
"""

    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get summary of conversation for learning"""
        if not self.conversation_context:
            return {"status": "no_conversation"}

        intent_counts = {}
        emotion_counts = {}

        for ctx in self.conversation_context:
            intent_counts[ctx["intent"]] = intent_counts.get(ctx["intent"], 0) + 1
            emotion_counts[ctx["emotion"]] = emotion_counts.get(ctx["emotion"], 0) + 1

        return {
            "total_interactions": len(self.conversation_context),
            "intent_distribution": intent_counts,
            "emotion_distribution": emotion_counts,
            "last_intent": self.conversation_context[-1]["intent"],
            "learning_insights": self._generate_learning_insights(
                intent_counts, emotion_counts
            ),
        }

    def _generate_learning_insights(self, intents: Dict, emotions: Dict) -> List[str]:
        """Generate learning insights from conversation patterns"""
        insights = []

        # Most common intent
        if intents:
            most_common = max(intents, key=intents.get)
            insights.append(f"Häufigste Anfrage: {most_common}")

        # Emotional patterns
        if emotions.get("frustrated", 0) > emotions.get("motivated", 0):
            insights.append("Benutzer braucht mehr Unterstützung bei Problemen")
        elif emotions.get("motivated", 0) > 2:
            insights.append("Benutzer ist zielorientiert - gute Planung nötig")

        return insights


# Test the Sommelier Intelligence
if __name__ == "__main__":
    sommelier = SommelierIntelligence()

    print("🍷 SOMMELIER INTELLIGENCE TEST")
    print("=" * 40)

    # Test 1: Greeting
    test1 = "hi"
    intent1 = sommelier.understand_intent(test1)
    response1 = sommelier.craft_sommelier_response(intent1, test1)
    print(f"Input: {test1}")
    print(f"Intent: {intent1.intent.value}")
    print(f"Response: {response1[:100]}...")
    print()

    # Test 2: Help
    test2 = "help me with my project"
    intent2 = sommelier.understand_intent(test2)
    response2 = sommelier.craft_sommelier_response(intent2, test2)
    print(f"Input: {test2}")
    print(f"Intent: {intent2.intent.value}")
    print(f"Response: {response2[:100]}...")
    print()

    # Test 3: Problem
    test3 = "I have an error in my code"
    intent3 = sommelier.understand_intent(test3)
    response3 = sommelier.craft_sommelier_response(intent3, test3)
    print(f"Input: {test3}")
    print(f"Intent: {intent3.intent.value}")
    print(f"Response: {response3[:100]}...")
    print()

    # Test 4: Goal
    test4 = "I want to build a web app"
    intent4 = sommelier.understand_intent(test4)
    response4 = sommelier.craft_sommelier_response(intent4, test4)
    print(f"Input: {test4}")
    print(f"Intent: {intent4.intent.value}")
    print(f"Response: {response4[:100]}...")
    print()

    # Show conversation summary
    summary = sommelier.get_conversation_summary()
    print("📊 Conversation Summary:")
    print(json.dumps(summary, indent=2))

    print("\n✅ Sommelier Intelligence ready!")
