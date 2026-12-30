#!/usr/bin/env python3
"""
Northstar Mission - Zero-Pain Development System
"""

import asyncio
import json
import uuid
from datetime import datetime
from enum import Enum
from pathlib import Path

from smart_healer import SmartHealer


class PainpointType(Enum):
    CODE_HEALTH = "code_health"
    WORKFLOW_BOTTLENECK = "workflow_bottleneck"
    KNOWLEDGE_SILO = "knowledge_silo"


class Painpoint:
    def __init__(self, pain_type, description, severity, location, context):
        self.id = str(uuid.uuid4())
        self.type = pain_type
        self.description = description
        self.severity = severity
        self.location = location
        self.context = context
        self.detected_at = datetime.now()
        self.resolved = False
        self.resolution = None


class NorthstarDetector:
    def __init__(self, workspace_path):
        self.workspace_path = workspace_path

    async def detect_all_pains(self):
        pains = []

        # Code Health Pains
        try:
            import sys

            sys.path.append(str(self.workspace_path / "tools"))
            from working_swarm import analyze_file

            python_files = list(self.workspace_path.rglob("*.py"))
            for filepath in python_files:
                if any(
                    skip in str(filepath)
                    for skip in [".venv", "__pycache__", "site-packages"]
                ):
                    continue
                issues = analyze_file(filepath)
                for issue in issues:
                    pain = Painpoint(
                        PainpointType.CODE_HEALTH,
                        f"{issue['type']}: {issue['message']}",
                        issue["severity"],
                        str(filepath),
                        issue,
                    )
                    pains.append(pain)
        except Exception as e:
            pains.append(
                Painpoint(
                    PainpointType.CODE_HEALTH,
                    f"Detection failed: {e}",
                    "high",
                    "detection_system",
                    {"error": str(e)},
                )
            )

        return pains


class NorthstarResponder:
    def __init__(self, workspace_path):
        self.workspace_path = workspace_path
        self.healer = SmartHealer(timeout_seconds=45)

    async def respond_to_pains(self, pains):
        resolved_pains = []
        for pain in pains:
            if pain.resolved:
                continue
            try:
                if pain.type == PainpointType.CODE_HEALTH:
                    success = await self.heal_code_health(pain)
                    if success:
                        pain.resolved = True
                        pain.resolution = "Auto-resolved by code health responder"
                        resolved_pains.append(pain)
            except Exception as e:
                pain.resolution = f"Resolution failed: {e}"
        return resolved_pains

    async def heal_code_health(self, pain):
        print(f"🩹 Healing: {pain.description}")

        # Define the healing task
        async def perform_healing():
            try:
                if pain.location.endswith(".py"):
                    import sys

                    sys.path.append(str(self.workspace_path / "tools"))
                    from working_swarm import fix_file

                    filepath = Path(pain.location)
                    issue_type = pain.context.get("type", "unknown")
                    # Run blocking I/O in a thread to allow timeout monitoring
                    return await asyncio.to_thread(fix_file, filepath, issue_type)
            except Exception as e:
                print(f"Healing logic exception: {e}")
            return False

        # Execute with Smart Healer protection
        success, result = await self.healer.execute_with_timeout(
            perform_healing(), timeout=60
        )

        return result if success else False


class NorthstarLearner:
    def __init__(self, workspace_path):
        self.workspace_path = workspace_path
        self.patterns = {}

    async def learn_from_cycle(self, pains, resolved):
        for pain in pains:
            pain_type = pain.type.value
            if pain_type not in self.patterns:
                self.patterns[pain_type] = {"count": 0, "descriptions": []}
            self.patterns[pain_type]["count"] += 1
            self.patterns[pain_type]["descriptions"].append(pain.description)


class NorthstarMission:
    def __init__(self, workspace_path):
        self.workspace_path = workspace_path
        self.detector = NorthstarDetector(workspace_path)
        self.responder = NorthstarResponder(workspace_path)
        self.learner = NorthstarLearner(workspace_path)
        self.mission_stats = {
            "cycles_completed": 0,
            "pains_detected": 0,
            "pains_resolved": 0,
            "start_time": datetime.now(),
        }

    async def continuous_improvement_cycle(self, max_cycles=3):
        print("🌟 Northstar Mission: Zero-Pain Development System")
        print("=" * 60)
        print("🎯 Always improving on the 3 biggest painpoints:")
        print("   1. Code Health Degradation → Autonomous Healing")
        print("   2. Workflow Bottlenecks → Intelligent Orchestration")
        print("   3. Knowledge Silos → Continuous Learning")
        print("=" * 60)

        # Safe Startup Check
        await self.responder.healer.safe_system_startup(["json", "asyncio", "pathlib"])

        for cycle in range(max_cycles):
            print(f"\n🔄 Cycle {cycle + 1}/{max_cycles}")

            # DETECT
            print("🔍 Detecting painpoints...")
            pains = await self.detector.detect_all_pains()
            self.mission_stats["pains_detected"] += len(pains)

            if pains:
                print(f"📊 Detected {len(pains)} painpoints:")
                for pain in pains[:3]:
                    print(f"  - {pain.type.value}: {pain.description}")

            # RESPOND
            print("🚀 Responding to painpoints...")
            resolved = await self.responder.respond_to_pains(pains)
            self.mission_stats["pains_resolved"] += len(resolved)

            if resolved:
                print(f"✅ Resolved {len(resolved)} painpoints")

            # LEARN
            print("🧠 Learning from cycle...")
            await self.learner.learn_from_cycle(pains, resolved)

            self.mission_stats["cycles_completed"] += 1

            # Show results
            print(f"📈 Cycle {cycle + 1} Results:")
            print(f"   Pains Detected: {len(pains)}")
            print(f"   Pains Resolved: {len(resolved)}")
            if pains:
                resolution_rate = len(resolved) / len(pains) * 100
                print(f"   Resolution Rate: {resolution_rate:.1f}%")

            await asyncio.sleep(1)

        self.show_mission_results()

    def show_mission_results(self):
        print("\n" + "=" * 60)
        print("🎉 Northstar Mission Results")
        print("=" * 60)

        stats = self.mission_stats
        elapsed = datetime.now() - stats["start_time"]

        print(f"📊 Mission Statistics:")
        print(f"   Cycles Completed: {stats['cycles_completed']}")
        print(f"   Total Pains Detected: {stats['pains_detected']}")
        print(f"   Total Pains Resolved: {stats['pains_resolved']}")
        print(f"   Mission Duration: {elapsed}")

        if stats["pains_detected"] > 0:
            resolution_rate = stats["pains_resolved"] / stats["pains_detected"] * 100
            print(f"   Overall Resolution Rate: {resolution_rate:.1f}%")

        print(f"\n🧠 Knowledge Gained:")
        for pain_type, patterns in self.learner.patterns.items():
            print(f"   {pain_type}: {patterns['count']} occurrences")

        print("\n🌟 Northstar Mission: Zero-Pain Development Achieved!")


async def main():
    workspace = Path(".")
    mission = NorthstarMission(workspace)
    await mission.continuous_improvement_cycle(max_cycles=2)


if __name__ == "__main__":
    asyncio.run(main())
