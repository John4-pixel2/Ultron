"""
SUPERVISOR - RADICAL RESET VERSION (with AQUAL Upgrades)

This is a minimal, stable version of the supervisor. Its ONLY job is to run the
unit tests and report the outcome. It has been upgraded with a transparent,
streaming executor to provide real-time visibility into the test process,
adhering to the AQUAL-Debug principle.
"""
import json
import os
import subprocess
import sys
import threading
import time
import traceback
from pathlib import Path

VERSION = '1.0.0'
UPDATE_URL = 'https://api.your-update-server.com/v1/updates'
UPDATE_CHECK_INTERVAL = 3600
PROJECT_ROOT = Path(__file__).parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.konstrukteur import Konstrukteur
from src.utils.agent_log import log

from run_ai_debugger import run_full_refactoring_cycle


def run_strategist_swarm(status_file_path: str) -> dict | None:
    """
    Invokes the strategist swarm and returns the generated strategic plan.
    """
    print('\n--- 🧠 SUPERVISOR: Promoting to Strategic Planning Cycle ---')
    command = [sys.executable, str(PROJECT_ROOT / 'src/ai/strategist_swarm.py'), '--status-file', status_file_path]
    result = run_command(command, timeout=600)
    if result['success'] and result['output']:
        try:
            return json.loads(result['output'])
        except json.JSONDecodeError:
            print('🔴 SUPERVISOR: Strategist swarm produced invalid JSON output.')
            print(f'   Raw output: {result['output'][:200]}...')
    return None
BLACKLIST_FILE = PROJECT_ROOT / '.aqual_blacklist.json'

def load_blacklist() -> dict:
    if not BLACKLIST_FILE.exists():
        return {}
    with open(BLACKLIST_FILE, 'r') as f:
        return json.load(f)
DEFAULT_FILTER_PATTERNS = ['[Pre-Check] Ignoring empty package directory', 'DeprecationWarning: The `gotrue` package is deprecated']

def run_command(command: list, timeout: int, filter_log_patterns: list[str] | None=None, process_description: str='Verarbeite') -> dict:
    """
    Runs a command with a timeout and real-time output streaming,
    returning a result dictionary. This is our "glass box" executor.
    """
    blacklist = load_blacklist()
    command_key = ' '.join(command)
    if command_key in blacklist and time.time() - blacklist[command_key]['timestamp'] < 3600:
        print(f'⚠️ SKIPPING: Command is on the failure-blacklist: {' '.join(command[:4])}...')
        return {'success': False, 'output': 'Skipped due to previous failure', 'returncode': -1, 'skipped': True}
    try:
        all_filters = DEFAULT_FILTER_PATTERNS + (filter_log_patterns or [])
        command_str_for_log = ' '.join(command[:4]) + ('...' if len(command) > 4 else '')
        print(f'🚀 Running: {command_str_for_log} (timeout: {timeout}s)')
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=PROJECT_ROOT, bufsize=1) as process:
            stdout_lines = []
            stderr_lines = []

            def stream_reader(pipe, output_list, prefix):
                filtered_line_count = 0
                processed_line_count = 0
                try:
                    for line in iter(pipe.readline, ''):
                        processed_line_count += 1
                        if not all_filters or not any((pattern in line for pattern in all_filters)):
                            sys.stdout.write('\r' + ' ' * 80 + '\r')
                            sys.stdout.write(f'   [{prefix}] {line.strip()}\n')
                            sys.stdout.flush()
                        else:
                            filtered_line_count += 1
                            progress_text = f'\r   [PROCESS] {process_description}... (Verarbeitet: {processed_line_count}, Gefiltert: {filtered_line_count})'
                            sys.stdout.write(progress_text)
                            sys.stdout.flush()
                        output_list.append(line)
                finally:
                    sys.stdout.write('\r' + ' ' * 80 + '\r')
                    sys.stdout.flush()
                    pipe.close()
            stdout_thread = threading.Thread(target=stream_reader, args=(process.stdout, stdout_lines, 'STDOUT'))
            stderr_thread = threading.Thread(target=stream_reader, args=(process.stderr, stderr_lines, 'STDERR'))
            stdout_thread.start()
            stderr_thread.start()
            process.wait(timeout=timeout)
            stdout_thread.join()
            stderr_thread.join()
            return {'success': process.returncode == 0, 'output': ''.join(stdout_lines), 'returncode': process.returncode}
    except subprocess.TimeoutExpired:
        print(f'   🔴 Command timed out after {timeout} seconds. Forcing termination.')
        if 'process' in locals() and process.poll() is None:
            process.kill()
            process.communicate()
        result = {'success': False, 'output': f'\nCommand timed out after {timeout} seconds', 'returncode': 124}
    except Exception as e:
        result = {'success': False, 'output': f'Command failed: {e}', 'returncode': 1}
    if not result.get('success') and (not result.get('skipped')):
        print(f'   [LEARN] Command failed. Adding to blacklist: {command_str_for_log}')
        blacklist[command_key] = {'timestamp': time.time(), 'returncode': result['returncode']}
        with open(BLACKLIST_FILE, 'w') as f:
            json.dump(blacklist, f, indent=2)
    return result

