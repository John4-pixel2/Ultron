import logging
import os
from datetime import datetime


def setup_logging(module_name):
    """Richtet Logging für ein Modul ein"""
    log_dir = 'logs'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    log_file = f'{log_dir}/{module_name}_{datetime.now().strftime('%Y%m%d')}.log'
    logger = logging.getLogger(module_name)
    logger.setLevel(logging.INFO)
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
    logger.addHandler(file_handler)
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter('%(name)s - %(levelname)s - %(message)s'))
    logger.addHandler(console_handler)
    return logger
'\nREADME Manager - Automatisches Update von README.md-Abschnitten\n\nDieses Skript aktualisiert gezielt bestimmte Abschnitte der README.md-Datei,\nohne den Rest des Dokuments zu verändern. Es verwendet Marker wie\n<!-- section_start --> und <!-- section_end --> um Abschnitte zu identifizieren.\n\nVerwendung:\n    python update_readme.py                     # Startet interaktiven Modus\n    python update_readme.py --interactive       # Startet interaktiven Modus\n    python update_readme.py --section experimente --content "Neue Inhalte"\n    python update_readme.py --section experimente --file experiment_results.txt\n'
import argparse
import glob
import logging
import os
import re

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', handlers=[logging.FileHandler('logs/readme_updates.log') if os.path.exists('logs') else logging.StreamHandler(), logging.StreamHandler()])
logger = logging.getLogger('readme_manager')

def update_section(readme_path, section_name, new_content):
    """
    Aktualisiert einen bestimmten Abschnitt in der README.md-Datei.

    Args:
        readme_path (str): Pfad zur README.md-Datei
        section_name (str): Name des zu aktualisierenden Abschnitts
        new_content (str): Neuer Inhalt für den Abschnitt
    """
    try:
        with open(readme_path, 'r', encoding='utf-8') as file:
            content = file.read()
        start_marker = f'<!-- {section_name}_start -->'
        end_marker = f'<!-- {section_name}_end -->'
        if start_marker not in content or end_marker not in content:
            logger.error(f"Marker für Abschnitt '{section_name}' nicht gefunden!")
            return False
        pattern = f'{start_marker}(.*?){end_marker}'
        replacement = f'{start_marker}\n{new_content}\n{end_marker}'
        updated_content = re.sub(pattern, replacement, content, flags=re.DOTALL)
        with open(readme_path, 'w', encoding='utf-8') as file:
            file.write(updated_content)
        logger.info(f"Abschnitt '{section_name}' in README.md erfolgreich aktualisiert.")
        return True
    except Exception as e:
        logger.error(f'Fehler beim Aktualisieren des README-Abschnitts: {str(e)}')
        return False

def update_from_file(readme_path, section_name, content_file):
    """
    Aktualisiert einen Abschnitt mit dem Inhalt einer Datei.

    Args:
        readme_path (str): Pfad zur README.md-Datei
        section_name (str): Name des zu aktualisierenden Abschnitts
        content_file (str): Pfad zur Datei mit dem neuen Inhalt
    """
    try:
        with open(content_file, 'r', encoding='utf-8') as file:
            new_content = file.read()
        return update_section(readme_path, section_name, new_content)
    except Exception as e:
        logger.error(f'Fehler beim Lesen der Inhaltsdatei: {str(e)}')
        return False

def get_available_sections(readme_path):
    """
    Findet alle verfügbaren Abschnitte in der README.md-Datei.

    Args:
        readme_path (str): Pfad zur README.md-Datei

    Returns:
        list: Liste der verfügbaren Abschnittsnamen
    """
    try:
        with open(readme_path, 'r', encoding='utf-8') as file:
            content = file.read()
        start_markers = re.findall('<!-- (\\w+)_start -->', content)
        return start_markers
    except Exception as e:
        logger.error(f'Fehler beim Lesen der README-Datei: {str(e)}')
        return []

def get_available_result_files():
    """
    Findet alle verfügbaren Ergebnisdateien im experiments-Verzeichnis.

    Returns:
        list: Liste der verfügbaren Ergebnisdateien
    """
    result_files = []
    if os.path.exists('experiments'):
        result_files.extend(glob.glob('experiments/*.md'))
    return result_files

