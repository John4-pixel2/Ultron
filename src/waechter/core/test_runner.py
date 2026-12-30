import subprocess
import sys
import time
from pathlib import Path


class TestRunner:

    def run_tests(self, test_files):
        """Run pytest on the given test files and return results."""
        print(f'Running tests in: {', '.join(test_files[:3])}{('...' if len(test_files) > 3 else '')}')
        if not test_files:
            return {'passed': 0, 'failed': 0, 'errors': 0, 'total': 0, 'duration': 0, 'success': True, 'output': 'No test files found'}
        output_file = Path('test_output.txt')
        start_time = time.time()
        try:
            cmd = [sys.executable, '-m', 'pytest', '-v'] + test_files
            print(f'Executing: {' '.join(cmd)}')
            result = subprocess.run(cmd, capture_output=True, text=True)
            duration = time.time() - start_time
            output = result.stdout + '\n' + result.stderr
            passed = output.count('PASSED')
            failed = output.count('FAILED')
            errors = output.count('ERROR')
            with open(output_file, 'w') as f:
                f.write(output)
            return {'passed': passed, 'failed': failed, 'errors': errors, 'total': passed + failed + errors, 'duration': duration, 'success': result.returncode == 0, 'output': output}
        except Exception as e:
            return {'passed': 0, 'failed': 0, 'errors': 1, 'total': 0, 'duration': time.time() - start_time, 'success': False, 'output': str(e)}
