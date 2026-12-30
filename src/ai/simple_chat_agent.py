#!/usr/bin/env python3
"""
Simple Chat Agent - Dashboard Integration

Einfache Lösung für Import Error im Dashboard.
Statt komplexer intelligent_chat_agent.py eine stabile Basis.
"""

import json
from datetime import datetime
from typing import Any, Dict, List


class SimpleChatAgent:
    """Einfacher, stabiler Chat Agent für Dashboard Integration"""

    def __init__(self):
        self.conversation_history = []
        self.learning_data = []

        self.responses = {
            "hello": "🍷 Hallo! Ich bin dein Sommelier Manager. Wie kann ich dir helfen?",
            "help": "🎯 Ich kann dir helfen bei:\n• Strategic Planning\n• Project Management\n• Knowledge Management\n• System Analysis",
            "dashboard": "📊 Das Dashboard zeigt:\n• Master Sommelier Status\n• Strategic Metrics\n• Performance Data\n• Learning Progress",
            "sommelier": "🍷 Der Sommelier ist dein strategischer AI-Assistent:\n• Request Processing\n• Multi-Strategy Generation\n• Risk Assessment\n• Learning Integration",
            "default": "🤔 Ich verstehe deine Anfrage. Lass mich dir mit strategischer Planung helfen!",
        }

    def get_response(self, message: str) -> str:
        """Generiere Antwort basierend auf Message"""
        message_lower = message.lower()

        # Einfache Keyword-Erkennung
        if any(word in message_lower for word in ["hello", "hallo", "hi"]):
            return self.responses["hello"]
        elif any(word in message_lower for word in ["help", "hilfe", "unterstützung"]):
            return self.responses["help"]
        elif any(
            word in message_lower for word in ["dashboard", "übersicht", "status"]
        ):
            return self.responses["dashboard"]
        elif any(word in message_lower for word in ["sommelier", "manager", "ai"]):
            return self.responses["sommelier"]
        else:
            return self.responses["default"]

    def chat(self, message: str) -> Dict[str, Any]:
        """Haupt-Chat-Methode für Dashboard"""
        timestamp = datetime.now().isoformat()
        response = self.get_response(message)

        # Speichere im History
        self.conversation_history.append(
            {"timestamp": timestamp, "message": message, "response": response}
        )

        # History begrenzen
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]

        return {
            "response": response,
            "timestamp": timestamp,
            "history_count": len(self.conversation_history),
        }

    def get_learning_insights(self) -> Dict[str, Any]:
        """Gib Learning Insights zurück (Simple Version)"""
        return {
            "total_interactions": len(self.conversation_history),
            "learning_rate": "0.85 (simulated)",
            "top_topics": ["strategic planning", "system analysis", "ai integration"],
            "improvement_areas": ["deeper analysis", "context memory"],
            "last_updated": datetime.now().isoformat(),
        }

    def get_groq_response(self, user_input: str, context: Dict[str, Any] = None) -> str:
        """Gib Groq-Response zurück (Simple Version)"""
        response = self.get_response(user_input)

        # Speichere in learning_data
        self.learning_data.append(
            {
                "timestamp": datetime.now().isoformat(),
                "user_input": user_input,
                "response": response,
                "context": context or {},
            }
        )

        # Learning data begrenzen
        if len(self.learning_data) > 100:
            self.learning_data = self.learning_data[-100:]

        return response

    def get_status(self) -> Dict[str, Any]:
        """Gib Agent-Status zurück"""
        return {
            "agent_type": "SimpleChatAgent",
            "status": "active",
            "conversation_count": len(self.conversation_history),
            "capabilities": ["basic_chat", "keyword_response", "history_tracking"],
            "last_activity": (
                self.conversation_history[-1]["timestamp"]
                if self.conversation_history
                else None
            ),
        }


# Global instance für Dashboard
chat_agent = SimpleChatAgent()

# Export für andere Module
__all__ = ["SimpleChatAgent", "chat_agent"]
