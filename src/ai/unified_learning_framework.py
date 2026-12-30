#!/usr/bin/env python3
"""
Unified Learning Framework
Integrates skill learning, sandbox learning, and time achievement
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


class LearningType(Enum):
    SKILL_ACQUISITION = "skill_acquisition"
    SANDBOX_EXPERIMENT = "sandbox_experiment"
    TIME_ACHIEVEMENT = "time_achievement"


class SkillLevel(Enum):
    NOVICE = "novice"
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    MASTER = "master"


@dataclass
class Skill:
    name: str
    category: str
    current_level: SkillLevel
    proficiency: float
    practice_time_hours: float
    success_count: int
    failure_count: int
    acquisition_date: datetime


@dataclass
class LearningEvent:
    timestamp: datetime
    agent_name: str
    learning_type: LearningType
    skill_name: str
    context: Dict[str, Any]
    outcome: str
    insights: List[str]


class UnifiedLearningFramework:
    def __init__(self):
        self.agent_skills = {}
        self.learning_history = []
        self.skill_timelines = {
            "dependency_healing": {
                SkillLevel.NOVICE: {"hours": 0, "success_rate": 0.0},
                SkillLevel.BEGINNER: {"hours": 10, "success_rate": 0.7},
                SkillLevel.INTERMEDIATE: {"hours": 25, "success_rate": 0.8},
                SkillLevel.ADVANCED: {"hours": 50, "success_rate": 0.9},
                SkillLevel.MASTER: {"hours": 100, "success_rate": 0.95},
            }
        }

    async def register_agent(self, agent_name: str, initial_skills: List[str]):
        if agent_name not in self.agent_skills:
            self.agent_skills[agent_name] = {}

        for skill_name in initial_skills:
            if skill_name not in self.agent_skills[agent_name]:
                skill = Skill(
                    name=skill_name,
                    category=self.determine_skill_category(skill_name),
                    current_level=SkillLevel.NOVICE,
                    proficiency=0.1,
                    practice_time_hours=0.0,
                    success_count=0,
                    failure_count=0,
                    acquisition_date=datetime.now(),
                )
                self.agent_skills[agent_name][skill_name] = skill
                print(f"🎯 {agent_name} registered with skill: {skill_name}")

    def determine_skill_category(self, skill_name: str) -> str:
        skill_lower = skill_name.lower()
        if "healing" in skill_lower:
            return "healing"
        elif "intent" in skill_lower:
            return "communication"
        elif "code" in skill_lower:
            return "technical"
        else:
            return "general"

    async def process_learning_event(self, event: LearningEvent):
        self.learning_history.append(event)

        if event.agent_name in self.agent_skills:
            await self.update_agent_skills(event)
            await self.check_skill_advancement(event.agent_name, event.skill_name)

        print(
            f"🧠 Processed learning event: {event.learning_type.value} for {event.agent_name}"
        )

    async def update_agent_skills(self, event: LearningEvent):
        agent_skills = self.agent_skills[event.agent_name]

        if event.skill_name not in agent_skills:
            await self.acquire_new_skill(event.agent_name, event.skill_name, event)
        else:
            skill = agent_skills[event.skill_name]
            practice_duration = event.context.get("duration_minutes", 0) / 60.0
            skill.practice_time_hours += practice_duration

            if event.outcome == "success":
                skill.success_count += 1
            elif event.outcome == "failure":
                skill.failure_count += 1

            skill.proficiency = self.calculate_proficiency(skill)

    async def acquire_new_skill(
        self, agent_name: str, skill_name: str, event: LearningEvent
    ):
        skill = Skill(
            name=skill_name,
            category=self.determine_skill_category(skill_name),
            current_level=SkillLevel.NOVICE,
            proficiency=0.1,
            practice_time_hours=0.0,
            success_count=0,
            failure_count=0,
            acquisition_date=event.timestamp,
        )

        self.agent_skills[agent_name][skill_name] = skill
        print(f"🎯 {agent_name} ACQUIRED NEW SKILL: {skill_name}")

    def calculate_proficiency(self, skill: Skill) -> float:
        success_rate = skill.success_count / max(
            skill.success_count + skill.failure_count, 1
        )
        time_score = min(skill.practice_time_hours / 200, 1.0)
        experience_score = min((skill.success_count + skill.failure_count) / 1000, 1.0)

        return (success_rate * 0.4) + (time_score * 0.3) + (experience_score * 0.3)

    async def check_skill_advancement(self, agent_name: str, skill_name: str):
        if (
            agent_name not in self.agent_skills
            or skill_name not in self.agent_skills[agent_name]
        ):
            return

        skill = self.agent_skills[agent_name][skill_name]

        if skill_name not in self.skill_timelines:
            return

        timeline = self.skill_timelines[skill_name]

        for level, requirements in timeline.items():
            if (
                skill.practice_time_hours >= requirements["hours"]
                and skill.success_count
                / max(skill.success_count + skill.failure_count, 1)
                >= requirements["success_rate"]
                and skill.current_level.value < level.value
            ):

                old_level = skill.current_level
                skill.current_level = level
                print(
                    f"🌟 {agent_name} ADVANCED {skill_name}: {old_level.value} → {level.value}"
                )

    def get_agent_status(self, agent_name: str) -> Dict[str, Any]:
        if agent_name not in self.agent_skills:
            return {"error": f"Agent {agent_name} not found"}

        agent_skills = self.agent_skills[agent_name]

        status = {
            "agent_name": agent_name,
            "total_skills": len(agent_skills),
            "skill_levels": {},
            "overall_success_rate": sum(
                skill.success_count / max(skill.success_count + skill.failure_count, 1)
                for skill in agent_skills.values()
            )
            / max(len(agent_skills), 1),
            "learning_events": len(
                [e for e in self.learning_history if e.agent_name == agent_name]
            ),
        }

        for skill_name, skill in agent_skills.items():
            status["skill_levels"][skill_name] = {
                "level": skill.current_level.value,
                "proficiency": skill.proficiency,
                "practice_hours": skill.practice_time_hours,
                "success_rate": skill.success_count
                / max(skill.success_count + skill.failure_count, 1),
            }

        return status

    def get_system_overview(self) -> Dict[str, Any]:
        total_agents = len(self.agent_skills)
        total_skills = sum(len(skills) for skills in self.agent_skills.values())
        total_learning_events = len(self.learning_history)

        skill_levels = {}
        for agent_skills in self.agent_skills.values():
            for skill in agent_skills.values():
                level = skill.current_level.value
                skill_levels[level] = skill_levels.get(level, 0) + 1

        return {
            "system_metrics": {
                "total_agents": total_agents,
                "total_skills": total_skills,
                "total_learning_events": total_learning_events,
            },
            "skill_distribution": skill_levels,
        }


# Demo
async def demo_unified_learning():
    print("🧠 Unified Learning Framework Demo")
    print("=" * 60)

    framework = UnifiedLearningFramework()

    await framework.register_agent("SmartHealer", ["dependency_healing"])
    await framework.register_agent("DialogManager", ["intent_recognition"])

    print(f"🤖 Registered 2 agents with initial skills")

    # Simulate learning events
    learning_events = [
        LearningEvent(
            timestamp=datetime.now(),
            agent_name="SmartHealer",
            learning_type=LearningType.SKILL_ACQUISITION,
            skill_name="dependency_healing",
            context={"duration_minutes": 30},
            outcome="success",
            insights=["Learned new dependency pattern"],
        ),
        LearningEvent(
            timestamp=datetime.now(),
            agent_name="DialogManager",
            learning_type=LearningType.SKILL_ACQUISITION,
            skill_name="intent_recognition",
            context={"duration_minutes": 20},
            outcome="success",
            insights=["Improved intent recognition"],
        ),
    ]

    for event in learning_events:
        await framework.process_learning_event(event)

    print("\n📊 Agent Statuses:")
    for agent_name in framework.agent_skills:
        status = framework.get_agent_status(agent_name)
        print(f"\n🤖 {agent_name}:")
        print(f"   Skills: {status['total_skills']}")
        print(f"   Success Rate: {status['overall_success_rate']:.1%}")
        print(f"   Learning Events: {status['learning_events']}")

    print("\n🌟 Unified Learning Framework Demo Complete!")


if __name__ == "__main__":
    asyncio.run(demo_unified_learning())
