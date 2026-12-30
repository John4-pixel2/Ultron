#!/usr/bin/env python3
"""
Sandbox Testing Environment - Safe Testing Before Learning Adaptation
"""

import json
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class SandboxTest:
    """Single sandbox test"""

    test_id: str
    adaptation_rule: Dict
    test_input: Dict
    expected_outcome: Dict
    actual_outcome: Optional[Dict] = None
    success: bool = False
    execution_time: float = 0.0
    error_message: Optional[str] = None


@dataclass
class SandboxEnvironment:
    """Isolated sandbox environment"""

    env_id: str
    temp_dir: Path
    test_files: List[Path]
    is_active: bool = True


class SandboxTestingSystem:
    """
    Safe sandbox testing for adaptation rules before applying to production
    """

    def __init__(self, sandbox_dir: str = "data/sandbox"):
        self.sandbox_dir = Path(sandbox_dir)
        self.sandbox_dir.mkdir(exist_ok=True)
        self.active_environments: Dict[str, SandboxEnvironment] = {}
        self.test_history: List[SandboxTest] = []

        print("🧪 Sandbox Testing System initialized")
        print("🔒 Ready for safe adaptation rule testing")

    def create_sandbox_environment(self, test_id: str) -> SandboxEnvironment:
        """Create isolated sandbox environment"""
        temp_dir = Path(tempfile.mkdtemp(prefix=f"sandbox_{test_id}_"))

        # Copy essential files to sandbox
        essential_files = [
            "src/ai/intelligence_swarm_strategy.py",
            "src/ai/expert_agents.py",
            "src/ai/adaptive_learning_system.py",
        ]

        sandbox_files = []
        for file_path in essential_files:
            if Path(file_path).exists():
                dest = temp_dir / Path(file_path).name
                shutil.copy2(file_path, dest)
                sandbox_files.append(dest)

        env = SandboxEnvironment(
            env_id=test_id, temp_dir=temp_dir, test_files=sandbox_files
        )

        self.active_environments[test_id] = env
        print(f"🔒 Created sandbox environment: {test_id}")

        return env

    def test_adaptation_rule(
        self, adaptation_rule: Dict, test_cases: List[Dict]
    ) -> Dict:
        """Test adaptation rule in isolated sandbox"""
        test_id = f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        print(f"🧪 Testing adaptation rule in sandbox: {test_id}")

        # Create sandbox environment
        env = self.create_sandbox_environment(test_id)

        test_results = {
            "test_id": test_id,
            "adaptation_rule": adaptation_rule,
            "test_cases": [],
            "overall_success_rate": 0.0,
            "overall_effectiveness": 0.0,
            "recommendation": "unknown",
            "execution_time": 0.0,
            "errors": [],
        }

        start_time = time.time()

        try:
            # Run each test case
            for i, test_case in enumerate(test_cases):
                test = SandboxTest(
                    test_id=f"{test_id}_case_{i}",
                    adaptation_rule=adaptation_rule,
                    test_input=test_case,
                    expected_outcome=test_case.get("expected_outcome", {}),
                )

                # Execute test in sandbox
                self._execute_sandbox_test(env, test)

                test_results["test_cases"].append(
                    {
                        "case_id": i,
                        "input": test.test_input,
                        "expected": test.expected_outcome,
                        "actual": test.actual_outcome,
                        "success": test.success,
                        "execution_time": test.execution_time,
                        "error": test.error_message,
                    }
                )

            # Calculate overall metrics
            if test_results["test_cases"]:
                successful_tests = sum(
                    1 for tc in test_results["test_cases"] if tc["success"]
                )
                test_results["overall_success_rate"] = successful_tests / len(
                    test_results["test_cases"]
                )

                avg_effectiveness = sum(
                    tc.get("actual", {}).get("effectiveness", 0.0)
                    for tc in test_results["test_cases"]
                ) / len(test_results["test_cases"])
                test_results["overall_effectiveness"] = avg_effectiveness

            # Generate recommendation
            test_results["recommendation"] = self._generate_test_recommendation(
                test_results
            )

        except Exception as e:
            test_results["errors"].append(str(e))
            test_results["recommendation"] = "reject"

        finally:
            test_results["execution_time"] = time.time() - start_time
            # Cleanup sandbox
            self._cleanup_sandbox(env)

        # Store test results
        self.test_history.append(
            SandboxTest(
                test_id=test_id,
                adaptation_rule=adaptation_rule,
                test_input={"test_cases": test_cases},
                expected_outcome={"success_rate": 0.8},
                actual_outcome=test_results,
                success=test_results["recommendation"] == "apply",
                execution_time=test_results["execution_time"],
            )
        )

        print(f"🧪 Sandbox test completed: {test_results['recommendation']}")
        print(f"📊 Success rate: {test_results['overall_success_rate']:.1%}")

        return test_results

    def _execute_sandbox_test(self, env: SandboxEnvironment, test: SandboxTest):
        """Execute single test in sandbox environment"""
        try:
            # Create test script in sandbox
            test_script = self._create_test_script(env, test)

            # Execute test
            result = subprocess.run(
                [sys.executable, str(test_script)],
                cwd=env.temp_dir,
                capture_output=True,
                text=True,
                timeout=30,  # 30 second timeout
            )

            execution_time = time.time()

            if result.returncode == 0:
                # Parse successful result
                try:
                    output = json.loads(result.stdout)
                    test.actual_outcome = output
                    test.success = output.get("success", False)
                    test.execution_time = execution_time
                except json.JSONDecodeError:
                    test.error_message = "Invalid JSON output"
                    test.success = False
            else:
                test.error_message = result.stderr
                test.success = False

        except subprocess.TimeoutExpired:
            test.error_message = "Test execution timeout"
            test.success = False
        except Exception as e:
            test.error_message = f"Test execution error: {e}"
            test.success = False

    def _create_test_script(self, env: SandboxEnvironment, test: SandboxTest) -> Path:
        """Create test script for sandbox execution"""
        script_content = f'''
#!/usr/bin/env python3
"""
Sandbox Test Script for {test.test_id}
"""

import sys
import json
from pathlib import Path

# Add sandbox to path
sys.path.insert(0, "{env.temp_dir}")

try:
    # Simulate adaptation rule application
    adaptation_rule = {json.dumps(test.adaptation_rule)}
    test_input = {json.dumps(test.test_input)}

    # Extract pattern and condition
    user_input = test_input.get('user_input', '')
    pattern = adaptation_rule.get('pattern', '')
    condition = adaptation_rule.get('condition', {{}})
    action = adaptation_rule.get('action', {{}})

    # Simple pattern matching simulation
    pattern_match = pattern.lower() in user_input.lower()

    # Condition checking
    intent_match = condition.get('intent') == test_input.get('intent', '')
    complexity_match = condition.get('complexity') == test_input.get('complexity', '')

    # Simulate effectiveness based on matches
    base_effectiveness = adaptation_rule.get('confidence', 0.5)

    if pattern_match and intent_match and complexity_match:
        effectiveness = base_effectiveness + 0.2
        success = True
    else:
        effectiveness = base_effectiveness - 0.2
        success = False

    # Ensure effectiveness is in valid range
    effectiveness = max(0.0, min(1.0, effectiveness))

    result = {{
        'success': success,
        'effectiveness': effectiveness,
        'pattern_match': pattern_match,
        'intent_match': intent_match,
        'complexity_match': complexity_match,
        'applied_action': action,
        'test_id': '{test.test_id}'
    }}

    print(json.dumps(result))

except Exception as e:
    error_result = {{
        'success': False,
        'error': str(e),
        'test_id': '{test.test_id}'
    }}
    print(json.dumps(error_result))
    sys.exit(1)
'''

        test_script = env.temp_dir / f"test_{test.test_id}.py"
        with open(test_script, "w") as f:
            f.write(script_content)

        return test_script

    def _generate_test_recommendation(self, test_results: Dict) -> str:
        """Generate recommendation based on test results"""
        success_rate = test_results["overall_success_rate"]
        effectiveness = test_results["overall_effectiveness"]

        if success_rate >= 0.8 and effectiveness >= 0.7:
            return "apply"  # Safe to apply
        elif success_rate >= 0.6 and effectiveness >= 0.5:
            return "modify"  # Apply with modifications
        else:
            return "reject"  # Too risky to apply

    def _cleanup_sandbox(self, env: SandboxEnvironment):
        """Clean up sandbox environment"""
        try:
            if env.temp_dir.exists():
                shutil.rmtree(env.temp_dir)
            env.is_active = False

            if env.env_id in self.active_environments:
                del self.active_environments[env.env_id]

            print(f"🧹 Cleaned up sandbox: {env.env_id}")
        except Exception as e:
            print(f"⚠️ Error cleaning up sandbox {env.env_id}: {e}")

    def get_test_statistics(self) -> Dict:
        """Get comprehensive test statistics"""
        total_tests = len(self.test_history)
        if total_tests == 0:
            return {"status": "no_tests"}

        successful_tests = sum(1 for t in self.test_history if t.success)
        success_rate = successful_tests / total_tests

        # Execution time stats
        execution_times = [t.execution_time for t in self.test_history]
        avg_execution_time = sum(execution_times) / len(execution_times)

        # Recent performance (last 10 tests)
        recent_tests = self.test_history[-10:]
        recent_success_rate = sum(1 for t in recent_tests if t.success) / len(
            recent_tests
        )

        return {
            "total_tests": total_tests,
            "success_rate": success_rate,
            "recent_success_rate": recent_success_rate,
            "avg_execution_time": avg_execution_time,
            "active_environments": len(self.active_environments),
            "test_trend": (
                "improving" if recent_success_rate > success_rate else "declining"
            ),
            "recommendations": self._generate_sandbox_recommendations(),
        }

    def _generate_sandbox_recommendations(self) -> List[str]:
        """Generate recommendations for sandbox testing"""
        recommendations = []

        if len(self.test_history) < 10:
            recommendations.append("🧪 Run more sandbox tests for better validation")

        recent_tests = self.test_history[-10:]
        if recent_tests:
            recent_success_rate = sum(1 for t in recent_tests if t.success) / len(
                recent_tests
            )
            if recent_success_rate < 0.7:
                recommendations.append(
                    "🎯 Improve adaptation rule quality - low success rate"
                )

        return recommendations


