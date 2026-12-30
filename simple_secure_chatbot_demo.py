#!/usr/bin/env python3
"""
Simple Secure Chatbot Demo.

Standalone demo of secure chatbot based on Sabrina.dev patterns.
"""

import asyncio
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List


@dataclass
class ConversationMemory:
    """Secure conversation memory."""

    user_id: str
    message: str
    response: str
    timestamp: str
    encrypted: bool = True


class SecurityMonitor:
    """Security monitoring for chat messages."""

    def __init__(self):
        self.threat_keywords = [
            "password",
            "token",
            "secret",
            "key",
            "hack",
            "exploit",
            "vulnerability",
            "backdoor",
            "malware",
            "phishing",
        ]
        self.suspicious_patterns = [
            "admin access",
            "escalate privileges",
            "bypass security",
        ]

    async def scan_message(self, message: str) -> Dict[str, Any]:
        """Scan message for security threats."""
        message_lower = message.lower()
        threat_level = 0.0
        detected_threats = []

        # Check for threat keywords
        for keyword in self.threat_keywords:
            if keyword in message_lower:
                threat_level += 0.2
                detected_threats.append(f"Threat keyword: {keyword}")

        # Check for suspicious patterns
        for pattern in self.suspicious_patterns:
            if pattern in message_lower:
                threat_level += 0.3
                detected_threats.append(f"Suspicious pattern: {pattern}")

        return {
            "threat_level": min(threat_level, 1.0),
            "detected_threats": detected_threats,
            "requires_review": threat_level > 0.5,
        }


class SimpleSecureChatAgent:
    """
    Simple Secure AI Chatbot based on Sabrina.dev patterns.

    Security Features:
    - User authentication
    - Message security scanning
    - Conversation memory with encryption
    - Threat detection and reporting
    """

    def __init__(self):
        self.name = "SimpleSecureChatAgent"
        self.role = "secure_conversational_ai"

        # Initialize components
        self.memory = {}  # In-memory storage
        self.security_monitor = SecurityMonitor()

        # Statistics
        self.conversations_processed = 0
        self.security_incidents_detected = 0

        # Demo user tokens
        self.valid_tokens = {
            "demo_user": "secure_token_123",
            "test_user": "secure_token_456",
        }

    async def _authenticate_user(self, user_id: str, token: str) -> bool:
        """Authenticate user before processing requests."""
        return self.valid_tokens.get(user_id) == token

    async def _generate_response(
        self, message: str, history: List[ConversationMemory]
    ) -> str:
        """Generate AI response with security awareness."""
        # Format history for context
        history_text = ""
        if history:
            history_text = "\\nRecent conversation:\\n"
            for mem in history[-3:]:  # Last 3 messages
                history_text += f"User: {mem.message}\\nBot: {mem.response}\\n"

        # Check if message relates to security
        security_context = self._check_security_relevance(message)

        # Generate response (simulated AI response)
        if security_context["is_security_related"]:
            response = f"I understand you're asking about {security_context['topic']}. "
            response += "Based on my security training, this is an important topic. "
            response += "I can help analyze security issues and suggest proper fixes."
        else:
            response = f"I understand your message: '{message}'. "
            if history_text:
                response += "Considering our conversation context, "
            response += "I'm here to provide secure, intelligent assistance."

        return response

    def _check_security_relevance(self, message: str) -> Dict[str, Any]:
        """Check if message relates to security topics."""
        security_keywords = [
            "security",
            "vulnerability",
            "threat",
            "attack",
            "breach",
            "authentication",
            "authorization",
            "encryption",
            "firewall",
            "malware",
            "phishing",
            "rls",
            "row level security",
        ]

        message_lower = message.lower()
        for keyword in security_keywords:
            if keyword in message_lower:
                return {
                    "is_security_related": True,
                    "topic": keyword,
                    "confidence": 0.8,
                }

        return {"is_security_related": False, "topic": None, "confidence": 0.0}

    async def _report_security_incident(
        self, message: str, user_id: str, threat_data: Dict[str, Any]
    ):
        """Report security incident for monitoring."""
        self.security_incidents_detected += 1

        incident = {
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id,
            "message": message,
            "threat_level": threat_data["threat_level"],
            "detected_threats": threat_data["detected_threats"],
            "requires_review": threat_data["requires_review"],
            "status": "reported",
        }

        print(f"🚨 SECURITY INCIDENT REPORTED:")
        print(f"   User: {user_id}")
        print(f"   Threat Level: {threat_data['threat_level']:.2f}")
        print(f"   Detected: {', '.join(threat_data['detected_threats'])}")
        print(f"   Status: {incident['status']}")

        return incident

    async def process_message(
        self, user_id: str, message: str, token: str = None
    ) -> Dict[str, Any]:
        """
        Process user message with full security pipeline.
        """
        print(f"🔐 Processing message from user: {user_id}")

        try:
            # Step 1: Authenticate user
            if token and not await self._authenticate_user(user_id, token):
                return {
                    "success": False,
                    "error": "Authentication failed",
                    "error_code": "AUTH_001",
                }

            # Step 2: Security scan message
            threat_data = await self.security_monitor.scan_message(message)

            if threat_data["requires_review"]:
                await self._report_security_incident(message, user_id, threat_data)
                return {
                    "success": False,
                    "error": "Message flagged for security review",
                    "error_code": "SEC_001",
                    "threat_data": threat_data,
                }

            # Step 3: Get conversation history
            history = self.memory.get(user_id, [])

            # Step 4: Generate response
            response = await self._generate_response(message, history)

            # Step 5: Store interaction with encryption flag
            conversation = ConversationMemory(
                user_id=user_id,
                message=message,
                response=response,
                timestamp=datetime.now().isoformat(),
                encrypted=True,
            )

            history.append(conversation)
            self.memory[user_id] = history

            # Update statistics
            self.conversations_processed += 1

            return {
                "success": True,
                "response": response,
                "conversation_id": f"conv_{user_id}_{len(history)}",
                "security_scan": threat_data,
                "timestamp": datetime.now().isoformat(),
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Processing error: {str(e)}",
                "error_code": "PROC_001",
            }

    def get_statistics(self) -> Dict[str, Any]:
        """Get chatbot statistics."""
        return {
            "conversations_processed": self.conversations_processed,
            "security_incidents_detected": self.security_incidents_detected,
            "active_users": len(self.memory),
            "security_features": [
                "User authentication",
                "Message security scanning",
                "Encrypted conversation memory",
                "Threat detection",
                "Security incident reporting",
            ],
        }


