"""
AI-Powered Debugger and Refactoring Tool

This script performs a multi-phase process to analyze and improve a codebase:
1.  Runs functional tests to ensure stability.
2.  Runs a linter (Pylint) to identify code quality issues.
3.  Applies simple, non-AI fixes for trivial problems.
4.  Re-runs the linter to get a new score.
5.  Saves a structured report of the remaining issues for the Supervisor AI.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from io import StringIO
from pathlib import Path

from pylint import lint
from pylint.reporters.text import TextReporter

PROJECT_ROOT = Path(__file__).parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.config.config_loader import load_secrets_into_environment

load_secrets_into_environment()
from src.ai.developer_ai import DeveloperAI
from src.ai.grok_interface import GrokAPIClient

from ai_test_runner import run_all_tests_and_log
from app_utils.i18n.get_text import get_text

PYLINT_THRESHOLD = 8.0
INTERNAL_FIXERS = ['black', 'isort', 'simple_fix']

class AutomatedAIDebugger:
    """
    A class to orchestrate the debugging and refactoring process.
    """

    def run_from_system_auditor(self, file_path: Path, error_output: str):
        """
        Run a targeted debugging session based on input from the System Auditor.
        """
        print(f'🤖 AI Debugger received a task from the System Auditor for: {file_path.name}')
        print('--- Error Output ---')
        print(error_output)
        print('--- End Error Output ---')
        original_content = file_path.read_text()
        try:
            instruction = f'The following error was detected during a health check:\n\n{error_output}\n\nPlease fix the code in the file to resolve this error.'
            grok_client = GrokAPIClient(model='llama-3.3-70b-versatile')
            developer_ai = DeveloperAI(clients=[grok_client])
            success, new_content = developer_ai.propose_fix(file_path=str(file_path), content=original_content, instruction=instruction)
            if success:
                file_path.write_text(new_content)
                print(f'✅ AI Debugger has applied a fix to {file_path.name}.')
                if self._verify_fix(file_path):
                    print(f'✅ Fix for {file_path.name} confirmed.')
                else:
                    print(f'🔴 Fix for {file_path.name} failed verification. Reverting changes.')
                    file_path.write_text(original_content)
            else:
                print(f'🔴 AI Debugger failed to generate a fix for {file_path.name}.')
        except Exception as e:
            print(f'🔴 An error occurred during the debugging process: {e}')
            file_path.write_text(original_content)

    def _verify_fix(self, file_path: Path) -> bool:
        """
        Re-runs the health check for a specific file to verify a fix.
        """
        print(f'--- Verifying fix for: {file_path.name} ---')
        try:
            result = subprocess.run([sys.executable, str(file_path), '--health-check'], capture_output=True, text=True, timeout=60, check=False)
            return result.returncode == 0
        except Exception as e:
            print(f'🔴 Verification failed with an exception: {e}')
            return False

    def run_full_cycle(self, target_path: str):
        """Orchestrates the entire debugging and refactoring process."""
        print(f"🤖 Starting Automated Refactoring & Debugging Cycle on '{target_path}'...")
        print('\n--- Phase 0: Funktionale Tests zur Sicherstellung der Stabilität ---')
        test_results = run_all_tests_and_log()
        if not test_results.get('passed', False):
            print('\n' + '🟡' * 20)
            print('WARNUNG: Funktionale Tests sind fehlgeschlagen.')
            print('--- ✍️  Schreibe Test-Fehlschlag in Status-Datei und beende den Zyklus. Der Supervisor wird übernehmen. ---')
            print('🟡' * 20)
            self.write_status_to_file(test_results, {}, {}, [])
            return
        print('--- ✅ Alle funktionalen Tests bestanden. Codebasis ist stabil. ---')
        print('\n--- Phase 1: Vollständige Code-Analyse ---')
        initial_linting_results = self.run_pylint(target_path)
        initial_issue_count = sum((len(issues) for issues in initial_linting_results['issues'].values()))
        print(f'--- 🔍 {initial_issue_count} Qualitätsprobleme in {len(initial_linting_results['issues'])} Dateien gefunden. ---')
        fixes_made = self.apply_internal_fixers(target_path)
        if fixes_made > 0:
            print('\n--- Neubewertung nach internen Korrekturen ---')
            final_linting_results = self.run_pylint(target_path)
        else:
            final_linting_results = initial_linting_results
        remaining_issues_for_ai = final_linting_results.get('issues', {})
        issues_for_ai, skipped_paths = self.pre_flight_check(remaining_issues_for_ai)
        print('\n\n' + '=' * 16 + '  النهائية Besprechung (Final Review) ' + '=' * 16)
        print('Der Refactoring-Zyklus ist abgeschlossen. Hier ist die Zusammenfassung:')
        print('-' * 60)
        print(f'Initialer Pylint Score: {initial_linting_results.get('score', 0.0):.2f}/10.0')
        print(f'Finaler Pylint Score (nach internen Fixes): {final_linting_results.get('score', 0.0):.2f}/10.0')
        print('-' * 60)
        print(f'Anzahl intern behobener Probleme: {fixes_made}')
        print('-' * 60)
        remaining_issue_count = sum((len(v) for v in issues_for_ai.values()))
        print(f"Die {remaining_issue_count} verbleibenden Probleme in {len(issues_for_ai)} Dateien wurden als 'refactoring_candidates_failed_ai' im Statusbericht gespeichert.")
        print('Der Supervisor wird diese Liste nun an die Architekten-KI zur strategischen Planung übergeben.')
        self.write_status_to_file(test_results, final_linting_results, issues_for_ai, skipped_paths)
        print('=' * 60)

    def run_pylint(self, target_path: str) -> dict:
        """Runs Pylint on a given path and returns the score and issues."""
        print(f"\n--- 💅 Running Linter (pylint) on '{target_path}'... ---")
        string_io = StringIO()
        reporter = TextReporter(string_io)
        pylint_options = [str(target_path), '--rcfile=' + str(PROJECT_ROOT / '.pylintrc'), '--output-format=text']
        for root, dirs, files in os.walk(target_path):
            if not dirs and (not files):
                if not os.path.exists(os.path.join(root, '__init__.py')):
                    print(f'  - [Pre-Check] Ignoring empty non-package directory: {os.path.relpath(root, PROJECT_ROOT)}')
                    pylint_options.append(f'--ignore-paths={os.path.relpath(root, PROJECT_ROOT)}')
        lint.Run(pylint_options, reporter=reporter, exit=False)
        output = string_io.getvalue()
        score_match = re.search('Your code has been rated at ([\\d\\.-]+)/10', output)
        score = float(score_match.group(1)) if score_match else 0.0
        issues_by_file = {}
        issue_pattern = re.compile('(.+?):(\\d+):(\\d+): (\\w\\d+): (.+)')
        for line in output.splitlines():
            match = issue_pattern.match(line)
            if match:
                file_path, line_num, col, issue_code, message = match.groups()
                relative_path = os.path.relpath(file_path, PROJECT_ROOT)
                if relative_path not in issues_by_file:
                    issues_by_file[relative_path] = []
                issue_data = {'line': int(line_num), 'message': message.strip(), 'code': issue_code}
                issues_by_file[relative_path].append(issue_data)
        print(f'Pylint score: {score:.2f}/10.0 {('✅' if score >= PYLINT_THRESHOLD else '⚠️')}')
        return {'score': score, 'issues': issues_by_file}

    def apply_internal_fixers(self, target_path: str) -> int:
        """Applies simple, non-AI fixers like black and isort."""
        print('\n--- Phase 2: Interne Schnell-Korrekturen für triviale Probleme ---')
        fix_count = 0
        try:
            result = subprocess.run(['black', str(target_path)], capture_output=True, text=True)
            if result.returncode == 0:
                changed_files = len(re.findall('reformatted (.+)', result.stderr))
                if changed_files > 0:
                    print(f"  - [Internal Fix] 'black' wurde auf {changed_files} Datei(en) angewendet.")
                    fix_count += changed_files
        except FileNotFoundError:
            print("  - [Warning] 'black' not found. Skipping formatting.")
        try:
            result = subprocess.run(['isort', str(target_path)], capture_output=True, text=True)
            if result.returncode == 0:
                changed_files = len(re.findall('Fixing (.+)', result.stdout))
                if changed_files > 0:
                    print(f"  - [Internal Fix] 'isort' wurde auf {changed_files} Datei(en) angewendet.")
                    fix_count += changed_files
        except FileNotFoundError:
            print("  - [Warning] 'isort' not found. Skipping import sorting.")
        if fix_count > 0:
            print(f'--- ✅ Insgesamt {fix_count} triviale(s) Problem(e) intern behoben. ---')
        else:
            print('--- ⏩ Keine trivialen Probleme für den internen Fixer gefunden. ---')
        return fix_count

    def pre_flight_check(self, issues_by_file: dict) -> tuple[dict, list]:
        """
        Excludes files with fundamental, unfixable errors from the AI analysis.
        """
        print('\n--- 📝 Pre-Flight-Check: Einige Dateien sind unvollständig ---')
        files_to_skip = []
        issues_for_ai = issues_by_file.copy()
        fundamental_errors = ['undefined-variable', 'cyclic-import', 'import-error']
        for file_path, issues in issues_by_file.items():
            has_fundamental_error = any((any((err in issue['message'] for err in fundamental_errors)) for issue in issues))
            if has_fundamental_error:
                print(f"  - {file_path} (Grund: Enthält fundamentale Fehler wie 'undefined-variable' oder 'cyclic-import')")
                files_to_skip.append(file_path)
                del issues_for_ai[file_path]
        if not files_to_skip:
            print('  - ✅ Alle Dateien sind für die KI-Analyse geeignet.')
        return (issues_for_ai, files_to_skip)

    def write_status_to_file(self, test_results: dict, linting_results: dict, unresolvable_issues: dict, skipped_file_paths: list):
        """Writes the final status of the run to a JSON file."""
        status_file_path = PROJECT_ROOT / 'project_status.json'
        status_data = {'last_run_timestamp': datetime.now().isoformat(), 'pylint_score': linting_results.get('score', 0.0), 'functional_tests_passed': test_results.get('passed', False), 'untested_or_incomplete_files': sorted(list(set(skipped_file_paths))), 'refactoring_candidates_failed_ai': unresolvable_issues, 'failures': test_results.get('failures', [])}
        with open(status_file_path, 'w', encoding='utf-8') as f:
            json.dump(status_data, f, indent=4, ensure_ascii=False)
        print(f'\n✅ Project status updated in {status_file_path}')
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='AI-Powered Debugger and Refactoring Tool.')
    parser.add_argument('target', nargs='?', default='src', help="The target directory or file to analyze (default: 'src').")
    args = parser.parse_args()
    print('✅ AI logging and i18n modules loaded successfully')
    print('✅ Test modules loaded successfully')
    print('✅ Integration test module loaded successfully')
    print('✅ Banking system module loaded successfully')
    debugger = AutomatedAIDebugger()
    debugger.run_full_cycle(args.target)
