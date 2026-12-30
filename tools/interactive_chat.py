"""
An interactive command-line tool for chatting with an AI model.

This tool provides two modes:
1.  Creative Chat: A general-purpose conversation without project context.
2.  Project Guardian: A chat mode where the AI has full context of the
    current project, including file structures and the ability to use tools.
"""
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
from src.ai.agent_factory import AgentFactory
from src.config.user_config import get_user_config, set_user_config
from src.utils.file_utils import get_file_content_with_line_numbers, get_project_files

PROJECT_ROOT = project_root.resolve()

def get_project_structure(directory: str='.') -> str:
    """Returns a string representing the directory structure of the project."""
    try:
        return json.dumps(get_project_files(PROJECT_ROOT / directory), indent=2)
    except Exception as e:
        return f'Error getting project structure: {e}'

def read_file_content(file_path: str) -> str:
    """Reads the content of a specific file and returns it with line numbers."""
    return get_file_content_with_line_numbers(PROJECT_ROOT / file_path)

def get_user_input(language: str) -> str:
    """Gets user input, handling multiline input and exit commands."""
    if language == 'Deutsch':
        prompt_text = "\nSie (oder 'fertig' zum Senden, 'exit' zum Beenden): "
        print('Geben Sie Ihre Nachricht ein. Drücken Sie zweimal die Eingabetaste, um zu senden.')
    else:
        prompt_text = "\nYou (or 'done' to send, 'exit' to quit): "
        print('Enter your message. Press Enter twice to send.')
    lines = []
    print(prompt_text, end='')
    while True:
        line = input()
        if line.lower() in ['done', 'fertig', '']:
            break
        if line.lower() in ['exit', 'quit', 'beenden']:
            return 'exit'
        lines.append(line)
    return '\n'.join(lines)

def print_ai_response(response: str, language: str):
    """Prints the AI's response with a label."""
    label = 'Projekt-Wächter' if language == 'Deutsch' else 'Project Guardian'
    print(f'\n> {label}:\n{response}')

def call_ai_with_retry(client: Any, history: List[Dict[str, str]]) -> Dict[str, Any]:
    """Uses the standardized client interface to call the AI."""
    system_prompt = next((m['content'] for m in history if m['role'] == 'system'), 'You are a helpful assistant.')
    user_prompt = history[-1]['content']
    response = client.get_text_response(system_prompt, user_prompt)
    if response.get('success'):
        return {'success': True, 'content': response['content']}
    else:
        return {'success': False, 'error': response.get('error', 'Unknown API error')}

def get_system_message(language: str, use_tools: bool) -> str:
    """Constructs the system message based on language and mode."""
    if language == 'Deutsch':
        base_prompt = "Du bist 'Projekt-Wächter', ein Weltklasse-Softwareentwicklungs-Assistent. Sei gründlich, präzise und hilfsbereit."
        if use_tools:
            base_prompt += '\nDu hast Zugriff auf Werkzeuge, um die Projektstruktur zu analysieren und Dateien zu lesen. Nutze sie, um genaue Antworten zu geben.'
    else:
        base_prompt = "You are 'Project Guardian', a world-class software engineering assistant. Be thorough, precise, and helpful."
        if use_tools:
            base_prompt += '\nYou have access to tools to analyze the project structure and read files. Use them to provide accurate answers.'
    return base_prompt

def run_chat_session(client: Any, language: str, mode: str):
    """Main loop for a chat session."""
    use_tools = mode == 'guardian'
    system_message = get_system_message(language, use_tools)
    chat_history: List[Dict[str, str]] = [{'role': 'system', 'content': system_message}]
    print(f'--- {mode.replace('_', ' ').title()} ({('Mit' if language == 'Deutsch' else 'With')} Projekt-Kontext) ---')
    while True:
        user_input = get_user_input(language).strip()
        if user_input.lower() == 'exit':
            break
        if not user_input:
            continue
        chat_history.append({'role': 'user', 'content': user_input})
        print('KI denkt nach...')
        completion = call_ai_with_retry(client, chat_history)
        if completion and completion.get('success'):
            ai_response_content = completion.get('content')
            print_ai_response(ai_response_content, language)
            chat_history.append({'role': 'assistant', 'content': ai_response_content})
        else:
            error_message = f'[API FEHLER] {completion.get('error', 'Unbekannter Fehler')}\nEntschuldigung, da ist etwas schiefgelaufen.'
            print_ai_response(error_message, language)
            if chat_history and chat_history[-1]['role'] == 'user':
                chat_history.pop()

def main():
    """Main function to set up and run the chat tool."""
    load_dotenv()
    user_config = get_user_config()
    language = user_config.get('language', 'English')
    print('Select a language:')
    print('1. English')
    print('2. Deutsch')
    choice = input('Enter your choice (1): ')
    if choice == '2':
        language = 'Deutsch'
    else:
        language = 'English'
    set_user_config({'language': language})
    print(f'Language set to {language}.')
    if language == 'Deutsch':
        print('\nWählen Sie einen Modus:')
        print('1. Kreativer Chat (Ohne Projekt-Kontext)')
        print('2. Projekt-Wächter (Voller Kontext & Werkzeuge)')
        mode_choice = input('Auswahl (2): ')
    else:
        print('\nSelect a mode:')
        print('1. Creative Chat (No Project Context)')
        print('2. Project Guardian (Full Context & Tools)')
        mode_choice = input('Choice (2): ')
    mode = 'guardian' if mode_choice != '1' else 'creative'
    print('\n--- Initialisiere KI-Verbindung... ---')
    factory = AgentFactory()
    verified_client = factory.get_best_client()
    if not verified_client or 'FallbackClient' in verified_client.__class__.__name__:
        print('\n🔴 Keine funktionierenden KI-Clients gefunden. Das Chat-Tool kann nicht gestartet werden.')
        print('   Bitte überprüfen Sie Ihre API-Schlüssel in der .env-Datei.')
        return
    print(f'✅ Besten verfügbaren Client gefunden: {verified_client.__class__.__name__}')
    run_chat_session(verified_client, language, mode)
if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\n\n🛑 Chat beendet.')
    except Exception as e:
        print(f'\n\n🔴 Ein unerwarteter Fehler ist aufgetreten: {e}')