def run_test_phase() -> bool:
    """Runs the initial test suite to ensure system stability."""
    print('--- 🚀 SUPERVISOR (SAFE MODE): Starting Test Run ---')
    test_result = run_command([sys.executable, '-m', 'pytest', 'tests/unit/'], timeout=180)
    print('\n' + '=' * 70)
    print('📊 FINAL RESULT')
    print('=' * 70)
    if test_result.get('success'):
        print('✅ SUCCESS: All unit tests passed.')
        return True
    else:
        print('🔴 FAILURE: Unit tests did not pass.')
        failure_reason = test_result.get('output', 'Unknown test failure').strip()
        if test_result.get('returncode') == 124:
            reason = 'The test run timed out. A deadlock or infinite loop is likely present in the test suite.'
        else:
            reason = 'One or more tests failed.'
        print(f'   - Reason: {reason}')
        print('\n--- Full Test Output ---')
        print(failure_reason)
        print('------------------------')
        return False

def run_refactoring_and_strategy_phases():
    """Runs the analysis, refactoring, and strategic planning phases."""
    print('\n--- 🚀 SUPERVISOR: Promoting to Advanced Refactoring Cycle ---')
    status_file = run_full_refactoring_cycle(target_path=str(PROJECT_ROOT / 'src'))
    if not status_file or not status_file.exists():
        print('🟡 SUPERVISOR: Refactoring cycle did not produce a status file. Skipping strategy.')
        return
    strategic_plan = run_strategist_swarm(str(status_file))
    if not strategic_plan or not strategic_plan.get('task_plan'):
        print('🟡 SUPERVISOR: Strategist did not produce a task plan. Halting.')
        return
    run_execution_phase(strategic_plan)

def run_execution_phase(strategic_plan: dict):
    """Runs the autonomous execution phase based on the strategic plan."""
    print('\n--- 🛠️ SUPERVISOR: Promoting to Autonomous Execution Cycle ---')
    try:
        konstrukteur = Konstrukteur(project_root=PROJECT_ROOT)
        konstrukteur.execute_refactoring_plan(strategic_plan)
    except ValueError as e:
        if 'absurdly high number of files' in str(e):
            log('SUPERVISOR', f'🔴 Halting due to configuration error in a sub-agent: {e}', level='error')
            log('SUPERVISOR', '   Hint: Check the paths and ignore-patterns for tools like ScoreOptimizer.', level='info')
            sys.exit(1)
    except Exception as e:
        print(f'🔴 SUPERVISOR: An error occurred during the Konstrukteur execution phase: {e}')
        traceback.print_exc()

def check_for_updates() -> bool:
    """Check for and apply any available updates."""
    try:
        from src.updater import check_and_apply_updates
        print('\n--- 🔄 Checking for updates... ---')
        return check_and_apply_updates(VERSION, UPDATE_URL)
    except ImportError:
        print('Warning: Could not import updater module. Skipping update check.')
        return False
    except Exception as e:
        print(f'Error during update check: {e}')
        return False

def run_and_report():
    """Main function: Orchestrates the full AQUAL cycle."""
    last_update_check = 0
    update_check_file = Path('.last_update_check')
    try:
        if update_check_file.exists():
            last_update_check = float(update_check_file.read_text().strip())
        if time.time() - last_update_check > UPDATE_CHECK_INTERVAL:
            if check_for_updates():
                print('Restarting supervisor with new version...')
                os.execv(sys.executable, [sys.executable] + sys.argv)
            update_check_file.write_text(str(time.time()))
    except Exception as e:
        print(f'Warning: Failed to check for updates: {e}')
    test_success = run_test_phase()
    if test_success:
        run_refactoring_and_strategy_phases()
    print('\nCycle complete.')
if __name__ == '__main__':
    try:
        print(f'\n--- 🚀 AQUAL Supervisor v{VERSION} ---')
        run_and_report()
    except KeyboardInterrupt:
        print('\nSupervisor stopped by user.')
        sys.exit(0)
    except Exception as e:
        print(f'\n❌ SUPERVISOR FAILED: {e}')
        traceback.print_exc()
        sys.exit(1)
