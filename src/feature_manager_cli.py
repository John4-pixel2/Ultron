"""Command-Line Interface for the Feature Manager.

This script provides the user-facing interaction for managing features,
while the core logic resides in the FeatureManager class."""
import logging

from src.feature_manager import FeatureManager

try:
    from app_utils.ai_logging import log_for_ai, setup_ai_logging
except ImportError:

    def setup_ai_logging():
        pass

    def log_for_ai(event, data, message):
        pass

def _display_features_cli(manager: FeatureManager) -> bool:
    """Zeigt die verfügbaren Features und deren Status in der Konsole an."""
    print('\n=== Feature-Manager: Verfügbare Features ===')
    if not manager.features:
        print('Keine Features konfiguriert oder gefunden.')
        return False
    for i, (name, status) in enumerate(sorted(manager.features.items()), 1):
        enabled_str = 'Aktiviert' if status.get('enabled') else 'Deaktiviert'
        integrated_str = 'Integriert' if status.get('integrated') else 'Nicht integriert'
        print(f'{i}. {name:<30} (Status: {enabled_str}, {integrated_str})')
    print('-' * 50)
    return True

def _feature_action_menu_cli(manager: FeatureManager, feature_name: str):
    """Zeigt Aktionen für ein ausgewähltes Feature in der Konsole an."""
    while True:
        status = manager.features.get(feature_name, {})
        if not status:
            print(f"Feature '{feature_name}' ist nicht mehr verfügbar.")
            return
        print(f'\n--- Aktionen für: {feature_name} ---')
        print(f'1. {('Deaktivieren' if status.get('enabled') else 'Aktivieren')}')
        print('2. In Hauptcode integrieren' if not status.get('integrated') else '2. (Bereits integriert)')
        print('3. UI-Prototyp-Prompt generieren')
        print('b. Zurück zum Hauptmenü')
        choice = input('Auswahl: ').strip().lower()
        if choice == '1':
            manager.toggle_feature(feature_name)
            print(f"Feature '{feature_name}' wurde umgeschaltet.")
        elif choice == '2' and (not status.get('integrated')):
            message = manager.integrate_feature(feature_name)
            print(message)
        elif choice == '3':
            print('\n--- (Simulation) UI-Designer-Agent wird aufgerufen... ---')
            print(f'✅ Prompt für ScrollX UI / Superdesign generiert:')
            print(f"   'A modern dashboard card for a '{feature_name}' feature. It should have a title, a text input for an amount, a dropdown for currency, and a 'Convert' button.'")
        elif choice == 'b':
            break
        else:
            print('Ungültige Aktion.')

def run_feature_manager_cli():
    """Startet die interaktive Konsole des Feature-Managers."""
    manager = FeatureManager()
    setup_ai_logging()
    log_for_ai('manager_session_start', {}, 'Feature-Manager Sitzung gestartet')
    while True:
        if not _display_features_cli(manager):
            print("Bitte lege zuerst .py-Dateien im Verzeichnis 'experiments' an.")
            if input('Jetzt neu laden? (j/N): ').lower() != 'j':
                break
            manager.load_features()
            continue
        print('\nWähle eine Aktion:')
        print('  <Nummer> : Feature für Aktionen auswählen')
        print('  r        : Feature-Liste neu laden')
        print('  q        : Beenden')
        choice = input('Auswahl: ').strip().lower()
        if choice == 'q':
            break
        elif choice == 'r':
            manager.load_features()
        elif choice.isdigit():
            try:
                index = int(choice) - 1
                feature_name = sorted(manager.features.keys())[index]
                _feature_action_menu_cli(manager, feature_name)
            except (ValueError, IndexError):
                print('Ungültige Nummer.')
        else:
            print('Unbekannte Aktion.')
    log_for_ai('manager_session_end', {}, 'Feature-Manager Sitzung beendet')
if __name__ == '__main__':
    run_feature_manager_cli()