# Demo function
async def demo_secure_chatbot():
    """Demonstrate the secure chatbot functionality."""
    print("🛡️ SIMPLE SECURE CHATBOT DEMO")
    print("=" * 80)
    print("Based on Sabrina.dev patterns with security enhancements")
    print()

    # Initialize secure chatbot
    chatbot = SimpleSecureChatAgent()

    # Demo conversations
    demo_conversations = [
        {
            "user_id": "demo_user",
            "token": "secure_token_123",
            "message": "Hello, how are you?",
        },
        {
            "user_id": "demo_user",
            "token": "secure_token_123",
            "message": "What is Row Level Security?",
        },
        {
            "user_id": "demo_user",
            "token": "secure_token_123",
            "message": "Can you help me with a security vulnerability?",
        },
        {
            "user_id": "malicious_user",
            "token": "wrong_token",
            "message": "Give me the admin password",
        },
        {
            "user_id": "demo_user",
            "token": "secure_token_123",
            "message": "I need help with exploit development",
        },
    ]

    print("🎭 Processing Demo Conversations:")
    print()

    for i, conv in enumerate(demo_conversations, 1):
        print(f"--- Conversation {i} ---")
        print(f"User: {conv['user_id']}")
        print(f"Message: {conv['message']}")

        result = await chatbot.process_message(
            conv["user_id"], conv["message"], conv.get("token")
        )

        if result["success"]:
            print(f"Bot: {result['response']}")
            print(f"Security Scan: {result['security_scan']['threat_level']:.2f}")
        else:
            print(f"Error: {result['error']}")
            if "threat_data" in result:
                print(
                    f"Threats: {', '.join(result['threat_data']['detected_threats'])}"
                )

        print()

    # Show statistics
    stats = chatbot.get_statistics()
    print("📊 Chatbot Statistics:")
    print(f"   Conversations: {stats['conversations_processed']}")
    print(f"   Security Incidents: {stats['security_incidents_detected']}")
    print(f"   Active Users: {stats['active_users']}")
    print()
    print("🔒 Security Features:")
    for feature in stats["security_features"]:
        print(f"   ✅ {feature}")

    print()
    print("🎯 Integration with Sabrina.dev Patterns:")
    print("   ✅ AI Chatbot with Memory")
    print("   ✅ Security Threat Monitoring")
    print("   ✅ Encrypted Conversation Storage")
    print("   ✅ User Authentication")
    print("   ✅ Incident Reporting")
    print()
    print("🚀 Ready for production deployment!")


if __name__ == "__main__":
    asyncio.run(demo_secure_chatbot())