if __name__ == "__main__":
    # Test Sandbox Testing System
    sandbox = SandboxTestingSystem()

    # Test adaptation rule
    test_rule = {
        "pattern": "architecture",
        "condition": {"intent": "architecture", "complexity": "Medium"},
        "action": {
            "expert_selection": ["Architecture"],
            "recommendation_priority": "high",
        },
        "confidence": 0.85,
    }

    test_cases = [
        {
            "user_input": "How can we improve our system architecture?",
            "intent": "architecture",
            "complexity": "Medium",
            "expected_outcome": {"success": True, "effectiveness": 0.8},
        },
        {
            "user_input": "Fix the security vulnerability",
            "intent": "security",
            "complexity": "High",
            "expected_outcome": {"success": False, "effectiveness": 0.3},
        },
    ]

    # Run sandbox test
    result = sandbox.test_adaptation_rule(test_rule, test_cases)

    print("🧪 SANDBOX TEST RESULTS")
    print("=" * 50)
    print(f"Test ID: {result['test_id']}")
    print(f"Success Rate: {result['overall_success_rate']:.1%}")
    print(f"Effectiveness: {result['overall_effectiveness']:.2f}")
    print(f"Recommendation: {result['recommendation']}")

    # Get statistics
    stats = sandbox.get_test_statistics()
    print(f"\n📊 Sandbox Statistics:")
    print(f"Total Tests: {stats['total_tests']}")
    print(f"Success Rate: {stats['success_rate']:.1%}")
    print(f"Test Trend: {stats['test_trend']}")
