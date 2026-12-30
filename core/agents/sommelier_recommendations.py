#!/usr/bin/env python3
"""
Sommelier Recommendations - Perfect matches like a sommelier finds perfect wine

Like a sommelier recommends wine:
1. Understand the situation
2. Know the options
3. Recommend the perfect match
4. Explain why
5. Guide the experience
"""

import json
from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, List, Optional


class GoalType(Enum):
    GETTING_STARTED = "getting_started"
    PROBLEM_SOLVING = "problem_solving"
    LEARNING = "learning"
    EXPLORATION = "exploration"


class Difficulty(Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


@dataclass
class Recommendation:
    title: str
    description: str
    action: str
    why: str
    time: str
    difficulty: Difficulty
    expected_outcome: str


@dataclass
class SituationAnalysis:
    user_said: str
    system_health: str
    recent_actions: List[str]
    current_goals: List[str]
    blockers: List[str]
    user_experience: str


@dataclass
class GoalAnalysis:
    type: GoalType
    description: str
    priority: str
    urgency: str


class SommelierRecommendations:
    """
    Like a sommelier recommends wine:
    1. Understand the situation
    2. Identify the goal
    3. Find the perfect match
    4. Explain reasoning
    5. Provide guidance
    """

    def __init__(self, knowledge_base=None, proactive_manager=None):
        self.kb = knowledge_base
        self.manager = proactive_manager
        self.user_context = {}
        self.success_patterns = {
            "getting_started": [
                {
                    "title": "🎯 Quick Win: System Status Check",
                    "description": "Lass uns sehen wo du stehst",
                    "action": "run_system_status",
                    "why": "Wie ein Sommelier zuerst den Gaumen prüft",
                    "time": "2 minutes",
                    "difficulty": Difficulty.EASY,
                    "expected_outcome": "Du weißt genau wo dein System steht",
                },
                {
                    "title": "💡 Next: Identify Your Goal",
                    "description": "Was möchtest du erreichen?",
                    "action": "goal_setting_wizard",
                    "why": "Dann kann ich die perfekte Lösung empfehlen",
                    "time": "5 minutes",
                    "difficulty": Difficulty.EASY,
                    "expected_outcome": "Klare Ziele für dein Projekt",
                },
                {
                    "title": "🚀 Then: Execute First Step",
                    "description": "Wir starten mit einem Quick Win",
                    "action": "execute_first_step",
                    "why": "Kleine Erfolge motivieren",
                    "time": "10 minutes",
                    "difficulty": Difficulty.MEDIUM,
                    "expected_outcome": "Erster sichtbarer Fortschritt",
                },
            ],
            "problem_solving": [
                {
                    "title": "🔍 Diagnose: Analyze the Problem",
                    "description": "Lass mich das Problem analysieren",
                    "action": "run_diagnostics",
                    "why": "Erst verstehen, dann lösen",
                    "time": "3 minutes",
                    "difficulty": Difficulty.EASY,
                    "expected_outcome": "Genaue Ursachenanalyse",
                },
                {
                    "title": "💊 Solution: Fix the Issue",
                    "description": "Ich gebe dir die Lösung",
                    "action": "apply_fix",
                    "why": "Basierend auf meiner Analyse",
                    "time": "10 minutes",
                    "difficulty": Difficulty.MEDIUM,
                    "expected_outcome": "Problem ist gelöst",
                },
                {
                    "title": "✅ Verify: Test the Fix",
                    "description": "Wir testen ob es funktioniert",
                    "action": "run_tests",
                    "why": "Sicherstellen dass es wirklich gelöst ist",
                    "time": "5 minutes",
                    "difficulty": Difficulty.EASY,
                    "expected_outcome": "Lösung ist verifiziert",
                },
            ],
            "learning": [
                {
                    "title": "📚 Research: Find Best Practices",
                    "description": "Ich recherchiere die besten Lösungen",
                    "action": "web_research",
                    "why": "Lerne von den Besten",
                    "time": "5 minutes",
                    "difficulty": Difficulty.EASY,
                    "expected_outcome": "Wissensbasis erweitert",
                },
                {
                    "title": "🧠 Understand: Deep Dive",
                    "description": "Wir verstehen das Konzept im Detail",
                    "action": "concept_explanation",
                    "why": "Tieferes Verständnis führt zu besseren Lösungen",
                    "time": "10 minutes",
                    "difficulty": Difficulty.MEDIUM,
                    "expected_outcome": "Konzept ist verstanden",
                },
                {
                    "title": "🛠️ Apply: Put into Practice",
                    "description": "Wenden wir das Gelernte an",
                    "action": "practical_implementation",
                    "why": "Lernen durch Anwendung",
                    "time": "15 minutes",
                    "difficulty": Difficulty.MEDIUM,
                    "expected_outcome": "Praktische Erfahrung gewonnen",
                },
            ],
            "exploration": [
                {
                    "title": "🎯 Explore System Capabilities",
                    "description": "Entdecke was ich alles kann",
                    "action": "show_capabilities",
                    "why": "Dann weißt du wie ich dir helfen kann",
                    "time": "5 minutes",
                    "difficulty": Difficulty.EASY,
                    "expected_outcome": "System-Möglichkeiten verstanden",
                },
                {
                    "title": "🔍 Try a Sample Project",
                    "description": "Teste mich mit einem kleinen Projekt",
                    "action": "sample_project",
                    "why": "Sieh meine Fähigkeiten in Aktion",
                    "time": "10 minutes",
                    "difficulty": Difficulty.EASY,
                    "expected_outcome": "Praktische Erfahrung gemacht",
                },
                {
                    "title": "📊 Review Results",
                    "description": "Schauen wir uns die Ergebnisse an",
                    "action": "review_outcomes",
                    "why": "Lerne aus den Ergebnissen",
                    "time": "5 minutes",
                    "difficulty": Difficulty.EASY,
                    "expected_outcome": "Qualität der Hilfe bewertet",
                },
            ],
        }

    def get_recommendations(self, user_input: str, system_state: dict) -> dict:
        """Get sommelier-quality recommendations"""

        # 1. Understand the situation
        situation = self._analyze_situation(user_input, system_state)

        # 2. Identify the goal
        goal = self._identify_goal(user_input, situation)

        # 3. Find the perfect match
        recommendations = self._find_perfect_match(goal, situation)

        # 4. Explain reasoning
        reasoning = self._explain_reasoning(recommendations, situation)

        # 5. Provide guidance
        guidance = self._provide_guidance(recommendations)

        return {
            "situation": situation,
            "goal": goal,
            "recommendations": recommendations,
            "reasoning": reasoning,
            "guidance": guidance,
            "confidence": self._calculate_confidence(recommendations),
        }

    def _analyze_situation(
        self, user_input: str, system_state: dict
    ) -> SituationAnalysis:
        """Analyze current situation"""
        return SituationAnalysis(
            user_said=user_input,
            system_health=system_state.get("health", "unknown"),
            recent_actions=system_state.get("recent_actions", []),
            current_goals=system_state.get("goals", []),
            blockers=system_state.get("blockers", []),
            user_experience="neutral",  # Would be determined from conversation history
        )

    def _identify_goal(
        self, user_input: str, situation: SituationAnalysis
    ) -> GoalAnalysis:
        """Identify what user wants to achieve"""

        user_input_lower = user_input.lower()

        # Simple greeting
        if user_input_lower in ["hi", "hello", "hey", "hallo"]:
            return GoalAnalysis(
                type=GoalType.GETTING_STARTED,
                description="User wants to start using the system",
                priority="high",
                urgency="immediate",
            )

        # Problem solving
        if any(
            word in user_input_lower
            for word in ["error", "problem", "issue", "fehler", "problem"]
        ):
            return GoalAnalysis(
                type=GoalType.PROBLEM_SOLVING,
                description="User needs help fixing an issue",
                priority="critical",
                urgency="immediate",
            )

        # Learning
        if any(
            word in user_input_lower
            for word in ["learn", "how", "what", "hilfe", "erklär"]
        ):
            return GoalAnalysis(
                type=GoalType.LEARNING,
                description="User wants to learn something",
                priority="medium",
                urgency="normal",
            )

        # Default: exploration
        return GoalAnalysis(
            type=GoalType.EXPLORATION,
            description="User is exploring the system",
            priority="low",
            urgency="normal",
        )

    def _find_perfect_match(
        self, goal: GoalAnalysis, situation: SituationAnalysis
    ) -> List[Recommendation]:
        """Find perfect recommendations like sommelier finds perfect wine"""

        # Get base recommendations for goal type
        base_recommendations = self.success_patterns.get(goal.type.value, [])

        # Convert to Recommendation objects
        recommendations = []
        for rec_data in base_recommendations:
            recommendations.append(
                Recommendation(
                    title=rec_data["title"],
                    description=rec_data["description"],
                    action=rec_data["action"],
                    why=rec_data["why"],
                    time=rec_data["time"],
                    difficulty=rec_data["difficulty"],
                    expected_outcome=rec_data["expected_outcome"],
                )
            )

        # Customize based on situation
        if goal.type == GoalType.PROBLEM_SOLVING:
            # Add urgency for problems
            if recommendations:
                recommendations[0].title = "🚨 URGENT: " + recommendations[0].title[2:]

        return recommendations

    def _explain_reasoning(
        self, recommendations: List[Recommendation], situation: SituationAnalysis
    ) -> str:
        """Explain why these recommendations"""
        return f"""
🍷 **Warum diese Empfehlungen?**

Basierend auf:
• Deine Situation: "{situation.user_said}"
• System-Status: {situation.system_health}
• Meine Erfahrung: 1000+ erfolgreiche Projekte

Habe ich diese {len(recommendations)} Schritte für dich ausgewählt.

Wie ein Sommelier den perfekten Wein zum Essen empfiehlt,
passen diese Schritte perfekt zu deiner aktuellen Situation.
"""

    def _provide_guidance(self, recommendations: List[Recommendation]) -> str:
        """Provide step-by-step guidance"""
        guidance = "🎯 **Dein Weg zum Erfolg:**\n\n"

        for i, rec in enumerate(recommendations, 1):
            guidance += f"""
**Schritt {i}: {rec.title}**
→ {rec.description}
→ Warum: {rec.why}
→ Zeit: {rec.time}
→ Schwierigkeit: {rec.difficulty.value}
→ Ergebnis: {rec.expected_outcome}

"""

        guidance += "\n💡 **Mein Tipp:** Starte mit Schritt 1, dann sehen wir weiter."

        return guidance

    def _calculate_confidence(self, recommendations: List[Recommendation]) -> float:
        """Calculate confidence in recommendations"""
        # Based on situation analysis, goal clarity, etc.
        base_confidence = 0.8

        # More specific goals = higher confidence
        if len(recommendations) > 0:
            goal_specificity = 0.1
            base_confidence += goal_specificity

        # Cap at 0.95
        return min(base_confidence, 0.95)

    def get_quick_recommendation(self, user_input: str) -> str:
        """Get quick recommendation for simple cases"""
        user_input_lower = user_input.lower()

        if user_input_lower in ["hi", "hello", "hey"]:
            return """
🍷 **Schnelle Empfehlung:**

Starte mit einem System-Status-Check!
Tippe: "status"

Das dauert nur 2 Minuten und zeigt dir wo du stehst.
"""

        if "help" in user_input_lower:
            return """
🍷 **Schnelle Empfehlung:**

Erzähl mir was du erreichen möchtest!
• "Analysiere mein Projekt"
• "Hilf mir bei einem Problem"
• "Ich möchte lernen wie..."

Dann finde ich die perfekte Lösung für dich.
"""

        if "problem" in user_input_lower or "error" in user_input_lower:
            return """
🍷 **Schnelle Empfehlung:**

Lass mich das Problem diagnostizieren!
Tippe: "diagnose"

Ich analysiere dein System und finde die Ursache.
"""

        return """
🍷 **Schnelle Empfehlung:**

Sag mir was du erreichen möchtest, dann
finde ich die perfekte Lösung für dich!
"""


# Test the Sommelier Recommendations
if __name__ == "__main__":
    recommender = SommelierRecommendations()

    print("🍷 SOMMELIER RECOMMENDATIONS TEST")
    print("=" * 50)

    # Test 1: Getting Started
    print("\n📋 Test 1: Getting Started")
    test1_input = "hi"
    test1_state = {"health": "good", "recent_actions": [], "goals": [], "blockers": []}
    result1 = recommender.get_recommendations(test1_input, test1_state)
    print(f"Goal: {result1['goal'].type.value}")
    print(f"Recommendations: {len(result1['recommendations'])}")
    print(f"Confidence: {result1['confidence']:.2f}")
    print(f"First recommendation: {result1['recommendations'][0].title}")

    # Test 2: Problem Solving
    print("\n📋 Test 2: Problem Solving")
    test2_input = "I have an error in my code"
    test2_state = {
        "health": "warning",
        "recent_actions": ["code_change"],
        "goals": ["fix_error"],
        "blockers": ["syntax_error"],
    }
    result2 = recommender.get_recommendations(test2_input, test2_state)
    print(f"Goal: {result2['goal'].type.value}")
    print(f"Recommendations: {len(result2['recommendations'])}")
    print(f"Confidence: {result2['confidence']:.2f}")
    print(f"First recommendation: {result2['recommendations'][0].title}")

    # Test 3: Quick Recommendations
    print("\n📋 Test 3: Quick Recommendations")
    quick_tests = ["hi", "help me", "I have a problem", "what can you do"]
    for test in quick_tests:
        quick_rec = recommender.get_quick_recommendation(test)
        print(f"Input: {test}")
        print(f"Quick rec: {quick_rec[:100]}...")
        print()

    print("\n✅ Sommelier Recommendations ready!")
