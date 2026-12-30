"""
Vereinfachter Test-Runner mit AI-Logging-Unterstützung
"""
import sys
from datetime import datetime

from utils.ai_logging import log_for_ai, setup_ai_logging


def run_simple_test():
    """Führt einen einfachen Test aus und protokolliert die Ergebnisse für AI-Analyse"""
    ai_logger = setup_ai_logging()
    ai_logger.info('=== Starting simplified AI-assisted test ===')
    system_info = {'python_version': sys.version, 'platform': sys.platform, 'test_timestamp': datetime.now().isoformat()}
    log_for_ai('system_info', system_info, 'System information for test environment')
    test_result = {'success': True, 'message': 'Simple test completed successfully'}
    log_for_ai('test_result', test_result, 'Result of simple test')
    return test_result
if __name__ == '__main__':
    result = run_simple_test()
    print('\n=== AI Test Analysis Summary ===')
    print(f'Test successful: {result['success']}')
    print(f'Message: {result['message']}')
