import json
import logging
import os
from datetime import datetime

_ai_logger_configured = False

def setup_logging(module_name):
    """Richtet Logging für ein Modul ein."""
    current_file_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(current_file_dir))
    log_dir = os.path.join(project_root, 'logs', 'module_logs')
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    log_file = os.path.join(log_dir, f'{module_name.replace('.', '_')}_{datetime.now().strftime('%Y%m%d')}.log')
    logger = logging.getLogger(module_name)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    if not logger.handlers:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        logger.addHandler(file_handler)
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter('%(name)s - %(levelname)s - %(message)s'))
        console_handler.setLevel(logging.WARNING)
        logger.addHandler(console_handler)
    return logger

def setup_dashboard_error_logging():
    """Richtet Logging für Dashboard-Fehler ein."""
    current_file_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(current_file_dir))
    log_dir = os.path.join(project_root, 'logs')
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    log_file = os.path.join(log_dir, 'dashboard_errors.log')

    # Configure root logger to write errors to this file
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.ERROR)
    file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

    logging.getLogger().addHandler(file_handler)
    return log_file

def setup_ai_logging():
    """Richtet spezielles Logging für AI-Analysen ein"""
    global _ai_logger_configured
    ai_logger = logging.getLogger('ai_analysis')
    if _ai_logger_configured and ai_logger.handlers:
        return ai_logger
    current_file_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(current_file_dir))
    log_dir = os.path.join(project_root, 'logs', 'ai_analysis')
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    log_file = os.path.join(log_dir, f'ai_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log')
    ai_logger.setLevel(logging.DEBUG)
    ai_logger.propagate = False
    if ai_logger.handlers:
        ai_logger.handlers.clear()
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(logging.Formatter('%(message)s'))
    ai_logger.addHandler(file_handler)
    _ai_logger_configured = True
    return ai_logger

def log_for_ai(category, data, description=None):
    """
    Spezialisierte Funktion zum Loggen von Daten für AI-Analyse

    Args:
        category: Kategorie des Logs (z.B. 'test_result', 'error', 'performance')
        data: Die zu loggenden Daten (dict oder serialisierbares Objekt)
        description: Optionale Beschreibung
    """
    logger = logging.getLogger('ai_analysis')
    if not logger.handlers:
        setup_ai_logging()
    log_entry = {'timestamp': datetime.now().isoformat(), 'category': category, 'description': description, 'data': data}
    logger.info(json.dumps(log_entry, indent=2, default=str))
    return log_entry
if __name__ == '__main__':
    ai_event_logger = setup_ai_logging()
    log_for_ai('test_event_1', {'key1': 'value1', 'number': 123}, 'This is a test event.')
    log_for_ai('user_action', {'user_id': 'user123', 'action': 'login', 'timestamp_obj': datetime.now()}, 'User logged in successfully.')
    if ai_event_logger.handlers and isinstance(ai_event_logger.handlers[0], logging.FileHandler):
        log_file_path = ai_event_logger.handlers[0].baseFilename
        print(f'\nAI Logs werden in {log_file_path} geschrieben und auf der Konsole angezeigt.')
    else:
        print('\nAI Logs werden auf der Konsole angezeigt (kein FileHandler gefunden).')
