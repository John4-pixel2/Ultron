"""
AQUAL Core Utility: The Safe, Streaming Command Executor.
This module is now integrated with the AQUAL Wisdom database to log all
experiments.
"""
import json
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Dict, List

from src.utils.aqual_wisdom import initialize_wisdom_db, log_experiment

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
BLACKLIST_FILE = PROJECT_ROOT / '.aqual_blacklist.json'
DEFAULT_FILTER_PATTERNS = ['[Pre-Check] Ignoring empty package directory', 'DeprecationWarning: The `gotrue` package is deprecated']

def load_blacklist() -> Dict:
    if not BLACKLIST_FILE.exists():
        return {}
    try:
        with open(BLACKLIST_FILE, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}

def add_to_blacklist(command_key: str, returncode: int):
    blacklist = load_blacklist()
    blacklist[command_key] = {'timestamp': time.time(), 'returncode': returncode}
    with open(BLACKLIST_FILE, 'w') as f:
        json.dump(blacklist, f, indent=2)

def run_command(command: List[str], timeout: int, filter_log_patterns: List[str]=None, process_description: str='Processing') -> Dict:
    """
    Runs a command and logs the entire operation as an experiment in the
    AQUAL Wisdom database.
    """
    start_time = time.time()
    command_key = ' '.join(command)
    blacklist = load_blacklist()
    if command_key in blacklist and time.time() - blacklist[command_key]['timestamp'] < 3600:
        print(f'⚠️ SKIPPING: Command is on the failure-blacklist: {' '.join(command[:4])}...')
        result = {'success': False, 'output': 'Skipped due to previous failure', 'returncode': -1, 'skipped': True}
        log_experiment(agent='SafeExecutor', experiment_type='COMMAND_EXECUTION', hypothesis=f'Run command: {command_key}', outcome_success=False, outcome_details={'reason': 'Skipped due to blacklist', 'command': command}, duration_ms=(time.time() - start_time) * 1000)
        return result
    try:
        all_filters = DEFAULT_FILTER_PATTERNS + (filter_log_patterns or [])
        command_str_for_log = ' '.join(command[:4]) + ('...' if len(command) > 4 else '')
        print(f'🚀 Running: {command_str_for_log} (timeout: {timeout}s)')
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=PROJECT_ROOT, bufsize=1) as process:
            stdout_lines, stderr_lines = ([], [])

            def stream_reader(pipe, output_list, prefix):
                try:
                    for line in iter(pipe.readline, ''):
                        output_list.append(line)
                finally:
                    pipe.close()
            stdout_thread = threading.Thread(target=stream_reader, args=(process.stdout, stdout_lines, 'STDOUT'))
            stderr_thread = threading.Thread(target=stream_reader, args=(process.stderr, stderr_lines, 'STDERR'))
            stdout_thread.start()
            stderr_thread.start()
            process.wait(timeout=timeout)
            stdout_thread.join()
            stderr_thread.join()
            result = {'success': process.returncode == 0, 'output': ''.join(stdout_lines), 'error_output': ''.join(stderr_lines), 'returncode': process.returncode}
    except subprocess.TimeoutExpired:
        if 'process' in locals() and process.poll() is None:
            process.kill()
            process.communicate()
        result = {'success': False, 'output': f'\nCommand timed out after {timeout} seconds', 'returncode': 124}
    except Exception as e:
        result = {'success': False, 'output': f'Command failed: {e}', 'returncode': 1}
    duration_ms = (time.time() - start_time) * 1000
    if not result.get('success') and (not result.get('skipped')):
        print(f'   [LEARN] Command failed. Adding to blacklist: {command_str_for_log}')
        add_to_blacklist(command_key, result['returncode'])
    log_experiment(agent='SafeExecutor', experiment_type='COMMAND_EXECUTION', hypothesis=f"Execute command '{' '.join(command)}' successfully.", outcome_success=result['success'], outcome_details={'command': command, 'returncode': result['returncode'], 'output': result.get('output', ''), 'error_output': result.get('error_output', '')}, duration_ms=duration_ms)
    return result
initialize_wisdom_db()