def interactive_mode(readme_path='README.md'):
    """
    Startet einen interaktiven Modus zur Aktualisierung der README.md.

    Args:
        readme_path (str): Pfad zur README.md-Datei
    """
    print('\n=== README-Manager: Interaktiver Modus ===\n')
    sections = get_available_sections(readme_path)
    if not sections:
        print('Keine Abschnitte in der README.md gefunden oder Datei nicht lesbar.')
        return False
    print('Verfügbare Abschnitte:')
    for i, section in enumerate(sections, 1):
        print(f'{i}. {section}')
    while True:
        try:
            choice = int(input('\nWählen Sie einen Abschnitt (Nummer): '))
            if 1 <= choice <= len(sections):
                selected_section = sections[choice - 1]
                break
            else:
                print('Ungültige Auswahl. Bitte erneut versuchen.')
        except ValueError:
            print('Bitte geben Sie eine Zahl ein.')
    print('\nWie möchten Sie den Abschnitt aktualisieren?')
    print('1. Text direkt eingeben')
    print('2. Aus einer Datei laden')
    while True:
        try:
            method = int(input('\nWählen Sie eine Methode (Nummer): '))
            if method in [1, 2]:
                break
            else:
                print('Ungültige Auswahl. Bitte erneut versuchen.')
        except ValueError:
            print('Bitte geben Sie eine Zahl ein.')
    if method == 1:
        print("\nGeben Sie den neuen Inhalt ein (beenden mit einer Zeile, die nur '---' enthält):")
        lines = []
        while True:
            line = input()
            if line == '---':
                break
            lines.append(line)
        new_content = '\n'.join(lines)
        return update_section(readme_path, selected_section, new_content)
    else:
        result_files = get_available_result_files()
        if result_files:
            print('\nVerfügbare Ergebnisdateien:')
            for i, file in enumerate(result_files, 1):
                print(f'{i}. {file}')
            while True:
                try:
                    file_choice = int(input('\nWählen Sie eine Datei (Nummer) oder 0 für manuelle Eingabe: '))
                    if file_choice == 0:
                        break
                    if 1 <= file_choice <= len(result_files):
                        selected_file = result_files[file_choice - 1]
                        return update_from_file(readme_path, selected_section, selected_file)
                    else:
                        print('Ungültige Auswahl. Bitte erneut versuchen.')
                except ValueError:
                    print('Bitte geben Sie eine Zahl ein.')
        file_path = input('\nGeben Sie den Pfad zur Datei ein: ')
        if os.path.exists(file_path):
            return update_from_file(readme_path, selected_section, file_path)
        else:
            print(f"Datei '{file_path}' nicht gefunden.")
            return False

def main():
    """Hauptfunktion für die Kommandozeilenverarbeitung."""
    parser = argparse.ArgumentParser(description='Aktualisiert Abschnitte in der README.md-Datei.')
    parser.add_argument('--section', help='Name des zu aktualisierenden Abschnitts')
    content_group = parser.add_mutually_exclusive_group()
    content_group.add_argument('--content', help='Neuer Inhalt für den Abschnitt')
    content_group.add_argument('--file', help='Pfad zur Datei mit dem neuen Inhalt')
    parser.add_argument('--readme', default='README.md', help='Pfad zur README.md-Datei (Standard: README.md)')
    parser.add_argument('--interactive', action='store_true', help='Startet den interaktiven Modus')
    args = parser.parse_args()
    if not os.path.exists('logs'):
        os.makedirs('logs')
    if args.interactive or (not args.section and (not args.content) and (not args.file)):
        return 0 if interactive_mode(args.readme) else 1
    if not args.section:
        print('Fehler: Abschnittsname (--section) ist erforderlich.')
        parser.print_help()
        return 1
    if not args.content and (not args.file):
        print('Fehler: Entweder --content oder --file muss angegeben werden.')
        parser.print_help()
        return 1
    if args.file:
        success = update_from_file(args.readme, args.section, args.file)
    else:
        success = update_section(args.readme, args.section, args.content)
    return 0 if success else 1
if __name__ == '__main__':
    exit(main())
