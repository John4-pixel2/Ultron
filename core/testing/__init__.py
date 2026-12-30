"""
Testing Infrastructure

Comprehensive testing capabilities:
- EfficiencyTester: Compare swarm vs single-agent performance
- SingleAgentBaseline: Baseline agent for comparisons
- TestSuite: Automated test execution and reporting
"""

from .efficiency_tester import (
    TestResult,
    EfficiencyComparison,
    SingleAgentBaseline,
    EfficiencyTester,
    TestSuite,
    run_tests,
    compare_efficiency,
)

__all__ = [
    "TestResult",
    "EfficiencyComparison",
    "SingleAgentBaseline",
    "EfficiencyTester",
    "TestSuite",
    "run_tests",
    "compare_efficiency",
]
