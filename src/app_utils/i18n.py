"""
Centralized Internationalization (i18n) Module.

This single file provides all texts, language definitions, and the function
to retrieve them, ensuring a single source of truth for the application.
"""

LANGUAGES = {"1": "English", "2": "Deutsch", "3": "Русский"}
TEXTS = {
    "en": {
        "welcome_user": "Welcome, {user_name}! How can I help?",
        "api_error": "Error communicating with the AI: {error}",
        "api_retry": "API service is busy. Retrying in {time}s... (Attempt {attempt}/{max})",
        "task_assignment": "Assigning task '{task_name}' to agent '{agent_name}'.",
        "health_check_start": "Starting health check...",
        "csv_validation_success": "CSV validation successful.",
        "csv_validation_start": "🚀 Starting CSV schema validation...",
        "csv_validation_error": "❌ CSV validation failed.",
        "did_you_mean": "Did you mean table '{suggestion_a}' or '{suggestion_b}'?",
        "error_revert": "Error detected. Reverting changes via GitHub...",
        "pomodoro_start": "Starting Pomodoro for step: {step_name}",
        "grok_guardian": "Grok Guardian",
        "you": "You",
        "exit_command": "exit",
        "ai_thinking": "AI is thinking...",
        "reading_file": "Reading file: {file}...",
        "grok_guardian_goodbye": "Goodbye! The Guardian is ending the session.",
    },
    "de": {
        "welcome_user": "Willkommen, {user_name}! Wie kann ich helfen?",
        "api_error": "Fehler bei der Kommunikation mit der KI: {error}",
        "api_retry": "API-Dienst ist ausgelastet. Neuer Versuch in {time}s... (Versuch {attempt}/{max})",
        "task_assignment": "Weise Aufgabe '{task_name}' an Agenten zu: {agent_name}",
        "health_check_start": "Starte System-Überprüfung...",
        "csv_validation_success": "✅ CSV-Validierung erfolgreich.",
        "csv_validation_start": "🚀 Starte CSV-Schemavalidierung...",
        "csv_validation_error": "❌ CSV-Validierung fehlgeschlagen.",
        "did_you_mean": "Meinten Sie Tabelle '{suggestion_a}' oder '{suggestion_b}'?",
        "error_revert": "Fehler erkannt. Mache Änderungen via GitHub rückgängig...",
        "pomodoro_start": "Starte Pomodoro für Schritt: {step_name}",
        "grok_guardian": "Grok Wächter",
        "you": "Du",
        "exit_command": "beenden",
        "ai_thinking": "KI denkt nach...",
        "reading_file": "Lese Datei: {file}...",
        "grok_guardian_goodbye": "Auf Wiedersehen! Der Wächter beendet die Sitzung.",
    },
    "ru": {
        "welcome_user": "Добро пожаловать, {user_name}! Чем могу помочь?",
        "api_error": "Ошибка связи с ИИ: {error}",
        "api_retry": "API-сервис занят. Повторная попытка через {time}с... (Попытка {attempt}/{max})",
        "task_assignment": "Назначаю задачу '{task_name}' агенту '{agent_name}'.",
        "health_check_start": "Запускаю проверку системы...",
        "csv_validation_success": "Проверка CSV прошла успешно.",
        "csv_validation_start": "🚀 Запуск проверки схемы CSV...",
        "csv_validation_error": "❌ Ошибка проверки CSV.",
        "did_you_mean": "Вы имели в виду таблицу '{suggestion_a}' или '{suggestion_b}'?",
        "error_revert": "Обнаружена ошибка. Откат изменений через GitHub...",
        "pomodoro_start": "Запуск Pomodoro для шага: {step_name}",
        "grok_guardian": "Хранитель Grok",
        "you": "Вы",
        "exit_command": "выход",
        "ai_thinking": "ИИ думает...",
        "reading_file": "Читаю файл: {file}...",
        "grok_guardian_goodbye": "До свидания! Хранитель завершает сеанс.",
    },
}


def get_text(lang: str, key: str, **kwargs) -> str:
    """
    Safely retrieves and formats a text string based on language and key.
    Falls back to English if the language or key is missing.
    """
    try:
        lang_dict = TEXTS.get(lang, TEXTS["en"])
        text_template = lang_dict.get(key, f"Missing translation for key: '{key}'")
        return text_template.format(**kwargs)
    except Exception as e:
        return f"An unexpected error occurred in get_text: {e}"
