from waechter import Waechter


def main():
    print('🚀 Initializing Waechter...')
    waechter = Waechter()
    print('\n🔍 Running tests...')
    results = waechter.run_tests('tests/')
    print('\n📊 Test Results:')
    print(f'✅ Passed: {results.get('passed', 0)}')
    print(f'❌ Failed: {results.get('failed', 0)}')
    print(f'⚠️  Errors: {results.get('errors', 0)}')
    print(f'⏱️  Duration: {results.get('duration', 0):.2f}s')
    if results.get('success'):
        print('\n🎉 All tests passed!')
    else:
        print('\n❌ Some tests failed!')
if __name__ == '__main__':
    main()
