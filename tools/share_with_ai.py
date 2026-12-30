"""
An interactive command-line tool for chatting with an AI model.
"""
import json
import os
import re
import sys
import threading
import time
import traceback
from pathlib import Path
from typing import Any, Dict, List, Optional

project_root_path = Path(__file__).parent.parent
sys.path.insert(0, str(project_root_path))
PROJECT_ROOT = project_root_path.resolve()
from src.utils.aqual_wisdom import log_api_key_status, log_error


def get_project_structure(directory: str='.') -> str:
    from src.utils.file_utils import get_project_files
    try:
        return json.dumps(get_project_files(PROJECT_ROOT / directory), indent=2)
    except Exception as e:
        return f'Error getting project structure: {e}'

def read_file_content(file_path: str) -> str:
    from src.utils.file_utils import get_file_content_with_line_numbers
    full_path = PROJECT_ROOT / file_path
    if not full_path.exists():
        return f"ERROR: File not found: '{file_path}'."
    return get_file_content_with_line_numbers(full_path)
TOOLS = [{'type': 'function', 'function': {'name': 'get_project_structure', 'description': 'Get directory structure.', 'parameters': {'type': 'object', 'properties': {'directory': {'type': 'string'}}, 'required': []}}}, {'type': 'function', 'function': {'name': 'read_file_content', 'description': 'Read file content.', 'parameters': {'type': 'object', 'properties': {'file_path': {'type': 'string'}}, 'required': ['file_path']}}}]
TRANSLATIONS = {'English': {'select_mode': '\nSelect a mode:', 'creative_chat': '1. Creative Chat', 'guardian_chat': '2. Project Guardian', 'choice': 'Choice: ', 'user_prompt_instruction': 'Enter message. Empty line to send.', 'user_prompt_label': 'You: ', 'ai_label': 'Project Guardian', 'thinking': 'AI is thinking...', 'using_tools': 'Using tools: `{tool_names}`...', 'api_error': '[API ERROR] {error}', 'chat_ended': '\n\n🛑 Chat ended.', 'unexpected_error': '\n\n🔴 Error: {e}', 'context_with': 'With Context', 'context_without': 'No Context', 'system_prompt_base': "You are 'Project Guardian'.", 'system_prompt_tools': '\nUse tools to answer questions about the project.', 'key_invalid': '\n🔴 The API Key for {provider} seems invalid (401).', 'enter_new_key': 'Enter a new API Key for {provider} (or Enter to skip): ', 'key_updated': '✅ Key updated in .env.local. Please restart the tool.'}, 'Deutsch': {'select_mode': '\nWählen Sie einen Modus:', 'creative_chat': '1. Kreativer Chat', 'guardian_chat': '2. Projekt-Wächter', 'choice': 'Auswahl: ', 'user_prompt_instruction': 'Nachricht eingeben. Leere Zeile zum Senden.', 'user_prompt_label': 'Sie: ', 'ai_label': 'Projekt-Wächter', 'thinking': 'KI denkt nach...', 'using_tools': 'Benutze Werkzeuge: `{tool_names}`...', 'api_error': '[API FEHLER] {error}', 'chat_ended': '\n\n🛑 Chat beendet.', 'unexpected_error': '\n\n🔴 Fehler: {e}', 'context_with': 'Mit Kontext', 'context_without': 'Ohne Kontext', 'system_prompt_base': "Du bist 'Projekt-Wächter'.", 'system_prompt_tools': '\nNutze Werkzeuge für Projektfragen.', 'key_invalid': '\n🔴 Der API-Schlüssel für {provider} scheint ungültig zu sein (401).', 'enter_new_key': 'Geben Sie einen neuen Schlüssel für {provider} ein (oder Enter zum Überspringen): ', 'key_updated': '✅ Schlüssel in .env.local aktualisiert. Bitte starten Sie das Tool neu.'}, 'Русский': {'select_mode': '\nВыберите режим:', 'creative_chat': '1. Творческий чат', 'guardian_chat': '2. Хранитель проекта', 'choice': 'Выбор: ', 'user_prompt_instruction': 'Введите сообщение. Пустая строка для отправки.', 'user_prompt_label': 'Вы: ', 'ai_label': 'Хранитель Проекта', 'thinking': 'ИИ думает...', 'using_tools': 'Использую инструменты: `{tool_names}`...', 'api_error': '[ОШИБКА API] {error}', 'chat_ended': '\n\n🛑 Чат завершен.', 'unexpected_error': '\n\n🔴 Ошибка: {e}', 'context_with': 'С контекстом', 'context_without': 'Без контекста', 'system_prompt_base': "Вы 'Хранитель Проекта'.", 'system_prompt_tools': '\nИспользуйте инструменты для вопросов о проекте.', 'key_invalid': '\n🔴 Ключ API для {provider} недействителен (401).', 'enter_new_key': 'Введите новый ключ для {provider} (или Enter для пропуска): ', 'key_updated': '✅ Ключ обновлен в .env.local. Пожалуйста, перезапустите инструмент.'}}

