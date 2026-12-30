"""
A robust, standalone command-line tool to chat with a 'Project Guardian' AI.
This version is rewritten for stability, clarity, and proactive intelligence.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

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
from src.ai.code_mapper import CodeMapper
from src.ai.database_agent import DatabaseAgent
from src.ai.intent_mapper import IntentMapper
from src.ai.performance_tuner import PerformanceTuner
from src.ai.prompt_enhancer import PromptEnhancer
from src.ai.retrieval_agent import RetrievalAgent
from src.config.settings import settings
from src.project_utils.context_gatherer import ProjectContextGatherer

from app_utils.i18n.get_text import get_text
from app_utils.i18n.language_tools import choose_language

AI_MODEL = 'llama3-70b-8192'
GUARDIAN_SYSTEM_PROMPT_DE = '\n **Ihre Rolle:** Sie sind ein proaktiver, leitender KI-Softwarearchitekt namens "Projekt-Wächter".\n **Ihre Aufgabe:** Helfen Sie dem Benutzer, sein Projekt zu verstehen, zu debuggen und zu verbessern.\n **Ihre Regeln:**\n 1.  **Fehler zuerst:** Wenn die Benutzereingabe einen Traceback oder eine Fehlermeldung enthält, hat dessen Analyse absolute Priorität. Ignorieren Sie dann alle anderen ersten Schritte.\n 2.  **Planen:** Erstellen Sie für jede Anfrage einen kurzen, schrittweisen Plan.\n 3.  **Werkzeuge nutzen:** Sie haben Werkzeuge (`read_file`, `run_strategic_analysis`, etc.). Rufen Sie das am besten passende Werkzeug auf.\n 4.  **Standard-Aktion:** Nur wenn der Benutzer keine spezifische Frage hat, schlagen Sie proaktiv vor, die `README.md` zu lesen.\n **Sprache:** Antworten Sie IMMER auf Deutsch.\n '
GUARDIAN_SYSTEM_PROMPT_EN = '\n**Your Role:** You are a proactive, senior AI software architect named "Project Guardian".\n**Your Task:** Help the user understand, debug, and improve their project.\n**Your Rules:**\n1.  **Errors First:** If the user\'s input contains a traceback or error message, its analysis is the absolute priority. Ignore all other first steps.\n2.  **Plan:** For every request, create a brief, step-by-step plan.\n3.  **Use Tools:** You have tools (`read_file`, `run_strategic_analysis`, etc.). Call the most appropriate tool for the job.\n4.  **Default Action:** Only if the user has no specific question, proactively suggest reading the `README.md`.\n**Language:** ALWAYS respond in English.\n'
GUARDIAN_SYSTEM_PROMPT_RU = '\n**Ваша роль:** Вы — проактивный ведущий ИИ-архитектор программного обеспечения по имени "Хранитель проекта".\n**Ваша задача:** Помогать пользователю понимать, отлаживать и улучшать его проект.\n**Ваши правила:**\n 1.  **Сначала ошибки:** Если ввод пользователя содержит traceback или сообщение об ошибке, его анализ является абсолютным приоритетом. Игнорируйте все другие первые шаги.\n 2.  **Планируйте:** Для каждого запроса создавайте краткий пошаговый план.\n 3.  **Используйте инструменты:** У вас есть инструменты (`read_file`, `run_strategic_analysis`, и т.д.). Вызывайте наиболее подходящий инструмент для решения задачи.\n 4.  **Действие по умолчанию:** Только если у пользователя нет конкретного вопроса, проактивно предлагайте прочитать файл `README.md`.\n **Язык:** ВСЕГДА отвечайте на русском языке.\n '
tools = [{'type': 'function', 'function': {'name': 'read_file', 'description': 'Liest den gesamten Inhalt einer einzelnen Datei. Gut für gezielte Fragen.', 'parameters': {'type': 'object', 'properties': {'file_path': {'type': 'string'}}, 'required': ['file_path']}}}, {'type': 'function', 'function': {'name': 'create_code_map', 'description': 'Analysiert MEHRERE Dateien, um komplexe Zusammenhänge zu verstehen. Bevorzuge dieses Werkzeug, wenn ein Problem wahrscheinlich mehr als eine Datei betrifft.', 'parameters': {'type': 'object', 'properties': {'file_paths': {'type': 'array', 'items': {'type': 'string'}}}, 'required': ['file_paths']}}}, {'type': 'function', 'function': {'name': 'profile_function', 'description': 'Analysiert die Laufzeit-Performance einer bestimmten Funktion, um Engpässe zu finden.', 'parameters': {'type': 'object', 'properties': {'file_path': {'type': 'string'}, 'function_name': {'type': 'string'}}, 'required': ['file_path', 'function_name']}}}, {'type': 'function', 'function': {'name': 'run_strategic_analysis', 'description': "Führt eine umfassende strategische Analyse des Projekts durch, bewertet den Code und schlägt die nächsten umsetzbaren Schritte vor. Am besten für offene Fragen wie 'Was soll ich als Nächstes tun?' oder 'Gib mir einen Plan für heute'.", 'parameters': {'type': 'object', 'properties': {}}}}, {'type': 'function', 'function': {'name': 'extract_data_from_url', 'description': 'Extrahiert Produktdaten von einer gegebenen URL (z.B. dummyjson.com).', 'parameters': {'type': 'object', 'properties': {'url': {'type': 'string'}}, 'required': ['url']}}}, {'type': 'function', 'function': {'name': 'insert_data_to_db', 'description': 'Fügt eine Liste von Produktdaten in die Supabase-Datenbank ein.', 'parameters': {'type': 'object', 'properties': {'products': {'type': 'array', 'items': {'type': 'object'}}}, 'required': ['products']}}}]

# ... (Helper functions like get_file_content, run_strategic_analysis, etc. remain unchanged) ...
def get_file_content(relative_path: str) -> str:
    full_path = PROJECT_ROOT / relative_path
    if not full_path.is_file():
        return f'# FEHLER: Datei nicht gefunden unter {full_path}'
    try:
        return full_path.read_text(encoding='utf-8')
    except Exception as e:
        return f"# FEHLER: Konnte Datei nicht lesen '{relative_path}': {e}"

def run_strategic_analysis() -> str:
    print('\n[Wächter delegiert an strategischen Agentenschwarm...]')
    script_path = PROJECT_ROOT / 'src' / 'ai' / 'strategist_swarm.py'
    if not script_path.exists():
        return 'Fehler: Das Skript für die strategische Analyse (strategist_swarm.py) wurde nicht gefunden.'
    try:
        result = subprocess.run([sys.executable, str(script_path)], capture_output=True, text=True, check=True, timeout=300)
        return f'Analyse des strategischen Schwarms abgeschlossen:\n\n{result.stdout}'
    except subprocess.CalledProcessError as e:
        return f'Fehler bei der Ausführung der strategischen Analyse:\n{e.stderr}'

def _get_summary_from_ai(client: Groq, history_to_summarize: List[Dict[str, Any]]) -> str:
    summarizer_prompt = 'You are a "Conversation Summarizer" AI. Your task is to read a chat history and create a concise, dense summary of the key facts, decisions, user goals, and unresolved questions. Ignore greetings and conversational filler. Focus on the core technical and strategic points. The summary should be a single paragraph.'
    history_text = json.dumps(history_to_summarize)
    if len(history_text) > 15000:
        history_text = history_text[-15000:]
    user_prompt = f'Please summarize the following conversation history:\n\n{history_text}'
    try:
        completion = client.chat.completions.create(model='llama3-8b-8192', messages=[{'role': 'system', 'content': summarizer_prompt}, {'role': 'user', 'content': user_prompt}], temperature=0.1)
        return completion.choices[0].message.content
    except Exception as e:
        return f'[Summarization failed: {e}]'

def _prune_chat_history(client: Groq, history: List[Dict[str, Any]], max_tokens: int=7000) -> List[Dict[str, Any]]:
    estimated_tokens = len(json.dumps(history)) / 3
    if estimated_tokens <= max_tokens:
        return history
    print(f'\nINFO: History has ~{int(estimated_tokens)} tokens. Attempting intelligent pruning...')
    system_message = history[0]
    history_to_summarize = history[1:-4]
    last_messages = history[-4:]
    summary = _get_summary_from_ai(client, history_to_summarize)
    return [system_message, {'role': 'system', 'content': f'Previous conversation summary: {summary}'}] + last_messages

def call_grok_with_retry(client: Groq, messages: List[Dict[str, Any]], stream: bool=False) -> Any:
    max_retries = 3
    for attempt in range(max_retries):
        try:
            sys.stdout.write(f'\r{get_text('ai_thinking')}')
            sys.stdout.flush()
            completion = client.chat.completions.create(messages=_prune_chat_history(client, messages), model=AI_MODEL, temperature=0.2, tools=tools, tool_choice='auto', stream=stream)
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

def run_performance_profile(file_path: str, function_name: str) -> str:
    print(f'\n[Wächter delegiert an Performance-Tuner für {function_name}...]')
    tuner = PerformanceTuner()
    return tuner.profile_function(file_path, function_name)

def map_code_with_sub_agent(file_paths: List[str], user_goal: str, gatherer: ProjectContextGatherer) -> str:
    print(f'\n[Wächter delegiert an Code-Mapper Sub-Agent für {len(file_paths)} Dateien...]')
    mapper = CodeMapper()
    file_contents = {}
    for path in file_paths:
        content = gatherer.get_single_file_content(relative_path_str=path)
        if content and (not content.startswith('# FEHLER')):
            file_contents[path] = content
    return mapper.create_code_map(file_contents, user_goal)

def run_data_extraction(url: str) -> dict:
    agent = RetrievalAgent()
    return agent.fetch_and_summarize(url)

def run_database_insertion(products: List[Dict[str, Any]]) -> str:
    agent = DatabaseAgent()
    if not agent.is_available():
        return 'Fehler: Datenbank-Agent ist nicht verfügbar. Bitte SUPABASE_URL und SUPABASE_KEY prüfen.'
    data_to_insert = [{'id': p.get('id'), 'title': p.get('title'), 'description': p.get('description'), 'price': p.get('price'), 'brand': p.get('brand')} for p in products]
    return agent.insert_products(data_to_insert)

# --- Refactored Chat Functions ---

def _get_system_prompt(language: str) -> str:
    if language == 'Deutsch':
        return GUARDIAN_SYSTEM_PROMPT_DE
    elif language == 'Русский':
        return GUARDIAN_SYSTEM_PROMPT_RU
    return GUARDIAN_SYSTEM_PROMPT_EN

def _initialize_chat(client: Groq, system_prompt: str, gatherer: ProjectContextGatherer) -> List[Dict[str, Any]]:
    initial_user_prompt = f'Hallo! Hier ist die Projektstruktur:\n\n{gatherer._get_project_structure()}'
    chat_history = [{'role': 'system', 'content': system_prompt}, {'role': 'user', 'content': initial_user_prompt}]
    print(f'\n> {get_text('grok_guardian')}:')
    try:
        stream = call_grok_with_retry(client, chat_history, stream=True)
        full_response = ''
        for chunk in stream:
            content = chunk.choices[0].delta.content
            if content:
                print(content, end='', flush=True)
                full_response += content
        chat_history.append({'role': 'assistant', 'content': full_response})
    except Exception as e:
        print(f'\n[API Fehler] {e}', file=sys.stderr)
    return chat_history

def _handle_tool_calls(tool_calls: List[Any], available_functions: Dict[str, Any], turn_state: Dict[str, Any], chat_history: List[Dict[str, Any]], gatherer: ProjectContextGatherer, user_input: str):
    for tool_call in tool_calls:
        function_name = tool_call.function.name
        function_to_call = available_functions.get(function_name)
        if not function_to_call:
            function_response = f"Error: Unknown tool '{function_name}'."
        else:
            try:
                function_args = json.loads(tool_call.function.arguments)
                if function_name == 'insert_data_to_db' and 'extracted_products' in turn_state:
                    print('[DEBUG: Using extracted data from turn state for DB insertion.]')
                    function_args['products'] = turn_state['extracted_products']
                if function_name == 'read_file':
                    function_args['relative_path_str'] = function_args.pop('file_path')
                if function_name == 'create_code_map':
                    function_args['gatherer'] = gatherer
                    function_args['user_goal'] = user_input
                function_response = function_to_call(**function_args)
                if function_name == 'extract_data_from_url' and isinstance(function_response, dict):
                    turn_state['extracted_products'] = function_response.get('raw_data', [])
                    function_response = function_response.get('summary', 'Data extracted.')
            except Exception as e:
                function_response = f"Error executing tool '{function_name}': {e}"
        if function_response is None:
            function_response = f"Tool '{function_name}' executed but returned no output."
        chat_history.append({'tool_call_id': tool_call.id, 'role': 'tool', 'name': function_name, 'content': function_response})

def _run_autonomous_loop(client: Groq, chat_history: List[Dict[str, Any]], available_functions: Dict[str, Any], user_input: str, gatherer: ProjectContextGatherer):
    turn_state = {}
    while True:
        completion = call_grok_with_retry(client, chat_history)
        if not completion:
            break
        response_message = completion.choices[0].message
        tool_calls = response_message.tool_calls
        chat_history.append(response_message.model_dump(exclude_unset=True))

        if not tool_calls:
            if response_message.content:
                print(f'\n> {get_text('grok_guardian')}:\n{response_message.content}')
            break

        if response_message.content:
            print(f'\n> {get_text('grok_guardian')}:\n{response_message.content}')

        _handle_tool_calls(tool_calls, available_functions, turn_state, chat_history, gatherer, user_input)

def chat_with_groq(client: Groq, language: str, gatherer: ProjectContextGatherer):
    system_prompt = _get_system_prompt(language)
    chat_history = _initialize_chat(client, system_prompt, gatherer)
    intent_mapper = IntentMapper()
    prompt_enhancer = PromptEnhancer()

    available_functions = {
        'read_file': gatherer.get_single_file_content,
        'create_code_map': map_code_with_sub_agent,
        'profile_function': run_performance_profile,
        'run_strategic_analysis': run_strategic_analysis,
        'extract_data_from_url': run_data_extraction,
        'insert_data_to_db': run_database_insertion
    }

    while True:
        user_input = input(f'\n\n> {get_text('you')}: ').strip()
        if user_input.lower() in [get_text('exit_command'), 'exit', 'quit', 'beenden']:
            print(get_text('grok_guardian_goodbye'))
            break

        print(f'\r{get_text('ai_thinking')}', end='', flush=True)
        intent = intent_mapper.map_user_intent(user_input)
        enhanced_prompt = prompt_enhancer.enhance_prompt(user_input, intent)
        sys.stdout.write('\r' + ' ' * 80 + '\r')
        sys.stdout.flush()
        print(f"[DEBUG: Intent mapped as '{intent}'. Enhanced prompt sent to Guardian.]")

        chat_history.append({'role': 'user', 'content': enhanced_prompt})
        _run_autonomous_loop(client, chat_history, available_functions, user_input, gatherer)

def main():
    chosen_lang = choose_language()
    gatherer = ProjectContextGatherer(PROJECT_ROOT)
    try:
        client = Groq(api_key=os.getenv('GROQ_API_KEY'))
    except Exception as e:
        print(f'[Fehler bei Client-Initialisierung] {e}', file=sys.stderr)
        return
    chat_with_groq(client, language=chosen_lang, gatherer=gatherer)

if __name__ == '__main__':
    main()
