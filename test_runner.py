import os
import sys

from src.ai.self_healing_runner import SelfHealingTestRunner


def main():
    src_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '.'))
    if src_path not in sys.path:
        sys.path.insert(0, src_path)
    runner = SelfHealingTestRunner()
    result = runner.run_tests()
    if not result['success']:
        print('\n❌ Tests failed')
        if 'error' in result:
            print(f'Error: {result['error']}')
        sys.exit(1)
    print('\n✅ All tests passed successfully!')
    sys.exit(0)
if __name__ == '__main__':
    main()