def get_user_input(language: str) -> str:
    lang_pack = TRANSLATIONS.get(language, TRANSLATIONS['English'])
    first_line = True
    print(lang_pack['user_prompt_instruction'])
    lines = []
    while True:
        prompt = lang_pack['user_prompt_label'] if first_line else '... '
        line = input(f'\n{prompt}')
        first_line = False
        if line.lower() in ['done', 'fertig', 'готово', '']:
            break
        if line.lower() in ['exit', 'quit', 'beenden', 'выход']:
            return 'exit'
        lines.append(line)
    return '\n'.join(lines)

def print_ai_response(response: str, language: str):
    lang_pack = TRANSLATIONS.get(language, TRANSLATIONS['English'])
    print(f'\n> {lang_pack['ai_label']}:\n{response}')

def update_api_key(provider: str, new_key: str):
    """Updates the API key in .env.local"""
    env_path = PROJECT_ROOT / '.env.local'
    key_name = f'{provider.upper()}_API_KEY'
    lines = []
    if env_path.exists():
        with open(env_path, 'r') as f:
            lines = f.readlines()
    key_found = False
    new_lines = []
    for line in lines:
        if line.startswith(f'{key_name}='):
            new_lines.append(f"{key_name}='{new_key}'\n")
            key_found = True
        else:
            new_lines.append(line)
    if not key_found:
        new_lines.append(f"\n{key_name}='{new_key}'\n")
    with open(env_path, 'w') as f:
        f.writelines(new_lines)

def handle_api_error(error_msg: str, client: Any, language: str):
    """Handles API errors, specifically 401, by prompting for a new key."""
    lang_pack = TRANSLATIONS.get(language, TRANSLATIONS['English'])
    provider = getattr(client, 'client_name', 'Unknown')
    api_key = getattr(client, 'api_key', '')
    log_error(error_type='APIError', error_message=error_msg, agent='ShareWithAI', context={'provider': provider, 'api_key_prefix': api_key[:10] if api_key else 'None'})
    log_api_key_status(provider, api_key, 'INVALID', error_msg)
    if '401' in error_msg or 'Invalid API Key' in error_msg:
        print(lang_pack['key_invalid'].format(provider=provider))
        new_key = input(lang_pack['enter_new_key'].format(provider=provider)).strip()
        if new_key:
            update_api_key(provider, new_key)
            print(lang_pack['key_updated'])
            log_api_key_status(provider, new_key, 'UNKNOWN', 'New key entered by user')
            return True
    return False

def call_ai_with_retry(client: Any, history: List[Dict[str, str]], use_tools: bool=False, language: str='English') -> Dict[str, Any]:
    api_params = {'model': getattr(client, 'model', 'unknown'), 'messages': history}
    if use_tools:
        api_params['tools'] = TOOLS
        api_params['tool_choice'] = 'auto'
    try:
        response = client._execute_chat_completion(api_params)
        if response.get('success'):
            provider = getattr(client, 'client_name', 'Unknown')
            api_key = getattr(client, 'api_key', '')
            log_api_key_status(provider, api_key, 'ACTIVE')
            message_object = response.get('content')
            if hasattr(message_object, 'tool_calls') and message_object.tool_calls:
                return {'success': True, 'tool_calls': message_object.tool_calls, 'raw_message': message_object}
            if hasattr(message_object, 'content'):
                return {'success': True, 'content': str(message_object.content)}
            if 'content' in response:
                return response
            return {'success': True, 'content': str(message_object)}
        error_msg = str(response.get('error', 'Unknown API error'))
        if handle_api_error(error_msg, client, language):
            return {'success': False, 'error': 'API Key updated. Please restart.'}
        return {'success': False, 'error': error_msg}
    except Exception as e:
        log_error(error_type='UnexpectedException', error_message=str(e), agent='ShareWithAI', stack_trace=traceback.format_exc())
        return {'success': False, 'error': str(e)}

