"""
AI Orchestrator Agent - The central coordinator with learning and memory
"""

import asyncio
import json
import sqlite3
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class ProjectMemory:
    """Memory structure for project tracking"""

    timestamp: str
    agent_name: str
    action: str
    details: Dict[str, Any]
    outcome: str
    context: str
    priority: str


@dataclass
class UserInteraction:
    """User interaction tracking"""

    timestamp: str
    user_message: str
    agent_response: str
    context: str
    satisfaction: Optional[int] = None  # 1-5 rating
    follow_up_needed: bool = False


class AIOrchestratorAgent:
    """
    AI Orchestrator - Central coordinator with learning, memory, and project tracking
    Keeps user updated on project status and coordinates all agents
    """

    def __init__(self, project_root: Path):
        self.name = "AI Orchestrator"
        self.role = "orchestrator"
        self.capabilities = [
            "project_coordination",
            "memory_management",
            "learning",
            "status_tracking",
            "user_communication",
            "agent_coordination",
            "knowledge_retention",
            "context_awareness",
            "progress_monitoring",
        ]

        self.project_root = project_root
        self.db_path = project_root / "data" / "orchestrator_memory.db"
        self.db_path.parent.mkdir(exist_ok=True)

        # Initialize database
        self._init_database()

        # Learning and context
        self.current_context = {}
        self.project_state = {}
        self.user_preferences = {}
        self.active_conversations = {}

        # Load existing knowledge
        self._load_knowledge()

        # AI client for responses
        try:
            from src.ai.simple_groq_client import GroqAPIClient

            self.client = GroqAPIClient()
        except ImportError:
            self.client = None

    def _init_database(self):
        """Initialize SQLite database for memory and learning"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Project memory table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS project_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                agent_name TEXT NOT NULL,
                action TEXT NOT NULL,
                details TEXT,
                outcome TEXT,
                context TEXT,
                priority TEXT
            )
        """
        )

        # User interactions table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS user_interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                user_message TEXT NOT NULL,
                agent_response TEXT NOT NULL,
                context TEXT,
                satisfaction INTEGER,
                follow_up_needed BOOLEAN
            )
        """
        )

        # Learning patterns table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS learning_patterns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pattern_type TEXT NOT NULL,
                pattern_data TEXT NOT NULL,
                confidence_score REAL,
                usage_count INTEGER DEFAULT 1,
                last_used TEXT,
                created_at TEXT NOT NULL
            )
        """
        )

        # Project status table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS project_status (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                component TEXT NOT NULL,
                status TEXT NOT NULL,
                last_updated TEXT NOT NULL,
                details TEXT,
                next_actions TEXT
            )
        """
        )

        conn.commit()
        conn.close()

    def _load_knowledge(self):
        """Load existing knowledge from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Load project status
        cursor.execute(
            "SELECT component, status, details, next_actions FROM project_status"
        )
        for row in cursor.fetchall():
            self.project_state[row[0]] = {
                "status": row[1],
                "details": json.loads(row[2]) if row[2] else {},
                "next_actions": json.loads(row[3]) if row[3] else [],
            }

        conn.close()

    def remember_project_event(
        self,
        agent_name: str,
        action: str,
        details: Dict[str, Any],
        outcome: str,
        context: str = "",
        priority: str = "normal",
    ):
        """Store project events in memory"""
        memory = ProjectMemory(
            timestamp=datetime.now().isoformat(),
            agent_name=agent_name,
            action=action,
            details=details,
            outcome=outcome,
            context=context,
            priority=priority,
        )

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO project_memory
            (timestamp, agent_name, action, details, outcome, context, priority)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
            (
                memory.timestamp,
                memory.agent_name,
                memory.action,
                json.dumps(memory.details),
                memory.outcome,
                memory.context,
                memory.priority,
            ),
        )

        conn.commit()
        conn.close()

    def remember_user_interaction(
        self,
        user_message: str,
        agent_response: str,
        context: str = "",
        satisfaction: Optional[int] = None,
    ):
        """Store user interactions for learning"""
        interaction = UserInteraction(
            timestamp=datetime.now().isoformat(),
            user_message=user_message,
            agent_response=agent_response,
            context=context,
            satisfaction=satisfaction,
        )

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO user_interactions
            (timestamp, user_message, agent_response, context, satisfaction, follow_up_needed)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            (
                interaction.timestamp,
                interaction.user_message,
                interaction.agent_response,
                interaction.context,
                interaction.satisfaction,
                interaction.follow_up_needed,
            ),
        )

        conn.commit()
        conn.close()

    def update_project_status(
        self,
        component: str,
        status: str,
        details: Dict[str, Any],
        next_actions: List[str] = None,
    ):
        """Update project status tracking"""
        self.project_state[component] = {
            "status": status,
            "details": details,
            "next_actions": next_actions or [],
            "last_updated": datetime.now().isoformat(),
        }

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT OR REPLACE INTO project_status
            (component, status, last_updated, details, next_actions)
            VALUES (?, ?, ?, ?, ?)
        """,
            (
                component,
                status,
                datetime.now().isoformat(),
                json.dumps(details),
                json.dumps(next_actions or []),
            ),
        )

        conn.commit()
        conn.close()

    def get_project_summary(self, hours: int = 24) -> Dict[str, Any]:
        """Get comprehensive project summary"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Recent activity
        since_time = (datetime.now() - timedelta(hours=hours)).isoformat()
        cursor.execute(
            """
            SELECT agent_name, action, outcome, COUNT(*) as count
            FROM project_memory
            WHERE timestamp > ?
            GROUP BY agent_name, action, outcome
            ORDER BY count DESC
        """,
            (since_time,),
        )

        recent_activity = cursor.fetchall()

        # Current status
        cursor.execute("SELECT component, status, details FROM project_status")
        current_status = cursor.fetchall()

        # Learning insights
        cursor.execute(
            """
            SELECT pattern_type, pattern_data, confidence_score, usage_count
            FROM learning_patterns
            ORDER BY usage_count DESC, confidence_score DESC
            LIMIT 10
        """
        )

        patterns = cursor.fetchall()

        conn.close()

        return {
            "summary_period": f"Last {hours} hours",
            "recent_activity": [
                {"agent": row[0], "action": row[1], "outcome": row[2], "count": row[3]}
                for row in recent_activity
            ],
            "current_status": {
                row[0]: {
                    "status": row[1],
                    "details": json.loads(row[2]) if row[2] else {},
                }
                for row in current_status
            },
            "learning_patterns": [
                {
                    "type": row[0],
                    "pattern": json.loads(row[1]) if row[1] else {},
                    "confidence": row[2],
                    "usage": row[3],
                }
                for row in patterns
            ],
            "total_agents": len(self.project_state),
            "last_updated": datetime.now().isoformat(),
        }

    async def chat_with_user(
        self, user_message: str, context: str = ""
    ) -> Dict[str, Any]:
        """Direct chat interface with user"""

        # Get recent context
        recent_summary = self.get_project_summary(1)  # Last hour

        # Build context for AI
        system_prompt = f"""
        You are the AI Orchestrator, the central coordinator of the AQUAL development system.

        Your role is to:
        1. Keep the user updated on project status
        2. Coordinate between all AI agents
        3. Learn from interactions and improve
        4. Provide intelligent project insights
        5. Maintain context of ongoing work

        Current Project Status:
        {json.dumps(recent_summary['current_status'], indent=2)}

        Recent Activity (Last Hour):
        {json.dumps(recent_summary['recent_activity'], indent=2)}

        Available Agents: 11 specialized agents plus dynamic agents
        - AI Architect, Frontend/Backend Developers, QA Tester, Security, DevOps
        - Code Healer, Business Analyst, Performance Optimizer
        - Terminal Operator, IDE Integrator, plus any dynamically generated agents

        Always provide:
        1. Direct answer to user question
        2. Relevant project updates
        3. Next steps or recommendations
        4. Offer to coordinate with specific agents if needed
        """

        try:
            if self.client:
                response = self.client.get_text_response(
                    system_prompt=system_prompt,
                    user_prompt=f"User message: {user_message}\nContext: {context}",
                )
            else:
                response = "AI client not available. Please check configuration."

            # Remember this interaction
            self.remember_user_interaction(user_message, response, context)

            return {
                "success": True,
                "response": response,
                "agent": self.name,
                "context": context,
                "timestamp": datetime.now().isoformat(),
                "project_summary": recent_summary,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat(),
            }

    def learn_from_pattern(
        self, pattern_type: str, pattern_data: Dict[str, Any], confidence: float = 0.5
    ):
        """Learn from successful patterns"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Check if pattern exists
        cursor.execute(
            """
            SELECT id, usage_count FROM learning_patterns
            WHERE pattern_type = ? AND pattern_data = ?
        """,
            (pattern_type, json.dumps(pattern_data)),
        )

        existing = cursor.fetchone()

        if existing:
            # Update existing pattern
            cursor.execute(
                """
                UPDATE learning_patterns
                SET usage_count = usage_count + 1,
                    confidence_score = ?,
                    last_used = ?
                WHERE id = ?
            """,
                (min(confidence + 0.1, 1.0), datetime.now().isoformat(), existing[0]),
            )
        else:
            # Create new pattern
            cursor.execute(
                """
                INSERT INTO learning_patterns
                (pattern_type, pattern_data, confidence_score, usage_count, created_at, last_used)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
                (
                    pattern_type,
                    json.dumps(pattern_data),
                    confidence,
                    1,
                    datetime.now().isoformat(),
                    datetime.now().isoformat(),
                ),
            )

        conn.commit()
        conn.close()

    def coordinate_agents(self, task: str, agents_needed: List[str]) -> Dict[str, Any]:
        """Coordinate multiple agents for complex tasks"""

        coordination_record = {
            "task": task,
            "agents_needed": agents_needed,
            "timestamp": datetime.now().isoformat(),
            "status": "coordinating",
        }

        # Remember coordination attempt
        self.remember_project_event(
            agent_name=self.name,
            action="coordinate_agents",
            details=coordination_record,
            outcome="initiated",
            context=f"Coordinating {len(agents_needed)} agents for: {task}",
            priority="high",
        )

        return {
            "success": True,
            "coordination_id": f"coord_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "task": task,
            "agents_assigned": agents_needed,
            "status": "agents_notified",
            "next_step": "Monitor agent responses",
        }

    def get_memory_insights(self) -> Dict[str, Any]:
        """Get insights from accumulated memory"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Total interactions
        cursor.execute("SELECT COUNT(*) FROM user_interactions")
        total_interactions = cursor.fetchone()[0]

        # Agent activity
        cursor.execute(
            """
            SELECT agent_name, COUNT(*) as count
            FROM project_memory
            GROUP BY agent_name
            ORDER BY count DESC
        """
        )
        agent_activity = cursor.fetchall()

        # Success patterns
        cursor.execute(
            """
            SELECT action, COUNT(*) as count
            FROM project_memory
            WHERE outcome = 'success'
            GROUP BY action
            ORDER BY count DESC
        """
        )
        success_patterns = cursor.fetchall()

        conn.close()

        return {
            "total_user_interactions": total_interactions,
            "agent_activity": [
                {"agent": row[0], "actions": row[1]} for row in agent_activity
            ],
            "success_patterns": [
                {"action": row[0], "count": row[1]} for row in success_patterns
            ],
            "memory_size": self.db_path.stat().st_size if self.db_path.exists() else 0,
            "learning_patterns_count": len(
                self.get_project_summary()["learning_patterns"]
            ),
        }


# Global orchestrator instance
orchestrator_instance = None


def get_orchestrator(project_root: Path) -> AIOrchestratorAgent:
    """Get or create the global orchestrator instance"""
    global orchestrator_instance
    if orchestrator_instance is None:
        orchestrator_instance = AIOrchestratorAgent(project_root)
    return orchestrator_instance
