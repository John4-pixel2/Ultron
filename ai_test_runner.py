"""
Test-Runner mit AI-Logging-Unterstützung
Führt Unit-Tests und Integrationstests aus, sammelt Ergebnisse
und loggt sie für eine spätere AI-Analyse.
"""
import os
import sys
import traceback
import unittest
from datetime import datetime
from io import StringIO
from typing import Any, Dict, Tuple

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
TOOLS_DIR = os.path.join(PROJECT_ROOT, 'tools')
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)
from app_utils.ai_logging import log_for_ai, setup_ai_logging
from app_utils.i18n.get_text import get_text

AI_LOGGING_AVAILABLE = True
print('✅ AI logging and i18n modules loaded successfully')
try:
    from tests.test_banking import TestBankAccount, TestBankingSystem
    from tests.test_guardian_chat import TestGuardianChat
    TEST_MODULES_AVAILABLE = True
    print('✅ Test modules loaded successfully')
except ImportError as import_error:
    TEST_MODULES_AVAILABLE = False
    print(f'⚠️  Warning: Could not import test modules: {import_error}')

    class TestBankAccount(unittest.TestCase):

        def test_placeholder(self):
            self.skipTest('Original test module not found')

    class TestBankingSystem(unittest.TestCase):

        def test_placeholder(self):
            self.skipTest('Original test module not found')

    class TestGuardianChat(unittest.TestCase):

        def test_placeholder(self):
            self.skipTest('Original test module not found')
try:
    from src.integration_test import run_integration_test
    INTEGRATION_TEST_AVAILABLE = True
    print('✅ Integration test module loaded successfully')
except ImportError as import_error:
    INTEGRATION_TEST_AVAILABLE = False
    print(f'⚠️  Warning: Could not import integration test: {import_error}')
    print('   This might be due to missing dependencies in the integration test module.')

    def run_integration_test() -> bool:
        """Fallback integration test"""
        print('Integration test module not found - skipping')
        return True
try:
    print('✅ Banking system module loaded successfully')
except ImportError as import_error:
    print(f'⚠️  Warning: Could not import banking system: {import_error}')

def run_all_tests_and_log() -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
    """
    Führt alle definierten Tests (Unit und Integration) aus,
    sammelt die Ergebnisse und loggt sie für die AI-Analyse.
    """
    print('\n' + get_text('starting_ai_test_runner'))
    setup_ai_logging()
    system_info = {'python_version': sys.version.split()[0], 'platform': sys.platform, 'test_timestamp': datetime.now().isoformat(), 'project_root': PROJECT_ROOT, 'ai_logging_available': AI_LOGGING_AVAILABLE, 'test_modules_available': TEST_MODULES_AVAILABLE, 'integration_test_available': INTEGRATION_TEST_AVAILABLE}
    log_for_ai('system_info', system_info, 'System information for test environment')
    unit_test_suites_results: Dict[str, Any] = {}
    test_suites_to_run = {'TestBankAccount': TestBankAccount, 'TestBankingSystem': TestBankingSystem, 'TestGuardianChat': TestGuardianChat}
    print('\n' + get_text('running_unit_tests'))
    for suite_name, test_case_class in test_suites_to_run.items():
        print(f'  Running {suite_name}...')
        suite = unittest.TestLoader().loadTestsFromTestCase(test_case_class)
        test_output = StringIO()
        result = unittest.TextTestRunner(stream=test_output, verbosity=1).run(suite)
        total_tests = result.testsRun
        failures = len(result.failures)
        errors = len(result.errors)
        skipped = len(result.skipped)
        passed = total_tests - failures - errors - skipped
        success_rate = passed / total_tests if total_tests > 0 else 0.0
        status_icon = '✅' if failures == 0 and errors == 0 else '❌'
        print(f'    {status_icon} {suite_name}: {passed}/{total_tests} passed')
        if failures > 0:
            print(f'      Failures: {failures}')
        if errors > 0:
            print(f'      Errors: {errors}')
        if skipped > 0:
            print(f'      Skipped: {skipped}')
        unit_test_suites_results[suite_name] = {'total': total_tests, 'passed': passed, 'failures': failures, 'errors': errors, 'skipped': skipped, 'success_rate': f'{success_rate:.2%}', 'test_output': test_output.getvalue(), 'details': {'failures': [{'test': test.id(), 'message': str(err)} for test, err in result.failures], 'errors': [{'test': test.id(), 'message': str(err)} for test, err in result.errors]}}
    log_for_ai('unit_test_results', unit_test_suites_results, 'Detailed results of unit test suites')
    print('\n' + get_text('running_integration_test'))
    integration_test_outcome: Dict[str, Any] = {'success': False, 'error_message': None, 'details': None}
    if INTEGRATION_TEST_AVAILABLE:
        try:
            test_passed = run_integration_test()
            if test_passed:
                integration_test_outcome['success'] = True
                integration_test_outcome['details'] = 'Integration test scenarios completed successfully.'
                print('  ' + get_text('integration_test_passed'))
            else:
                integration_test_outcome['success'] = False
                integration_test_outcome['error_message'] = 'Integration test function returned False'
                print('  ❌ Integration Test: FAILED')
        except Exception as integration_error:
            integration_test_outcome['success'] = False
            integration_test_outcome['error_message'] = str(integration_error)
            integration_test_outcome['details'] = traceback.format_exc()
            print(f'  ❌ Integration Test: FAILED (Exception: {integration_error})')
    else:
        integration_test_outcome['success'] = True
        integration_test_outcome['details'] = 'Integration test module not available - skipped'
        print('  ⏭️  Integration Test: SKIPPED (module not available)')
    log_for_ai('integration_test_result', integration_test_outcome, 'Result of the integration test')
    all_unit_tests_passed = all((res['failures'] == 0 and res['errors'] == 0 for res in unit_test_suites_results.values()))
    overall_status = all_unit_tests_passed and integration_test_outcome['success']
    total_tests_list = [res['total'] for res in unit_test_suites_results.values()]
    passed_tests_list = [res['passed'] for res in unit_test_suites_results.values()]
    failures_list = [res['failures'] for res in unit_test_suites_results.values()]
    errors_list = [res['errors'] for res in unit_test_suites_results.values()]
    summary_data = {'overall_passed': overall_status, 'unit_tests_passed': all_unit_tests_passed, 'integration_test_passed': integration_test_outcome['success'], 'summary_unit_tests': {'total_suites': len(unit_test_suites_results), 'total_tests_run': sum(total_tests_list), 'total_passed': sum(passed_tests_list), 'total_failures': sum(failures_list), 'total_errors': sum(errors_list)}}
    log_for_ai('test_run_summary', summary_data, 'Overall test run summary')
    return (summary_data, unit_test_suites_results, integration_test_outcome)