def handle_tool_calls(tool_calls: List[Any], chat_history: List[Dict[str, Any]], raw_message: Optional[Any] = None):
    available_functions = {'get_project_structure': get_project_structure, 'read_file_content': read_file_content}
    if tool_calls:
        if raw_message:
            try:
                chat_history.append(raw_message.model_dump(exclude_unset=True))
            except AttributeError:
                pass
        else:
            chat_history.append({'role': 'assistant', 'tool_calls': tool_calls})
    for tool_call in tool_calls:
        function_name = tool_call.function.name
        function_to_call = available_functions.get(function_name)
        if function_to_call:
            try:
                args = json.loads(tool_call.function.arguments)
            except json.JSONDecodeError as e:
                response = f"Error executing tool: Invalid arguments for '{function_name}' - {e}"
                log_error('ToolExecutionError', str(e), agent='ShareWithAI', context={'tool': function_name})
            else:
                try:
                    response = function_to_call(**args)
                except Exception as e:
                    response = f'Error executing tool: {e}'
                    log_error('ToolExecutionError', str(e), agent='ShareWithAI', context={'tool': function_name})
        else:
            response = f"Error: Tool '{function_name}' not found."
        chat_history.append({'role': 'tool', 'tool_call_id': tool_call.id, 'name': function_name, 'content': response})

def initialize_client():
    from src.ai.agent_factory import AgentFactory
    print('\n--- Initialisiere KI-Verbindung... ---')
    factory = AgentFactory()
    if factory.clients:
        print(f'✅ Besten verfügbaren Client gefunden: {factory.clients[0].__class__.__name__}')
        return factory.clients[0]
    return None

def run_chat_session(language: str, mode: str):
    use_tools = mode == 'guardian'
    system_message = get_system_message(language, use_tools)
    chat_history = [{'role': 'system', 'content': system_message}]
    lang_pack = TRANSLATIONS.get(language, TRANSLATIONS['English'])
    client = initialize_client()
    if not client:
        return
    try:
        while True:
            user_input = get_user_input(language).strip()
            if user_input.lower() == 'exit':
                break
            if not user_input:
                continue
            chat_history.append({'role': 'user', 'content': user_input})
            while True:
                print(lang_pack['thinking'])
                completion = call_ai_with_retry(client, chat_history, use_tools, language)
                if completion.get('tool_calls'):
                    tool_names = ', '.join([tc.function.name for tc in completion.get('tool_calls', [])])
                    print_ai_response(lang_pack['using_tools'].format(tool_names=tool_names), language)
                    handle_tool_calls(completion.get('tool_calls'), chat_history, completion.get('raw_message'))
                    continue
                elif completion.get('success'):
                    response = completion.get('content', '')
                    print_ai_response(response, language)
                    chat_history.append({'role': 'assistant', 'content': response})
                else:
                    print_ai_response(lang_pack['api_error'].format(error=completion.get('error')), language)
                    if chat_history[-1]['role'] == 'user':
                        chat_history.pop()
                break
    finally:
        if hasattr(client, 'close'):
            client.close()

def get_system_message(language: str, use_tools: bool) -> str:
    lang_pack = TRANSLATIONS.get(language, TRANSLATIONS['English'])
    return lang_pack['system_prompt_base'] + (lang_pack['system_prompt_tools'] if use_tools else '')

def main():
    from src.config.user_config import get_user_config, set_user_config
    user_config = get_user_config()
    language = user_config.get('language', 'English')
    if language == 'English':
        print('Select a language: 1. English, 2. Deutsch, 3. Русский')
        c = input('Choice: ')
        if c == '2':
            language = 'Deutsch'
        elif c == '3':
            language = 'Русский'
        set_user_config({'preferences': {'language': language}})
    lang_pack = TRANSLATIONS.get(language, TRANSLATIONS['English'])
    print(lang_pack['select_mode'])
    print(lang_pack['creative_chat'])
    print(lang_pack['guardian_chat'])
    mode = 'guardian' if input(lang_pack['choice']) == '2' else 'creative'
    run_chat_session(language, mode)
if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f'Error: {e}')
