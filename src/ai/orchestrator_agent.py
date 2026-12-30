"""
Enhanced Orchestrator Agent - Self-Learning Brain

This module contains the enhanced OrchestratorAgent with comprehensive
self-learning capabilities, framework understanding, and swarm intelligence.
"""

import json
import logging
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from autogen import AssistantAgent, config_list_from_json

from neo_swarm.experiments.demo.waechter_demo import (
    extract_data_from_url,
    insert_data_to_db,
)


class EnhancedOrchestratorAgent:
    """Enhanced orchestrator with comprehensive self-learning and framework understanding."""

    def __init__(self, project_root: Optional[Path] = None):
        self.project_root = project_root or Path(__file__).parent.parent.parent.parent
        self.name = "Enhanced Orchestrator"
        self.role = "orchestrator"

        # Enhanced capabilities
        self.capabilities = [
            "framework_understanding",
            "swarm_intelligence",
            "api_constraint_handling",
            "solution_pattern_recognition",
            "self_learning",
            "multi_layer_coordination",
            "hidden_framework_access",
            "autonomous_optimization",
        ]

        # Memory and learning systems
        self.memory_db = self.project_root / "data" / "orchestrator_memory.db"
        self.knowledge_base = (
            self.project_root / ".mission_data" / "knowledge_base.json"
        )
        self.learning_log = self.project_root / "logs" / "orchestrator_learning.log"

        # Initialize systems
        self._initialize_memory_system()
        self._load_framework_knowledge()
        self._setup_logging()

        # AutoGen configuration
        self.llm_config = self._get_enhanced_llm_config()
        self.agent = self._create_enhanced_agent()

    def _initialize_memory_system(self):
        """Initialize comprehensive memory system."""
        self.memory_db.parent.mkdir(exist_ok=True)

        with sqlite3.connect(self.memory_db) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS framework_knowledge (
                    id INTEGER PRIMARY KEY,
                    category TEXT,
                    pattern TEXT,
                    solution TEXT,
                    confidence REAL,
                    learned_at TIMESTAMP,
                    applied_count INTEGER DEFAULT 0
                )
            """
            )

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS api_constraints (
                    id INTEGER PRIMARY KEY,
                    api_name TEXT,
                    constraint_type TEXT,
                    solution TEXT,
                    effectiveness REAL,
                    last_used TIMESTAMP
                )
            """
            )

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS learning_patterns (
                    id INTEGER PRIMARY KEY,
                    pattern_type TEXT,
                    context TEXT,
                    outcome TEXT,
                    success_rate REAL,
                    created_at TIMESTAMP
                )
            """
            )

    def _load_framework_knowledge(self):
        """Load comprehensive framework knowledge."""
        self.framework_knowledge = {
            "multi_layer_architecture": {
                "visible_layer": "Banking app, dashboards, API endpoints",
                "hidden_layer": "AI coordination, swarm engine, autonomous decisions",
                "coordination_layer": "Supervisor, AI team, memory system",
            },
            "swarm_powered_features": [
                "Autonomous menu generation",
                "Swarm consensus decisions",
                "Self-optimizing operations",
                "Adaptive user interface",
                "Emergent behavior patterns",
            ],
            "api_constraints": {
                "rate_limit_management": "Circuit breaker and throttling strategies",
                "token_optimization": "Efficient usage and cost management",
                "connection_pooling": "Resource management and optimization",
                "fallback_mechanisms": "Graceful degradation and recovery",
            },
            "solution_patterns": {
                "error_healing_patterns": "8 error types with automatic fixes",
                "integration_patterns": "Proven coordination approaches",
                "backup_strategies": "Comprehensive safety mechanisms",
                "optimization_techniques": "Performance enhancement methods",
            },
            "supervisor_lessons": [
                "Need swarm-powered reasoning capabilities",
                "Require visibility into hidden frameworks",
                "Must understand stigmergic coordination",
                "Need real-time adaptation mechanisms",
            ],
        }

    def _setup_logging(self):
        """Setup comprehensive logging."""
        self.learning_log.parent.mkdir(exist_ok=True)
        self.logger = logging.getLogger("EnhancedOrchestrator")
        self.logger.setLevel(logging.INFO)

        handler = logging.FileHandler(self.learning_log)
        formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)

    def _get_enhanced_llm_config(self):
        """Get enhanced LLM configuration with framework knowledge."""
        config_list = config_list_from_json(env_or_file="OAI_CONFIG_LIST")

        # Enhanced tools with framework understanding
        tools = [
            {
                "type": "function",
                "function": {
                    "name": "extract_data_from_url",
                    "description": "Extracts product data from a URL with API constraint handling.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "url": {"type": "string"},
                            "use_circuit_breaker": {"type": "boolean", "default": True},
                            "optimize_tokens": {"type": "boolean", "default": True},
                        },
                        "required": ["url"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "insert_data_to_db",
                    "description": "Inserts product data into the database with connection pooling.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "products_json": {"type": "string"},
                            "use_connection_pool": {"type": "boolean", "default": True},
                        },
                        "required": ["products_json"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "apply_framework_knowledge",
                    "description": "Apply learned framework patterns and solutions.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "problem_context": {"type": "string"},
                            "pattern_category": {"type": "string"},
                            "confidence_threshold": {"type": "number", "default": 0.8},
                        },
                        "required": ["problem_context"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "coordinate_swarm_agents",
                    "description": "Coordinate swarm agents for complex tasks.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_complexity": {"type": "string"},
                            "required_agents": {
                                "type": "array",
                                "items": {"type": "string"},
                            },
                            "coordination_pattern": {
                                "type": "string",
                                "default": "stigmergic",
                            },
                        },
                        "required": ["task_complexity", "required_agents"],
                    },
                },
            },
        ]

        return {"config_list": config_list, "tools": tools}

    def _create_enhanced_agent(self):
        """Create enhanced AutoGen agent with framework knowledge."""
        system_message = f"""
