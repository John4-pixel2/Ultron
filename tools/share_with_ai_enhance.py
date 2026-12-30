import os
from typing import Any, Dict

from share_with_ai import (
    PROJECT_ROOT,
    ProjectContextGatherer,
    _handle_local_file_generation,
    chat_with_groq_enhanced,
    choose_language,
)
from share_with_ai import main as main_original
from share_with_ai import settings

try:
    from debug_framework import (
        debug_print,
        handle_errors,
        init_debug_framework,
        inspect_object,
        log_api_call,
        track_performance,
    )
    debug_framework_available = True
    init_debug_framework()
    debug_print('Debug framework successfully imported', 'info')
except ImportError:
    debug_framework_available = False
    print('Warning: Debug framework not available. Running without enhanced debugging.')

    def debug_print(message, level='info'):
        if level in ['error', 'critical', 'warning']:
            print(f'[{level.upper()}] {message}')

    def track_performance(func):
        return func

    def handle_errors(func):
        return func

    def log_api_call(*args, **kwargs):
        pass

    def inspect_object(*args, **kwargs):
        pass

class ProjectContextGathererEnhanced(ProjectContextGatherer):
    """An enhanced version of the gatherer with performance and debug logging."""

    @track_performance
    @handle_errors
    def gather_context(self) -> Dict[str, Any]:
        debug_print('🔍 Gathering project context (enhanced)...', 'info')
        inspect_object(self, 'Gatherer Configuration')
        result = super().gather_context()
        debug_print(f'✅ Context gathered: {result['file_contents'].count('--- File:')} files analyzed.', 'info')
        summary = {'files_found': result['file_contents'].count('--- File:'), 'structure_lines': len(result['structure'].splitlines())}
        inspect_object(summary, 'Gathered Context Summary')
        return result

@track_performance
@handle_errors
def start_grok_chat_session_enhanced(language: str):
    """Wrapper to start an enhanced Grok chat session."""
    debug_print('🚀 Starting enhanced Grok chat session...', 'info')
    gatherer = ProjectContextGathererEnhanced(project_root=PROJECT_ROOT)
    project_analysis = {'structure': gatherer._get_project_structure()}
    inspect_object(project_analysis['structure'], 'Project Structure for Chat')
    chat_with_groq_enhanced(gatherer, project_analysis, language=language)

@track_performance
@handle_errors
def generate_local_file_enhanced():
    """Wrapper to generate a local context file with enhanced logging."""
    debug_print('📝 Starting local file generation (enhanced)...', 'info')
    gatherer = ProjectContextGathererEnhanced(project_root=PROJECT_ROOT)
    _handle_local_file_generation(gatherer, PROJECT_ROOT)

def main_enhanced():
    """Main menu for the enhanced debugging script."""
    debug_print('Starting enhanced main menu', 'info')
    choose_language()
    chosen_lang = settings.get_language()
    while True:
        print('\n--- Enhanced Debugging Menu ---')
        print('1. Discuss Project with Grok AI (Enhanced)')
        print('2. Generate Local Context File (Enhanced)')
        print("3. Run Original 'Project Guardian' Chat")
        print('4. Exit')
        choice = input('\nSelect an option (1-4): ').strip()
        if choice == '1':
            debug_print('User selected: Discuss with Grok AI (Enhanced)', 'info')
            start_grok_chat_session_enhanced(language=chosen_lang)
        elif choice == '2':
            debug_print('User selected: Generate Local Context File (Enhanced)', 'info')
            generate_local_file_enhanced()
        elif choice == '3':
            debug_print("User selected: Run Original 'Project Guardian' Chat", 'info')
            print('\n--- Starting Original Project Guardian ---')
            main_original()
            print('\n--- Returning to Enhanced Menu ---')
        elif choice == '4':
            debug_print('User selected: Exit. Shutting down.', 'info')
            print('Exiting enhanced debugger.')
            break
        else:
            print('Invalid choice. Please select 1-4.')
            debug_print(f'Invalid user choice: {choice}', 'warning')
if __name__ == '__main__':
    main_enhanced()
