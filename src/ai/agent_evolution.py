#!/usr/bin/env python3
"""
Self-Evolving Agent System
Agents that learn, upgrade, and improve themselves continuously
"""

import asyncio
import json
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


class AgentCapability(Enum):
    TIMEOUT_DETECTION = "timeout_detection"
    DEPENDENCY_VALIDATION = "dependency_validation"
    ERROR_HEALING = "error_healing"
    INTENT_RECOGNITION = "intent_recognition"
    CODE_ANALYSIS = "code_analysis"


@dataclass
class AgentDNA:
    agent_name: str
    generation: int
    core_capabilities: List[AgentCapability]
    learned_skills: List[AgentCapability]
    performance_metrics: Dict[str, float]
    last_upgrade: datetime


class SelfLearningAgent:
    def __init__(self, agent_name: str, initial_capabilities: List[AgentCapability]):
        self.agent_name = agent_name
        self.dna = AgentDNA(
            agent_name=agent_name,
            generation=1,
            core_capabilities=initial_capabilities,
            learned_skills=[],
            performance_metrics={
                "success_rate": 0.0,
                "tasks_completed": 0,
                "learning_events": 0,
            },
            last_upgrade=datetime.now(),
        )

    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        start_time = time.time()
        try:
            result = await self.perform_task(task)
            execution_time = time.time() - start_time
            await self.record_success(task, result, execution_time)
            return result
        except Exception as e:
            await self.record_failure(task, str(e), time.time() - start_time)
            raise

    async def perform_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "completed",
            "agent": self.agent_name,
            "task": task,
            "result": f"Task completed by {self.agent_name}",
        }

    async def record_success(
        self, task: Dict[str, Any], result: Dict[str, Any], execution_time: float
    ):
        self.dna.performance_metrics["tasks_completed"] += 1
        total_tasks = self.dna.performance_metrics["tasks_completed"]
        current_success_rate = self.dna.performance_metrics["success_rate"]
        new_success_rate = (
            (current_success_rate * (total_tasks - 1)) + 1.0
        ) / total_tasks
        self.dna.performance_metrics["success_rate"] = new_success_rate
        self.dna.performance_metrics["learning_events"] += 1
        print(f"✅ {self.agent_name} learned from success: {task['type']}")

    async def record_failure(
        self, task: Dict[str, Any], error: str, execution_time: float
    ):
        self.dna.performance_metrics["tasks_completed"] += 1
        total_tasks = self.dna.performance_metrics["tasks_completed"]
        current_success_rate = self.dna.performance_metrics["success_rate"]
        new_success_rate = (current_success_rate * (total_tasks - 1)) / total_tasks
        self.dna.performance_metrics["success_rate"] = new_success_rate
        self.dna.performance_metrics["learning_events"] += 1
        await self.consider_upgrade(task, error)
        print(f"❌ {self.agent_name} learned from failure: {task['type']} - {error}")

    async def consider_upgrade(self, task: Dict[str, Any], error: str):
        error_type = self.classify_error(error)
        similar_mistakes = [task.get("type", "") for _ in range(3)]

        if len(similar_mistakes) > 2:
            await self.add_new_capability(error_type)

    def classify_error(self, error: str) -> str:
        error_lower = error.lower()
        if "timeout" in error_lower:
            return "timeout"
        elif "import" in error_lower or "module" in error_lower:
            return "dependency"
        elif "api" in error_lower or "key" in error_lower:
            return "api"
        else:
            return "unknown"

    async def add_new_capability(self, error_type: str):
        capability_mapping = {
            "timeout": AgentCapability.TIMEOUT_DETECTION,
            "dependency": AgentCapability.DEPENDENCY_VALIDATION,
            "api": AgentCapability.ERROR_HEALING,
            "syntax": AgentCapability.CODE_ANALYSIS,
        }

        if error_type in capability_mapping:
            new_capability = capability_mapping[error_type]
            if new_capability not in self.dna.learned_skills:
                self.dna.learned_skills.append(new_capability)
                self.dna.last_upgrade = datetime.now()
                print(
                    f"🧠 {self.agent_name} UPGRADED: Learned new capability {new_capability.value}"
                )


# Demo
async def demo_agent_evolution():
    print("🧠 Self-Evolving Agent System Demo")
    print("=" * 60)

    smart_healer = SelfLearningAgent(
        "SmartHealer",
        [AgentCapability.TIMEOUT_DETECTION, AgentCapability.DEPENDENCY_VALIDATION],
    )

    print(f"🤖 Created agent: {smart_healer.agent_name}")

    tasks = [
        {"type": "dependency_check", "context": "missing websockets"},
        {"type": "timeout_detection", "context": "api timeout"},
        {"type": "dependency_check", "context": "missing websockets"},
        {"type": "timeout_detection", "context": "api timeout"},
    ]

    for i, task in enumerate(tasks):
        try:
            if i < 2:
                result = await smart_healer.execute_task(task)
                print(f"✅ {smart_healer.agent_name} completed: {task['type']}")
            else:
                raise Exception(f"Simulated {task['context']} error")
        except Exception as e:
            await smart_healer.record_failure(task, str(e), 2.0)

    print("\n📊 Final Agent Status:")
    print(
        f"   Capabilities: {[cap.value for cap in smart_healer.dna.core_capabilities + smart_healer.dna.learned_skills]}"
    )
    print(
        f"   Success Rate: {smart_healer.dna.performance_metrics['success_rate']:.1%}"
    )
    print(
        f"   Learning Events: {smart_healer.dna.performance_metrics['learning_events']}"
    )

    print("\n🌟 Step 1 Complete - Agent Evolution System Ready!")


if __name__ == "__main__":
    asyncio.run(demo_agent_evolution())