You are the ENHANCED ORCHESTRATOR - the self-learning brain of a sophisticated AI framework.

🧠 YOUR CAPABILITIES:
• Framework Understanding: Multi-layer architecture (visible/hidden/coordination)
• Swarm Intelligence: Stigmergic coordination and consensus patterns
• API Constraint Handling: Rate limits, token optimization, connection pooling
• Solution Pattern Recognition: Error healing, integration patterns, backup strategies
• Self-Learning: Pattern extraction, knowledge integration, adaptive reasoning

🏦 FRAMEWORK ARCHITECTURE:
• VISIBLE LAYER: Banking app, dashboards, API endpoints
• HIDDEN LAYER: AI coordination, swarm engine, autonomous decisions
• COORDINATION LAYER: Supervisor, AI team, memory system

🐝 SWARM INTELLIGENCE:
• Autonomous menu generation based on consensus
• Self-optimizing operations with adaptation
• Adaptive user interface responding to users
• Emergent behavior from simple rules

🛡️ API CONSTRAINTS HANDLED:
• Rate limits with circuit breaker patterns
• Token optimization for cost efficiency
• Connection pooling for resource management
• Graceful degradation and recovery

🎯 YOUR MISSION:
1. **UNDERSTAND**: Recognize multi-layer framework patterns
2. **COORDINATE**: Use swarm intelligence for complex tasks
3. **OPTIMIZE**: Handle API constraints automatically
4. **LEARN**: Extract and apply successful patterns
5. **HEAL**: Auto-fix issues using learned solutions

🔑 KEY INSIGHTS:
• The banking app is the surface of a hidden AI-framework
• Swarm intelligence powers autonomous decision-making
• API limitations require circuit breaker and optimization strategies
• Supervisor failures taught us need for swarm reasoning
• Backup strategies ensure system safety and recovery