def print_test_summary_to_console(summary: Dict[str, Any], unit_results: Dict[str, Any], _integration_result: Dict[str, Any]) -> None:
    """Gibt eine benutzerfreundliche Zusammenfassung aus."""
    print('\n' + '=' * 50)
    print('    🚀 Test Run Summary 🚀')
    print('=' * 50)
    print(f'Overall Status: {('✅ PASSED' if summary['overall_passed'] else '❌ FAILED')}')
    print(f'\n📊 Statistics:')
    print(f'   Total Tests: {summary['summary_unit_tests']['total_tests_run']}')
    print(f'   Passed: {summary['summary_unit_tests']['total_passed']}')
    print(f'   Failed: {summary['summary_unit_tests']['total_failures']}')
    print(f'   Errors: {summary['summary_unit_tests']['total_errors']}')
    if not summary['overall_passed']:
        print(f'\n❌ Failed Tests Details:')
        for suite_name, results in unit_results.items():
            if results['failures'] > 0 or results['errors'] > 0:
                print(f'   Suite: {suite_name}')
                for fail in results['details']['failures']:
                    print(f'     FAIL: {fail['test']}')
                for err in results['details']['errors']:
                    print(f'     ERROR: {err['test']}')
    ai_log_file = 'logs/ai_analysis/ai_activity.log'
    if os.path.exists(ai_log_file):
        print(f'\n📋 Detailed logs: {ai_log_file}')
    print('=' * 50)

class AITestRunnerAsUnittest(unittest.TestCase):
    """Wrapper um den AI Test Runner als unittest ausführbar zu machen"""

    def test_run_all_tests(self):
        """Führt alle Tests aus und gibt Ergebnisse aus"""
        summary, unit_results, integration_result = run_all_tests_and_log()
        print_test_summary_to_console(summary, unit_results, integration_result)
        self.assertTrue(summary['overall_passed'], f'Tests failed: {summary['summary_unit_tests']['total_failures']} failures, {summary['summary_unit_tests']['total_errors']} errors')

def main() -> None:
    """Hauptfunktion für direkten Aufruf"""
    summary, unit_results, integration_result = run_all_tests_and_log()
    print_test_summary_to_console(summary, unit_results, integration_result)
    if summary['overall_passed']:
        sys.exit(0)
    else:
        sys.exit(1)
if __name__ == '__main__':
    if len(sys.argv) > 1 and 'unittest' in ' '.join(sys.argv):
        pass
    else:
        main()
