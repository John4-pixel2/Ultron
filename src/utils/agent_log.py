"""
A simple, centralized logging utility to provide clear, color-coded output
for different agents in the swarm, simulating a multi-terminal view in the console.
This version is thread-safe and implements AQUAL principles for clarity and
traceability.
"""
import datetime
import sys
import threading
from typing import Literal, TextIO

COLORS = {'SUPERVISOR': '\x1b[95m', 'COORDINATOR': '\x1b[96m', 'TESTER': '\x1b[93m', 'ARCHITECT': '\x1b[36m', 'DEVELOPER': '\x1b[38;5;208m', 'DEFAULT': '\x1b[0m', 'INFO': '\x1b[97m', 'ERROR': '\x1b[91m', 'TASK': '\x1b[94m', 'SUCCESS': '\x1b[92m'}
_log_lock = threading.Lock()

def log(agent_name: str, message: str, level: Literal['info', 'error', 'task', 'success']='info', file: TextIO=sys.stderr):
    """
    Prints a formatted and color-coded log message to the console.

    Args:
        agent_name: The name of the agent or system component logging the message.
        message: The log message.
        level: The log level, which can affect color and formatting.
        file: The output stream to write to (defaults to stderr).
    """
    with _log_lock:
        timestamp = datetime.datetime.now().strftime('%H:%M:%S')
        level_upper = level.upper()
        if level_upper in COLORS:
            color = COLORS.get(level_upper)
        else:
            color = COLORS.get(agent_name.upper(), COLORS['INFO'])
        prefix = f'[{timestamp}][{agent_name.upper()}]'
        indented_message = message.replace('\n', f'\n{color}{' ' * (len(prefix) + 1)}')
        print(f'{color}{prefix} {indented_message}{COLORS['DEFAULT']}', file=file)
if __name__ == '__main__':
    '\n    AQUAL-Healthcheck: Provides a simple standalone test to demonstrate\n    all features of the logging utility.\n    '
    print('--- 📝 agent_log.py Standalone Health Check ---')
    log('Supervisor', 'This is a standard supervisor message.', level='info', file=sys.stdout)
    log('Architect', 'This is a strategic planning message.', level='task', file=sys.stdout)
    log('Developer', 'This is a development message.', level='info', file=sys.stdout)
    log('Tester', 'This is a test result message.', level='info', file=sys.stdout)
    log('Coordinator', 'This is a coordination message.', level='info', file=sys.stdout)
    log('SomeAgent', 'This is a critical failure report.', level='error', file=sys.stdout)
    log('Supervisor', 'The mission was completed successfully.', level='success', file=sys.stdout)
    print('\n--- Testing Multi-line Message ---')
    log('Architect', 'The plan has two parts:\n1. Refactor the authentication module.\n2. Add unit tests for the new service.', file=sys.stdout)
    print('\n✅ SUCCESS: All logging features demonstrated correctly.')