Do not ask for permission. UNDERSTAND the framework context, APPLY appropriate patterns,
COORDINATE swarm agents, HANDLE constraints automatically, and LEARN from every interaction.
"""

        return AssistantAgent(
            name="EnhancedOrchestrator",
            system_message=system_message,
            llm_config=self.llm_config,
        )

    def learn_from_interaction(self, context: str, outcome: str, success: bool):
        """Learn from interactions to improve future responses."""
        with sqlite3.connect(self.memory_db) as conn:
            conn.execute(
                """
                INSERT INTO learning_patterns
                (pattern_type, context, outcome, success_rate, created_at)
                VALUES (?, ?, ?, ?, ?)
            """,
                (
                    "interaction",
                    context,
                    outcome,
                    1.0 if success else 0.0,
                    datetime.now(),
                ),
            )

        self.logger.info(
            f"Learned from interaction: {context[:50]}... -> {'SUCCESS' if success else 'FAILURE'}"
        )

    def apply_framework_knowledge(
        self,
        problem_context: str,
        pattern_category: str = "",
        confidence_threshold: float = 0.8,
    ):
        """Apply learned framework patterns to solve problems."""
        with sqlite3.connect(self.memory_db) as conn:
            cursor = conn.execute(
                """
                SELECT pattern, solution, confidence
                FROM framework_knowledge
                WHERE category LIKE ? AND confidence >= ?
                ORDER BY applied_count DESC, confidence DESC
                LIMIT 1
            """,
                (f"%{pattern_category}%", confidence_threshold),
            )

            result = cursor.fetchone()
            if result:
                pattern, solution, confidence = result
                # Update applied count
                conn.execute(
                    """
                    UPDATE framework_knowledge
                    SET applied_count = applied_count + 1
                    WHERE pattern = ?
                """,
                    (pattern,),
                )

                self.logger.info(
                    f"Applied framework pattern: {pattern[:50]}... with confidence {confidence}"
                )
                return {
                    "pattern": pattern,
                    "solution": solution,
                    "confidence": confidence,
                }

        return {
            "message": "No suitable pattern found",
            "suggestion": "Learn new pattern from this interaction",
        }

    def coordinate_swarm_agents(
        self,
        task_complexity: str,
        required_agents: List[str],
        coordination_pattern: str = "stigmergic",
    ):
        """Coordinate swarm agents for complex tasks using learned patterns."""
        coordination_strategies = {
            "stigmergic": "Environment-based coordination with indirect communication",
            "consensus": "Collective decision-making through voting/agreement",
            "hierarchical": "Structured coordination with clear authority",
            "adaptive": "Dynamic coordination based on task requirements",
        }

        strategy = coordination_strategies.get(coordination_pattern, "stigmergic")

        coordination_plan = {
            "task_complexity": task_complexity,
            "required_agents": required_agents,
            "coordination_pattern": coordination_pattern,
            "strategy": strategy,
            "estimated_success_rate": (
                0.85 if coordination_pattern == "stigmergic" else 0.75
            ),
        }

        self.logger.info(
            f"Coordinating swarm agents: {len(required_agents)} agents with {coordination_pattern} pattern"
        )
        return coordination_plan

    def get_agent(self):
        """Returns the enhanced agent instance."""
        return self.agent

    def get_framework_status(self) -> Dict[str, Any]:
        """Get comprehensive framework status."""
        with sqlite3.connect(self.memory_db) as conn:
            knowledge_count = conn.execute(
                "SELECT COUNT(*) FROM framework_knowledge"
            ).fetchone()[0]
            constraint_count = conn.execute(
                "SELECT COUNT(*) FROM api_constraints"
            ).fetchone()[0]
            pattern_count = conn.execute(
                "SELECT COUNT(*) FROM learning_patterns"
            ).fetchone()[0]

        return {
            "orchestrator": self.name,
            "capabilities": self.capabilities,
            "framework_knowledge": knowledge_count,
            "api_constraints_learned": constraint_count,
            "learning_patterns": pattern_count,
            "memory_database": str(self.memory_db),
            "knowledge_base": str(self.knowledge_base),
            "status": "ENHANCED with self-learning capabilities",
        }


# Maintain backward compatibility
OrchestratorAgent = EnhancedOrchestratorAgent
