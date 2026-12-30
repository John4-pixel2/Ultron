"""
A dedicated test runner to validate the Proactive Markov Fix Cycle.
This script simulates the conditions needed to trigger the proactive agent
and observes its behavior.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.developer_ai import DeveloperAI
from src.ai.markov_analyzer import MarkovAnalyzer
from src.ai_swarm_supervisor import apply_fix_to_file, get_file_content

from tests.test_utils import run_tests_in_multi_file_sandbox


def main():
    """Main function to run the proactive test."""
    print("--- 🔬 Starting Proactive Fixer Test Scenario ---")
    analyzer = MarkovAnalyzer(
        log_file_path=PROJECT_ROOT / "tests/test_data/test_error_log.json"
    )
    dev_ai = DeveloperAI()
    if not dev_ai.is_available():
        print("🔴 Test aborted: DeveloperAI client is not available.")
        return
    error_sequence = analyzer.get_error_sequence()
    if not error_sequence:
        print("✅ Test Passed: No significant error sequence found in test data.")
        return
    states_for_training = [analyzer._get_state_from_error(e) for e in error_sequence]
    analyzer.train(states_for_training)
    last_known_state = error_sequence[-2]
    predicted_error = analyzer.predict_next_error(last_known_state)
    if not predicted_error:
        print(
            f"✅ Test Passed: No prediction could be made from the sequence: {error_sequence}"
        )
        return
    print(
        f"📈 Markov Analyzer Prediction: After '{analyzer._get_state_from_error(last_known_state)}', the next likely error is '{analyzer._get_state_from_error(predicted_error)}'."
    )
    target_file_for_fix = predicted_error["file_path"]
    print(f"🎯 Targeting file for proactive fix: {target_file_for_fix}")
    test_gen_prompt = f"Write a new pytest unit test that specifically checks for a potential '{predicted_error['error_type']}' in the file '{target_file_for_fix}'. The test should fail if the error is possible and pass if the code is safe."
    original_code = get_file_content(target_file_for_fix)
    fix_gen_prompt = f"Given the error sequence {error_sequence}, the next predicted error is '{predicted_error}'. Analyze the file '{target_file_for_fix}' and provide a proactive fix to prevent this error from ever occurring."
    print("--- ✍️  Requesting new test case from DeveloperAI... ---")
    test_success, new_test_code = dev_ai.propose_fix(
        "tests/test_proactive_fixes.py", "", test_gen_prompt
    )
    print("--- ✍️  Requesting proactive code fix from DeveloperAI... ---")
    fix_success, suggested_fix_code = dev_ai.propose_fix(
        target_file_for_fix, original_code, fix_gen_prompt
    )
    if not test_success or not fix_success:
        print("--- ❌ Test FAILED: AI could not generate a valid test or fix. ---")
        return
    print("\n--- Generated Proactive Test ---")
    print(new_test_code)
    print("\n--- Generated Proactive Fix ---")
    print(suggested_fix_code)
    files_to_validate = {
        target_file_for_fix: suggested_fix_code,
        "tests/test_proactive_fixes.py": new_test_code,
    }
    if run_tests_in_multi_file_sandbox(files_to_validate):
        print(
            "\n--- ✅✅✅ Proactive Fix Test PASSED! The fix is valid and the new test confirms it. ---"
        )
    else:
        print(
            "\n--- ❌❌❌ Proactive Fix Test FAILED! The fix did not pass the new test in the sandbox. ---"
        )


if __name__ == "__main__":
    main()
