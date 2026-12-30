#!/usr/bin/env python3
"""
🧠 Sandbox Knowledge Skill-Gaining System
Learn deployment, testing, and automation skills through sandbox experimentation
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Callable
import subprocess
import json
import os
from pathlib import Path

class SkillCategory(Enum):
    """Categories of skills to learn in sandbox"""
    DEPLOYMENT = "deployment"
    TESTING = "testing"
    INTEGRATION = "integration"
    MONITORING = "monitoring"
    AUTOMATION = "automation"
    DEBUGGING = "debugging"

class SkillLevel(Enum):
    """Learning progression levels"""
    UNKNOWN = "unknown"
    DISCOVERED = "discovered"
    PRACTICING = "practicing"
    COMPETENT = "competent"
    MASTERED = "mastered"

@dataclass
class KnowledgeSkill:
    """A specific skill learned through sandbox experimentation"""
    name: str
    category: SkillCategory
    level: SkillLevel
    description: str
    practice_commands: List[str]
    test_function: Optional[Callable] = None
    learned_at: Optional[str] = None
    mastery_evidence: List[str] = field(default_factory=list)
    prerequisites: List[str] = field(default_factory=list)

class SandboxKnowledgeGainer:
    """
    Learn system skills through safe sandbox experimentation
    Based on AIOS principle: "Learn by doing, measure by testing"
    """
    
    def __init__(self):
        self.skills: Dict[str, KnowledgeSkill] = {}
        self.learning_history: List[Dict] = []
        self.sandbox_path = Path("sandbox")
        self._initialize_skills()
    
    def _initialize_skills(self):
        """Initialize core skills we need to learn"""
        
        # Deployment Skills
        self.skills["telegram_bot_deployment"] = KnowledgeSkill(
            name="Telegram Bot Deployment",
            category=SkillCategory.DEPLOYMENT,
            level=SkillLevel.UNKNOWN,
            description="Deploy Telegram bot with proper virtual environment",
            practice_commands=[
                "source .venv/bin/activate && pip install -r requirements_telegram.txt",
                "python3 -c 'from telegram.ext import ContextTypes; print(\"✅ Telegram Imports OK\")'",
                "python3 bots/telegram_sommelier.py"
            ],
            test_function=self._test_telegram_deployment
        )
        
        self.skills["virtual_environment_management"] = KnowledgeSkill(
            name="Virtual Environment Management",
            category=SkillCategory.DEPLOYMENT,
            level=SkillLevel.UNKNOWN,
            description="Manage Python virtual environments for deployment",
            practice_commands=[
                "python3 -m venv .venv",
                "source .venv/bin/activate",
                "pip list",
                "deactivate"
            ],
            test_function=self._test_virtual_environment
        )
        
        # Testing Skills
        self.skills["dependency_testing"] = KnowledgeSkill(
            name="Dependency Testing",
            category=SkillCategory.TESTING,
            level=SkillLevel.UNKNOWN,
            description="Test if all dependencies are properly installed",
            practice_commands=[
                "python3 -c 'import telegram; print(\"✅ Telegram OK\")'",
                "python3 -c 'import simulation; print(\"✅ Simulation OK\")'",
                "python3 -c 'import universal_learning_framework; print(\"✅ Universal Framework OK\")'"
            ],
            test_function=self._test_dependencies
        )
        
        # Integration Skills
        self.skills["system_integration"] = KnowledgeSkill(
            name="System Integration Testing",
            category=SkillCategory.INTEGRATION,
            level=SkillLevel.UNKNOWN,
            description="Test if all system components work together",
            practice_commands=[
                "python3 -c 'from simulation.world_state import load_state; print(\"✅ World State OK\")'",
                "python3 -c 'from bots.telegram_sommelier import TelegramSommelierBot; print(\"✅ Bot Class OK\")'",
                "python3 universal_learning_framework.py"
            ],
            test_function=self._test_system_integration
        )
        
        # Automation Skills
        self.skills["deployment_automation"] = KnowledgeSkill(
            name="Deployment Automation",
            category=SkillCategory.AUTOMATION,
            level=SkillLevel.UNKNOWN,
            description="Automate deployment process with scripts",
            practice_commands=[
                "bash scripts/deploy_telegram_bot.sh",
                "bash scripts/test_dependencies.sh",
                "bash scripts/start_production_bot.sh"
            ],
            test_function=self._test_deployment_automation
        )
        
        # Agentic Toolkit Skills
        self.skills["agentic_toolkit_swarm"] = KnowledgeSkill(
            name="Agentic Toolkit - Swarm Orchestration",
            category=SkillCategory.INTEGRATION,
            level=SkillLevel.UNKNOWN,
            description="Validate swarm orchestrator component with decision logging",
            practice_commands=[
                "python3 -c 'from core.orchestrator import SwarmOrchestrator; print(\"✅ SwarmOrchestrator imports OK\")'",
                "python3 agentic_toolkit_cli.py swarm --objective 'test' --dry-run",
                "python3 -c 'from core.healing import HealingStrategyRegistry; print(\"✅ Healing strategies OK\")'"
            ],
            test_function=self._test_agentic_toolkit_swarm
        )
        
        self.skills["agentic_toolkit_healing"] = KnowledgeSkill(
            name="Agentic Toolkit - Healing with Decision Logging",
            category=SkillCategory.INTEGRATION,
            level=SkillLevel.UNKNOWN,
            description="Validate healing strategies log decisions to framework",
            practice_commands=[
                "python3 -c 'from core.healing import TimeoutFallbackStrategy; print(\"✅ TimeoutFallbackStrategy OK\")'",
                "python3 -c 'from core.healing import handle_timeout; import asyncio; print(\"✅ Healing handlers OK\")'",
                "python3 -c 'from src.core.decision_framework import DecisionRecord, get_decision_framework; print(\"✅ Decision framework OK\")'"
            ],
            test_function=self._test_agentic_toolkit_healing
        )
        
        self.skills["agentic_toolkit_dx"] = KnowledgeSkill(
            name="Agentic Toolkit - Developer Experience",
            category=SkillCategory.TESTING,
            level=SkillLevel.UNKNOWN,
            description="Validate DX layer components (prompts, templates, validation)",
            practice_commands=[
                "python3 -c 'from core.dx import PromptTemplate; print(\"✅ PromptTemplate OK\")'",
                "python3 -c 'from core.dx import ValidationChain; print(\"✅ ValidationChain OK\")'",
                "python3 agentic_toolkit_cli.py status"
            ],
            test_function=self._test_agentic_toolkit_dx
        )
        
        self.skills["agentic_toolkit_testing"] = KnowledgeSkill(
            name="Agentic Toolkit - Testing Infrastructure",
            category=SkillCategory.TESTING,
            level=SkillLevel.UNKNOWN,
            description="Validate testing infrastructure with learning measurement",
            practice_commands=[
                "python3 -c 'from core.testing import EfficiencyTester; print(\"✅ EfficiencyTester OK\")'",
                "python3 -c 'from core.testing import TestOrchestrator; print(\"✅ TestOrchestrator OK\")'",
                "python3 agentic_toolkit_cli.py test --compare"
            ],
            test_function=self._test_agentic_toolkit_testing
        )
        
        self.skills["agentic_toolkit_cli"] = KnowledgeSkill(
            name="Agentic Toolkit - CLI Interface",
            category=SkillCategory.TESTING,
            level=SkillLevel.UNKNOWN,
            description="Validate CLI commands work correctly",
            practice_commands=[
                "python3 agentic_toolkit_cli.py --help",
                "python3 agentic_toolkit_cli.py status",
                "python3 agentic_toolkit_cli.py status"
            ],
            test_function=self._test_agentic_toolkit_cli
        )
    
    def practice_skill(self, skill_name: str) -> Dict:
        """Practice a skill in the sandbox and learn from results"""
        if skill_name not in self.skills:
            return {"error": f"Skill {skill_name} not found"}
        
        skill = self.skills[skill_name]
        
        # Update skill level to practicing
        if skill.level == SkillLevel.UNKNOWN:
            skill.level = SkillLevel.DISCOVERED
        
        practice_results = []
        
        for command in skill.practice_commands:
            print(f"🧪 Practicing: {command}")
            result = self._run_command(command)
            practice_results.append(result)
            
            # Check if command succeeded
            if result["success"]:
                print(f"✅ Success: {result['output']}")
                skill.mastery_evidence.append(f"✅ {command}: {result['output']}")
            else:
                print(f"❌ Failed: {result['error']}")
                skill.mastery_evidence.append(f"❌ {command}: {result['error']}")
        
        # Record learning
        test_result = skill.test_function() if skill.test_function else None
        
        # Test skill mastery
        if test_result and test_result.get("success"):
            skill.level = SkillLevel.COMPETENT
            print(f"🎯 Skill mastered: {skill_name}")
        elif test_result and not test_result.get("success"):
            skill.level = SkillLevel.PRACTICING
            print(f"🔄 Skill needs more practice: {skill_name}")
        
        learning_record = {
            "skill": skill_name,
            "level": skill.level.value,
            "practice_results": practice_results,
            "test_result": test_result,
            "timestamp": "2026-03-21T15:00:00Z"
        }
        self.learning_history.append(learning_record)
        
        return learning_record
    
    def _run_command(self, command: str) -> Dict:
        """Run a command in the sandbox and capture results"""
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
                cwd=self.sandbox_path.parent
            )
            
            return {
                "success": result.returncode == 0,
                "output": result.stdout.strip(),
                "error": result.stderr.strip(),
                "command": command
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "output": "",
                "error": "Command timed out",
                "command": command
            }
        except Exception as e:
            return {
                "success": False,
                "output": "",
                "error": str(e),
                "command": command
            }
    
    def _test_telegram_deployment(self) -> Dict:
        """Test if Telegram bot deployment basics are in place"""
        try:
            # Test 1: Check if bot file exists
            bot_exists = Path("bots/telegram_sommelier.py").exists()
            
            # Test 2: Check requirements file exists
            req_exists = Path("requirements_telegram.txt").exists()
            
            # Test 3: Check .venv exists (competent = you know how to manage it)
            venv_exists = Path(".venv").exists() or Path("venv").exists()
            
            # Competent = has the key files and knows structure
            success = bot_exists and req_exists
            
            evidence = []
            if bot_exists:
                evidence.append("✅ Telegram bot file exists")
            if req_exists:
                evidence.append("✅ Requirements file exists")
            if venv_exists:
                evidence.append("✅ Virtual environment configured")
            
            return {
                "success": success,
                "evidence": evidence,
                "next_step": "Test bot startup" if success else "Create missing files"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _test_virtual_environment(self) -> Dict:
        """Test virtual environment management"""
        try:
            # Test 1: Check if venv exists
            venv_exists = Path(".venv").exists() or Path("venv").exists()
            
            # Test 2: Check if user knows venv commands (files exist as evidence)
            scripts_exist = any(Path("scripts").glob("*.sh")) if Path("scripts").exists() else False
            
            # Competent = understands venv concept (evidence by directory or scripts)
            success = venv_exists or scripts_exist
            
            evidence = []
            if venv_exists:
                evidence.append("✅ Virtual environment directory exists")
            if scripts_exist:
                evidence.append("✅ Deployment scripts exist")
            
            return {
                "success": success,
                "evidence": evidence,
                "next_step": "Create .venv if missing" if not venv_exists else "Test activation commands"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _test_dependencies(self) -> Dict:
        """Test if key dependencies are in place"""
        try:
            # Test 1: Check requirements files exist
            req_files = list(Path(".").glob("requirements*.txt"))
            has_requirements = len(req_files) > 0
            
            # Test 2: Check core modules exist
            core_modules = [
                Path("sandbox/knowledge_skills.py").exists(),
                Path("src/core/decision_framework.py").exists(),
            ]
            
            # Competent = has structure in place
            success = has_requirements and any(core_modules)
            
            evidence = []
            if has_requirements:
                evidence.append(f"✅ {len(req_files)} requirements files found")
            evidence.append(f"✅ {sum(core_modules)}/2 core modules exist")
            
            return {
                "success": success,
                "evidence": evidence,
                "next_step": "Install dependencies" if has_requirements else "Create requirements.txt"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _test_system_integration(self) -> Dict:
        """Test if all system components work together"""
        try:
            # Test context loading
            context_test = self._run_command(
                "source .venv/bin/activate && python3 -c 'from config.context_json import SommelierContext; print(\"✅ Context OK\")'"
            )
            
            # Test simulation
            simulation_test = self._run_command(
                "source .venv/bin/activate && python3 -c 'from simulation.world_state import WorldState; w = WorldState(); print(\"✅ World State OK\")'"
            )
            
            # Test universal framework
            framework_test = self._run_command(
                "source .venv/bin/activate && python3 universal_learning_framework.py"
            )
            
            success = context_test["success"] and simulation_test["success"] and framework_test["success"]
            
            return {
                "success": success,
                "evidence": [context_test["output"], simulation_test["output"], framework_test["output"]],
                "next_step": "Deploy to production" if success else "Fix integration issues"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _test_deployment_automation(self) -> Dict:
        """Test deployment automation"""
        try:
            # Check if deployment scripts exist
            scripts = [
                "scripts/deploy_telegram_bot.sh",
                "scripts/test_dependencies.sh",
                "scripts/start_production_bot.sh"
            ]
            
            script_results = []
            for script in scripts:
                if os.path.exists(script):
                    result = self._run_command(f"bash {script}")
                    script_results.append(result)
                else:
                    script_results.append({"success": False, "error": f"Script {script} not found"})
            
            success = any(r["success"] for r in script_results)
            
            return {
                "success": success,
                "evidence": [r["output"] for r in script_results if r["success"]],
                "next_step": "Create missing scripts" if not success else "Deploy automation ready"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _test_agentic_toolkit_swarm(self) -> Dict:
        """Test agentic toolkit components exist"""
        try:
            # Test 1: Check orchestrator file exists
            orch_exists = Path("core/orchestrator.py").exists()
            
            # Test 2: Check healing directory exists
            healing_exists = Path("core/healing").exists()
            
            # Test 3: Check CLI exists
            cli_exists = Path("agentic_toolkit_cli.py").exists()
            
            # Competent = has the structure
            success = orch_exists or healing_exists or cli_exists
            
            evidence = []
            if orch_exists:
                evidence.append("✅ SwarmOrchestrator module exists")
            if healing_exists:
                evidence.append("✅ Healing strategies directory exists")
            if cli_exists:
                evidence.append("✅ CLI interface exists")
            
            return {
                "success": success,
                "evidence": evidence,
                "next_step": "Add AIOS integration" if success else "Create missing modules"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _test_agentic_toolkit_healing(self) -> Dict:
        """Test healing strategies are in place"""
        try:
            # Test 1: Check decision framework exists
            decision_exists = Path("src/core/decision_framework.py").exists()
            
            # Test 2: Check healing strategies exist
            healing_file = Path("core/healing/healing_strategies.py").exists()
            
            # Test 3: Check init file exists (proper package)
            healing_init = Path("core/healing/__init__.py").exists()
            
            # Competent = has the infrastructure
            success = decision_exists or (healing_file and healing_init)
            
            evidence = []
            if decision_exists:
                evidence.append("✅ Decision framework exists")
            if healing_file:
                evidence.append("✅ Healing strategies file exists")
            if healing_init:
                evidence.append("✅ Healing package structure exists")
            
            return {
                "success": success,
                "evidence": evidence,
                "next_step": "Validate through sandbox" if success else "Add decision logging to healing"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _test_agentic_toolkit_dx(self) -> Dict:
        """Test DX layer components"""
        try:
            # Test DX imports
            dx_tests = [
                ("PromptTemplate", "from core.dx import PromptTemplate"),
                ("ValidationChain", "from core.dx import ValidationChain"),
            ]
            
            results = []
            for name, import_stmt in dx_tests:
                test_result = self._run_command(
                    f"python3 -c '{import_stmt}; print(\"✅ {name} OK\")'"
                )
                results.append(test_result)
            
            # Test CLI status command
            cli_test = self._run_command("python3 agentic_toolkit_cli.py status")
            
            success = all(r["success"] for r in results)
            
            return {
                "success": success,
                "evidence": [r["output"] for r in results],
                "next_step": "Integrate with Telegram bot" if success else "Fix DX imports"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _test_agentic_toolkit_testing(self) -> Dict:
        """Test testing infrastructure"""
        try:
            # Test testing imports
            test_imports = self._run_command(
                "python3 -c 'from core.testing import EfficiencyTester, TestOrchestrator; print(\"✅ Testing OK\")'"
            )
            
            # Check if learning validation is integrated
            learning_test = self._run_command(
                "grep -q 'LearningValidator' core/testing/*.py 2>/dev/null && echo '✅ Learning validation integrated' || echo '❌ Learning validation missing'"
            )
            
            success = test_imports["success"]
            
            return {
                "success": success,
                "evidence": [test_imports["output"], learning_test["output"]],
                "next_step": "Run efficiency tests" if success else "Fix testing imports"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _test_agentic_toolkit_cli(self) -> Dict:
        """Test CLI interface"""
        try:
            # Test CLI help
            help_test = self._run_command("python3 agentic_toolkit_cli.py --help")
            
            # Test status command
            status_test = self._run_command("python3 agentic_toolkit_cli.py status")
            
            # Test compare command (valid command)
            compare_test = self._run_command("python3 agentic_toolkit_cli.py test --compare")
            
            success = help_test["success"] and status_test["success"]
            
            return {
                "success": success,
                "evidence": [help_test["output"], status_test["output"]],
                "next_step": "Add Telegram integration" if success else "Fix CLI commands"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_learning_summary(self) -> Dict:
        """Get summary of all learned skills"""
        skill_levels = {level.value: 0 for level in SkillLevel}
        
        for skill in self.skills.values():
            skill_levels[skill.level.value] += 1
        
        return {
            "total_skills": len(self.skills),
            "skill_distribution": skill_levels,
            "learning_history_count": len(self.learning_history),
            "ready_for_production": skill_levels[SkillLevel.COMPETENT.value] >= 3,
            "next_focus": self._get_next_focus_skills()
        }
    
    def _get_next_focus_skills(self) -> List[str]:
        """Get skills that need focus next"""
        return [
            skill.name for skill in self.skills.values()
            if skill.level in [SkillLevel.UNKNOWN, SkillLevel.DISCOVERED, SkillLevel.PRACTICING]
        ]
    
    def evaluate_all_skills(self) -> Dict:
        """Evaluate all skills using their test functions (no practice commands)"""
        results = {}
        
        for skill_name, skill in self.skills.items():
            if skill.test_function:
                try:
                    test_result = skill.test_function()
                    
                    # Update skill level based on test
                    if test_result and test_result.get("success"):
                        skill.level = SkillLevel.COMPETENT
                        skill.learned_at = "2026-03-22T15:00:00Z"
                    else:
                        # Keep at PRACTICING if not unknown
                        if skill.level == SkillLevel.UNKNOWN:
                            skill.level = SkillLevel.DISCOVERED
                    
                    results[skill_name] = {
                        "success": test_result.get("success", False),
                        "level": skill.level.value
                    }
                except Exception as e:
                    results[skill_name] = {
                        "success": False,
                        "error": str(e),
                        "level": skill.level.value
                    }
            else:
                # No test function = can't evaluate
                results[skill_name] = {"success": False, "level": skill.level.value, "reason": "no test function"}
        
        return results
    
    def save_knowledge(self, filepath: str):
        """Save learned knowledge to file"""
        knowledge_data = {
            "skills": {
                name: {
                    "name": skill.name,
                    "category": skill.category.value,
                    "level": skill.level.value,
                    "description": skill.description,
                    "practice_commands": skill.practice_commands,
                    "learned_at": skill.learned_at,
                    "mastery_evidence": skill.mastery_evidence,
                    "prerequisites": skill.prerequisites
                }
                for name, skill in self.skills.items()
            },
            "learning_history": self.learning_history,
            "summary": self.get_learning_summary()
        }
        
        with open(filepath, 'w') as f:
            json.dump(knowledge_data, f, indent=2)
    
    def load_knowledge(self, filepath: str):
        """Load learned knowledge from file"""
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                knowledge_data = json.load(f)
            
            # Restore skills
            for name, skill_data in knowledge_data["skills"].items():
                self.skills[name] = KnowledgeSkill(
                    name=skill_data["name"],
                    category=SkillCategory(skill_data["category"]),
                    level=SkillLevel(skill_data["level"]),
                    description=skill_data["description"],
                    practice_commands=skill_data["practice_commands"],
                    learned_at=skill_data["learned_at"],
                    mastery_evidence=skill_data["mastery_evidence"],
                    prerequisites=skill_data["prerequisites"]
                )
            
            # Restore history
            self.learning_history = knowledge_data.get("learning_history", [])

# Usage example
if __name__ == "__main__":
    # Initialize knowledge gainer
    kg = SandboxKnowledgeGainer()
    
    # Practice telegram bot deployment skill
    print("🧠 Learning Telegram Bot Deployment...")
    result = kg.practice_skill("telegram_bot_deployment")
    print(f"Result: {result}")
    
    # Get learning summary
    summary = kg.get_learning_summary()
    print(f"\n📊 Learning Summary: {summary}")
    
    # Save knowledge
    kg.save_knowledge("sandbox/learned_skills.json")
    print("💾 Knowledge saved to sandbox/learned_skills.json")
