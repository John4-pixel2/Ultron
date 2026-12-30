"""
Scenario Runner for the Project Guardian

This tool runs a set of predefined conversational scenarios against the
interactive AI agent in 'share_with_ai.py' to test its reasoning
and tool-use capabilities in a non-interactive, automated way.
"""
import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
SCENARIOS_FILE = PROJECT_ROOT / 'tests' / 'scenarios.json'
GUARDIAN_SCRIPT = PROJECT_ROOT / 'tools' / 'share_with_ai.py'

def run_scenario(scenario: dict) -> tuple[bool, str]:
    """Runs a single scenario and checks the output."""
    print(f'--- Running Scenario: {scenario['name']} ---')
    process = subprocess.run([sys.executable, str(GUARDIAN_SCRIPT)], input=f'2\n2\n{scenario['prompt']}\nexit\n', capture_output=True, text=True, encoding='utf-8', timeout=120)
    output = process.stdout + process.stderr
    all_expectations_met = True
    for expected_text in scenario['expected_behavior']:
        if expected_text not in output:
            all_expectations_met = False
            print(f"  ❌ FAILED: Expected to find '{expected_text}'")
            break
    if all_expectations_met:
        print('  ✅ PASSED')
        return (True, output)
    else:
        print('\n--- Full Output for Failed Scenario ---')
        print(output)
        print('-------------------------------------\n')
        return (False, output)

def main():
    """Loads and runs all scenarios."""
    if not SCENARIOS_FILE.exists():
        print(f'Error: Scenarios file not found at {SCENARIOS_FILE}')
        sys.exit(1)
    with open(SCENARIOS_FILE, 'r', encoding='utf-8') as f:
        scenarios = json.load(f)
    print(f'Found {len(scenarios)} scenarios to test.')
    passed_count = 0
    for scenario in scenarios:
        success, _ = run_scenario(scenario)
        if success:
            passed_count += 1
    print('\n--- 📊 Scenario Test Summary ---')
    print(f'  {passed_count} / {len(scenarios)} scenarios passed.')
    print('---------------------------------')
    if passed_count != len(scenarios):
        sys.exit(1)
if __name__ == '__main__':
    main()
