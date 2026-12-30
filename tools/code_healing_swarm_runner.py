"""
Code Healing Swarm Runner

Command-line interface for the multi-agent code healing system.
"""
import argparse
import asyncio
import logging
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
from src.ai_swarm_supervisor.code_healing_swarm import run_code_healing_swarm


def setup_logging(verbose: bool=False):
    """Setup logging configuration"""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(level=level, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', handlers=[logging.StreamHandler(), logging.FileHandler('code_healing.log')])

async def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Code Healing Swarm - Multi-Agent Code Repair System')
    parser.add_argument('project_path', nargs='?', default='.', help='Path to the project to heal (default: current directory)')
    parser.add_argument('--verbose', '-v', action='store_true', help='Enable verbose logging')
    parser.add_argument('--dry-run', action='store_true', help="Analyze only, don't make changes")
    parser.add_argument('--report', action='store_true', help='Generate detailed performance report')
    args = parser.parse_args()
    setup_logging(args.verbose)
    print('🤖 Code Healing Swarm Starting...')
    print(f'📁 Target Project: {Path(args.project_path).absolute()}')
    if args.dry_run:
        print('🔍 DRY RUN MODE - No changes will be made')
    try:
        results = await run_code_healing_swarm(args.project_path)
        print('\n' + '=' * 60)
        print('🎯 HEALING RESULTS')
        print('=' * 60)
        healing = results['healing_results']
        performance = results['performance_metrics']
        print(f'📊 Total Issues: {healing['total_issues']}')
        print(f'✅ Fixed Issues: {healing['fixed_issues']}')
        print(f'❌ Failed Issues: {healing['failed_issues']}')
        print(f'⏱️  Time Taken: {healing['time_taken']:.2f} seconds')
        success_rate = healing['fixed_issues'] / max(healing['total_issues'], 1) * 100
        print(f'📈 Success Rate: {success_rate:.1f}%')
        if args.report:
            print('\n' + '=' * 60)
            print('📈 PERFORMANCE REPORT')
            print('=' * 60)
            overall = performance['overall_metrics']
            print(f'🔧 Issues Processed: {overall['issues_processed']}')
            print(f'✅ Successful Fixes: {overall['successful_fixes']}')
            print(f'🧠 Patterns Learned: {overall['patterns_learned']}')
            print('\n🤖 Agent Performance:')
            for agent_id, effectiveness in performance['agent_effectiveness'].items():
                print(f'  {agent_id}: {effectiveness['average_success_rate']:.1%} success rate')
            if performance['recommendations']:
                print('\n💡 Recommendations:')
                for rec in performance['recommendations']:
                    print(f'  • {rec}')
        print('\n🎉 Code Healing Swarm Completed!')
    except KeyboardInterrupt:
        print('\n🛑 Healing interrupted by user')
    except Exception as e:
        print(f'\n💥 Error during healing: {e}')
        if args.verbose:
            import traceback
            traceback.print_exc()
if __name__ == '__main__':
    asyncio.run(main())
