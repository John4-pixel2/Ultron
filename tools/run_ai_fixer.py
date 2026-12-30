"""
AI-Powered Code Fixer
Automatically fixes code issues using AI assistance with enhanced error handling and validation.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
from src.ai.design_reviewer import DesignReviewer
from src.ai.developer_ai import DeveloperAI
from src.ai.prompt_enhancer import PromptEnhancer


class AICodeFixer:
    """Enhanced AI-powered code fixing with validation and safety checks"""

    def __init__(self):
        self.dev_ai = DeveloperAI()
        self.reviewer = DesignReviewer()
        self.prompt_enhancer = PromptEnhancer()
        self.stats = {'files_processed': 0, 'fixes_applied': 0, 'fixes_failed': 0, 'validation_errors': 0}
        self.safety_mode = True

    def run_pylint(self, file_path: str) -> tuple[bool, str]:
        """
        Run pylint on a file and return the results.

        Returns:
            tuple: (success, output) where success indicates if pylint ran without critical errors
        """
        try:
            result = subprocess.run(['pylint', file_path, '--output-format=text'], capture_output=True, text=True, timeout=60)
            if result.returncode <= 0:
                return (True, result.stdout)
            else:
                return (False, result.stderr)
        except subprocess.TimeoutExpired:
            return (False, f'Pylint timed out after 60 seconds for {file_path}')
        except FileNotFoundError:
            return (False, 'Pylint not found. Please install it with: pip install pylint')
        except Exception as e:
            return (False, f'Error running pylint: {e}')

    def validate_fix_safety(self, original_code: str, fixed_code: str, file_path: str) -> tuple[bool, str]:
        """
        Validates the safety of a code change

        Args:
            original_code: Original code
            fixed_code: Changed code
            file_path: Path to the file

        Returns:
            tuple: (is_safe, reason)
        """
        if not self.safety_mode:
            return (True, 'Safety mode disabled')
        original_lines = len(original_code.splitlines())
        fixed_lines = len(fixed_code.splitlines())
        if abs(original_lines - fixed_lines) > original_lines * 0.5:
            return (False, f'Too many lines changed: {original_lines} -> {fixed_lines}')
        original_imports = set((line.strip() for line in original_code.splitlines() if line.strip().startswith(('import ', 'from '))))
        fixed_imports = set((line.strip() for line in fixed_code.splitlines() if line.strip().startswith(('import ', 'from '))))
        removed_imports = original_imports - fixed_imports
        if len(removed_imports) > 2:
            return (False, f'Too many imports removed: {removed_imports}')
        import re
        original_defs = set(re.findall('^(def|class)\\s+(\\w+)', original_code, re.MULTILINE))
        fixed_defs = set(re.findall('^(def|class)\\s+(\\w+)', fixed_code, re.MULTILINE))
        removed_defs = original_defs - fixed_defs
        if removed_defs:
            return (False, f'Functions/classes removed: {removed_defs}')
        return (True, 'Changes appear safe')

    def fix_file(self, file_path: str) -> bool:
        """
        Attempt to fix a single Python file using AI assistance.

        Returns:
            bool: True if fixes were successfully applied
        """
        print(f'\n🔧 Processing: {file_path}')
        self.stats['files_processed'] += 1
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                original_code = f.read()
        except Exception as e:
            print(f'🔴 Error reading {file_path}: {e}')
            return False
        pylint_success, pylint_output = self.run_pylint(file_path)
        if not pylint_success:
            print(f'🔴 Pylint failed: {pylint_output}')
            self.stats['validation_errors'] += 1
            return False
        if 'Your code has been rated at 10.00/10' in pylint_output:
            print(f'✅ {file_path} is already perfect!')
            return True
        print(f'📋 Issues found in {file_path}:')
        issue_lines = pylint_output.split('\n')
        for line in issue_lines[:5]:
            if line.strip():
                print(f'  - {line}')
        if len(issue_lines) > 5:
            print(f'  ... and {len(issue_lines) - 5} more issues')
        enhanced_instruction = self.prompt_enhancer.enhance_prompt(f'Fix the following pylint issues in this Python file: {pylint_output}', enhancement_type='specificity', language='en')
        success, result = self.dev_ai.propose_fix(file_path, original_code, enhanced_instruction)
        if not success:
            print(f'🔴 AI failed to propose a fix: {result}')
            self.stats['fixes_failed'] += 1
            return False
        fixed_code = result
        is_safe, safety_reason = self.validate_fix_safety(original_code, fixed_code, file_path)
        if not is_safe:
            print(f'🛡️ Safety check failed: {safety_reason}')
            print('🔴 Fix rejected for safety reasons')
            self.stats['fixes_failed'] += 1
            return False
        temp_file = file_path + '.temp'
        try:
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(fixed_code)
            validation_success, validation_output = self.run_pylint(temp_file)
            if not validation_success:
                print(f'🔴 Validation failed: {validation_output}')
                self.stats['validation_errors'] += 1
                return False
            original_issues = len([line for line in pylint_output.split('\n') if ':' in line and ('error' in line.lower() or 'warning' in line.lower())])
            fixed_issues = len([line for line in validation_output.split('\n') if ':' in line and ('error' in line.lower() or 'warning' in line.lower())])
            if fixed_issues >= original_issues:
                print(f"🔴 Fix didn't improve the code (issues: {original_issues} -> {fixed_issues})")
                self.stats['fixes_failed'] += 1
                return False
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(fixed_code)
            print(f'✅ Fix applied successfully! Issues reduced: {original_issues} -> {fixed_issues}')
            self.stats['fixes_applied'] += 1
            return True
        except Exception as e:
            print(f'🔴 Error during validation: {e}')
            self.stats['validation_errors'] += 1
            return False
        finally:
            if os.path.exists(temp_file):
                os.remove(temp_file)

    def print_summary(self):
        """Prints a summary of processing statistics"""
        print('\n' + '=' * 50)
        print('📊 PROCESSING SUMMARY')
        print('=' * 50)
        print(f'Files processed: {self.stats['files_processed']}')
        print(f'Fixes applied: {self.stats['fixes_applied']}')
        print(f'Fixes failed: {self.stats['fixes_failed']}')
        print(f'Validation errors: {self.stats['validation_errors']}')
        if self.stats['files_processed'] > 0:
            success_rate = self.stats['fixes_applied'] / self.stats['files_processed'] * 100
            print(f'Success rate: {success_rate:.1f}%')
        print('=' * 50)

    def run(self, target_paths: list[str]=None):
        """
        Main entry point for the AI code fixer.

        Args:
            target_paths: List of specific files/directories to process
        """
        if not self.dev_ai.is_available():
            print('🔴 AI client is not available. Please check your GROQ_API_KEY.')
            return
        print('🤖 AI Code Fixer Starting...')
        print(f'🛡️ Safety mode: {('ON' if self.safety_mode else 'OFF')}')
        if target_paths:
            files_to_process = []
            for path in target_paths:
                if os.path.isfile(path) and path.endswith('.py'):
                    files_to_process.append(path)
                elif os.path.isdir(path):
                    for root, dirs, files in os.walk(path):
                        for file in files:
                            if file.endswith('.py'):
                                files_to_process.append(os.path.join(root, file))
        else:
            src_dir = project_root / 'src'
            files_to_process = list(src_dir.rglob('*.py'))
        if not files_to_process:
            print('🔴 No Python files found to process.')
            return
        print(f'📁 Found {len(files_to_process)} Python files to process')
        for file_path in files_to_process:
            try:
                self.fix_file(str(file_path))
            except KeyboardInterrupt:
                print('\n🛑 Process interrupted by user')
                break
            except Exception as e:
                print(f'🔴 Unexpected error processing {file_path}: {e}')
                continue
        self.print_summary()

def main():
    """Main function with command line argument support"""
    import argparse
    parser = argparse.ArgumentParser(description='AI-powered Python code fixer')
    parser.add_argument('paths', nargs='*', help='Specific files or directories to process')
    parser.add_argument('--no-safety', action='store_true', help='Disable safety checks')
    parser.add_argument('--stats-only', action='store_true', help='Only show statistics')
    args = parser.parse_args()
    fixer = AICodeFixer()
    if args.no_safety:
        fixer.safety_mode = False
        print('⚠️ Safety mode disabled - use with caution!')
    if args.stats_only:
        fixer.print_summary()
        return
    fixer.run(args.paths)
if __name__ == '__main__':
    main()
