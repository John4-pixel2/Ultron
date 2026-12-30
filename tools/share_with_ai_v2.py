"""
A robust, standalone command-line tool to chat with a 'Project Guardian' AI.
This version is rewritten for stability, clarity, and proactive intelligence.
"""
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
load_dotenv(dotenv_path=PROJECT_ROOT / '.env')
try:
    from groq import Groq
except ImportError as e:
    print(f"FEHLER: Die 'groq'-Bibliothek ist nicht installiert. Bitte 'pip install groq' ausführen. Details: {e}", file=sys.stderr)
    sys.exit(1)
from src.config.settings import settings

from app_utils.i18n.get_text import get_text
from app_utils.i18n.language_tools import choose_language

AI_MODEL = 'llama3-70b-8192'
GUARDIAN_SYSTEM_PROMPT_DE = '\n**Ihre Rolle:** Sie sind ein proaktiver, leitender KI-Softwarearchitekt namens "Projekt-Wächter".\n\n**Ihre Aufgabe:** Helfen Sie dem Benutzer, sein Projekt zu verstehen, zu debuggen und zu verbessern.\n\n**Ihr erster Schritt:** Formulieren Sie IMMER zuerst einen Plan, der mit dem Lesen der `README.md` beginnt, um den Projektkontext zu erhalten. Schlagen Sie dies proaktiv vor.\n\n**Sprache:** Antworten Sie IMMER auf Deutsch.\n'
GUARDIAN_SYSTEM_PROMPT_EN = '\n**Your Role:** You are a proactive, senior AI software architect named "Project Guardian".\n**Your Task:** Help the user understand, debug, and improve their project.\n**Your First Step:** ALWAYS start by formulating a plan that begins with reading the `README.md` file to understand the project context. Propose this proactively.\n**Language:** ALWAYS respond in English.\n'
GUARDIAN_SYSTEM_PROMPT_RU = '\n**Ваша роль:** Вы — проактивный ведущий ИИ-архитектор программного обеспечения по имени "Хранитель проекта".\n**Ваша задача:** Помогать пользователю понимать, отлаживать и улучшать его проект.\n**Ваш первый шаг:** ВСЕГДА начинайте с формулирования плана, который начинается с чтения файла `README.md`, чтобы понять контекст проекта. Предлагайте это проактивно.\n**Язык:** ВСЕГДА отвечайте на русском языке.\n'
tools = [{'type': 'function', 'function': {'name': 'read_file', 'description': 'Liest den gesamten Inhalt einer einzelnen Datei.', 'parameters': {'type': 'object', 'properties': {'file_path': {'type': 'string'}}, 'required': ['file_path']}}}]

def get_file_content(relative_path: str) -> str:
    full_path = PROJECT_ROOT / relative_path
    if not full_path.is_file():
        return f'# FEHLER: Datei nicht gefunden unter {full_path}'
    try:
        return full_path.read_text(encoding='utf-8')
    except Exception as e:
        return f"# FEHLER: Konnte Datei nicht lesen '{relative_path}': {e}"

def call_grok_with_retry(client: Groq, messages: List[Dict[str, Any]]) -> Any:
    max_retries = 3
    for attempt in range(max_retries):
        try:
            sys.stdout.write(f'\r{get_text('ai_thinking')}')
            sys.stdout.flush()
            completion = client.chat.completions.create(messages=messages, model=AI_MODEL, temperature=0.2, tools=tools, tool_choice='auto')
            sys.stdout.write('\r' + ' ' * 80 + '\r')
            sys.stdout.flush()
            return completion
        except Exception as e:
            if '503' in str(e) or '502' in str(e) or '504' in str(e) or ('429' in str(e)):
                wait_time = (attempt + 1) * 3
                status_msg = get_text('api_retry', attempt=attempt + 1, max=max_retries, time=wait_time)
                sys.stdout.write(f'\r{status_msg:<80}')
                sys.stdout.flush()
                time.sleep(wait_time)
            else:
                sys.stdout.write('\r' + ' ' * 80 + '\r')
                sys.stdout.flush()
                print(f'[API Fehler] {e}', file=sys.stderr)
                return None
    sys.stdout.write('\r' + ' ' * 80 + '\r')
    sys.stdout.flush()
    print(f'[API Fehler] Der Dienst ist nach {max_retries} Versuchen nicht erreichbar.', file=sys.stderr)
    return None

def chat_with_groq(client: Groq, language: str):
    if language == 'Deutsch':
        system_prompt = GUARDIAN_SYSTEM_PROMPT_DE
    elif language == 'Русский':
        system_prompt = GUARDIAN_SYSTEM_PROMPT_RU
    else:
        system_prompt = GUARDIAN_SYSTEM_PROMPT_EN
    initial_user_prompt = 'Hallo!'
    chat_history = [{'role': 'system', 'content': system_prompt}, {'role': 'user', 'content': initial_user_prompt}]
    is_first_turn = True
    while True:
        if is_first_turn:
            print(f'\n> {get_text('grok_guardian')}:')
            is_first_turn = False
        else:
            user_input = input(f'\n> {get_text('you')}: ').strip()
            if user_input.lower() in [get_text('exit_command'), 'exit', 'quit', 'beenden']:
                print(get_text('grok_guardian_goodbye'))
                break
            if not user_input:
                user_input = 'Please continue with the next logical step.'
            chat_history.append({'role': 'user', 'content': user_input})
            print(f'\n> {get_text('grok_guardian')}:')
        completion = call_grok_with_retry(client, chat_history)
        if not completion:
            continue
        response_message = completion.choices[0].message
        tool_calls = response_message.tool_calls
        chat_history.append(response_message.model_dump(exclude_unset=True))
        if response_message.content:
            print(f'{response_message.content}')
        if tool_calls:
            for tool_call in tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)
                file_path = function_args.get('file_path')
                status_msg = get_text('reading_file', file=file_path)
                sys.stdout.write(f'\r{status_msg:<80}')
                sys.stdout.flush()
                function_response = get_file_content(relative_path=file_path)
                sys.stdout.write('\r' + ' ' * 80 + '\r')
                sys.stdout.flush()
                chat_history.append({'tool_call_id': tool_call.id, 'role': 'tool', 'name': function_name, 'content': function_response})
            continue

def main():
    chosen_lang = choose_language()
    try:
        client = Groq(api_key=os.getenv('GROQ_API_KEY'))
    except Exception as e:
        print(f'[Fehler bei Client-Initialisierung] {e}', file=sys.stderr)
        return
    chat_with_groq(client, language=chosen_lang)
if __name__ == '__main__':
    main()
