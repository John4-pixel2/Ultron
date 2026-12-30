"""
System Auditor Agent

This agent is responsible for automated self-discovery and documentation.
It scans the codebase for AQUAL-Healthcheck scripts, executes them, and
generates a system-wide status report. This prevents "knowledge drift"
and ensures all components (human and AI) have a shared, accurate
understanding of the system's current state.
"""
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

from src.ai.run_ai_debugger import AutomatedAIDebugger
from src.utils.agent_log import log

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()

class SystemAuditorAgent:
    """An agent that validates the health of all major system components."""

    def discover_and_run_health_checks(self, directory: str='src/ai') -> List[Dict[str, Any]]:
        """
        Discovers and runs all AQUAL-Healthcheck scripts in the specified directory.
        """
        log('SystemAuditor', f'Discovering AQUAL-Healthcheck scripts in {directory}...')
        scan_dir = PROJECT_ROOT / directory
        health_check_files = []
        for f in scan_dir.glob('*.py'):
            if '__init__' not in f.name and f.name != 'system_auditor_agent.py':
                try:
                    if 'AQUAL-Healthcheck' in f.read_text():
                        health_check_files.append(f)
                except Exception:
                    continue
        results = []
        for file_path in health_check_files:
            log('SystemAuditor', f'Running health check for: {file_path.name}')
            try:
                result = subprocess.run([sys.executable, str(file_path), '--health-check'], capture_output=True, text=True, timeout=60, check=False)
                success = result.returncode == 0
                output = result.stdout + result.stderr
                results.append({'component': file_path.name, 'success': success, 'output': output})
                if not success:
                    self._trigger_debugging_workflow(file_path, output)
            except Exception as e:
                results.append({'component': file_path.name, 'success': False, 'output': f'Health check crashed: {e}'})
        return results

    def _trigger_debugging_workflow(self, file_path: Path, error_output: str):
        """
        Triggers the Automated AI Debugger to analyze and fix a failed component.
        """
        log('SystemAuditor', f'Delegating failed component {file_path.name} to AI Debugger.')
        debugger = AutomatedAIDebugger()
        debugger.run_from_system_auditor(file_path, error_output)
if __name__ == '__main__':
    '\n    AQUAL-Healthcheck: Provides a simple standalone test to verify that the\n    SystemAuditorAgent can discover and run health checks on the framework.\n    '
    print('--- 💻 SystemAuditorAgent Standalone Health Check ---')
    try:
        auditor = SystemAuditorAgent()
        report = auditor.discover_and_run_health_checks()
        print('\n--- System Health Report ---')
        HAS_FAILURES = False
        for result in report:
            STATUS = '✅' if result['success'] else '🔴'
            print(f'{STATUS} {result['component']}')
            if not result['success']:
                HAS_FAILURES = True
                print(f'  Output:\n{result['output']}')
        if HAS_FAILURES:
            print('\n🔴 FAILED: Some system health checks failed.')
            sys.exit(1)
        else:
            print('\n✅ SUCCESS: System audit completed.')
    except Exception as e:
        print(f'🔴 FAILED: An unexpected error occurred during the health check: {e}')
        sys.exit(1)
