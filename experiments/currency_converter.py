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
"\nBeispiel-Experiment: Währungsumrechner\n\nDieses Skript demonstriert ein experimentelles Feature zur Währungsumrechnung.\nEs konvertiert Beträge zwischen verschiedenen Währungen und protokolliert die Ergebnisse.\n\nIntegration in Hauptprojekt:\n1. Kopiere die Klasse CurrencyConverter in utils/currency.py\n2. Importiere in main.py: from utils.currency import CurrencyConverter\n3. Erstelle eine Instanz: converter = CurrencyConverter()\n4. Verwende die convert-Methode: result = converter.convert(100, 'EUR', 'USD')\n"
import json
import logging
import os
from datetime import datetime

log_file = os.path.join(os.path.dirname(__file__), f'{os.path.basename(__file__)}.log')
logging.basicConfig(filename=log_file, level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class CurrencyConverter:
    """
    Experimentelles Feature: Währungsumrechner

    Konvertiert Beträge zwischen verschiedenen Währungen basierend auf
    festen oder dynamisch geladenen Wechselkursen.
    """

    def __init__(self, exchange_rates=None):
        """
        Initialisiert den Währungsumrechner.

        Args:
            exchange_rates (dict, optional): Wörterbuch mit Wechselkursen.
                Falls None, werden Standardkurse verwendet.
        """
        self.default_rates = {'EUR': 1.0, 'USD': 1.08, 'GBP': 0.85, 'JPY': 160.0, 'CHF': 0.96}
        self.exchange_rates = exchange_rates or self.default_rates
        logging.info(f'Währungsumrechner initialisiert mit Kursen: {self.exchange_rates}')

    def convert(self, amount, from_currency, to_currency):
        """
        Konvertiert einen Betrag von einer Währung in eine andere.

        Args:
            amount (float): Der zu konvertierende Betrag
            from_currency (str): Quellwährung (z.B. 'EUR')
            to_currency (str): Zielwährung (z.B. 'USD')

        Returns:
            float: Der konvertierte Betrag

        Raises:
            ValueError: Wenn eine der Währungen nicht unterstützt wird
        """
        if from_currency not in self.exchange_rates:
            error_msg = f'Quellwährung {from_currency} nicht unterstützt'
            logging.error(error_msg)
            raise ValueError(error_msg)
        if to_currency not in self.exchange_rates:
            error_msg = f'Zielwährung {to_currency} nicht unterstützt'
            logging.error(error_msg)
            raise ValueError(error_msg)
        amount_in_eur = amount / self.exchange_rates[from_currency]
        converted_amount = amount_in_eur * self.exchange_rates[to_currency]
        logging.info(f'Konvertiert: {amount} {from_currency} = {converted_amount:.2f} {to_currency}')
        return converted_amount

    def update_rates(self, new_rates):
        """
        Aktualisiert die Wechselkurse.

        Args:
            new_rates (dict): Wörterbuch mit neuen Wechselkursen
        """
        self.exchange_rates.update(new_rates)
        logging.info(f'Wechselkurse aktualisiert: {new_rates}')

    def save_rates(self, filename='exchange_rates.json'):
        """
        Speichert die aktuellen Wechselkurse in einer JSON-Datei.

        Args:
            filename (str): Name der Zieldatei
        """
        try:
            with open(filename, 'w') as f:
                json.dump(self.exchange_rates, f, indent=4)
            logging.info(f'Wechselkurse gespeichert in {filename}')
        except Exception as e:
            logging.error(f'Fehler beim Speichern der Wechselkurse: {str(e)}')

    def load_rates(self, filename='exchange_rates.json'):
        """
        Lädt Wechselkurse aus einer JSON-Datei.

        Args:
            filename (str): Name der Quelldatei
        """
        try:
            with open(filename, 'r') as f:
                self.exchange_rates = json.load(f)
            logging.info(f'Wechselkurse geladen aus {filename}')
        except Exception as e:
            logging.error(f'Fehler beim Laden der Wechselkurse: {str(e)}')

def run_experiment():
    """Führt das Experiment aus und protokolliert die Ergebnisse."""
    logging.info('=' * 50)
    logging.info('EXPERIMENT GESTARTET: Währungsumrechner')
    logging.info('=' * 50)
    converter = CurrencyConverter()
    test_cases = [(100, 'EUR', 'USD'), (50, 'USD', 'EUR'), (75, 'GBP', 'JPY'), (1000, 'JPY', 'CHF')]
    results = []
    for amount, from_curr, to_curr in test_cases:
        try:
            converted = converter.convert(amount, from_curr, to_curr)
            results.append({'original': f'{amount} {from_curr}', 'converted': f'{converted:.2f} {to_curr}', 'success': True})
        except Exception as e:
            results.append({'original': f'{amount} {from_curr}', 'error': str(e), 'success': False})
    logging.info('Testergebnisse:')
    for i, result in enumerate(results, 1):
        if result['success']:
            logging.info(f'Test {i}: {result['original']} = {result['converted']}')
        else:
            logging.info(f'Test {i}: {result['original']} -> FEHLER: {result['error']}')
    summary = f'## Währungsumrechner-Experiment\n\nGetestet am: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n### Ergebnisse:\n| Nr. | Original | Ergebnis |\n|-----|----------|----------|\n'
    for i, result in enumerate(results, 1):
        if result['success']:
            summary += f'| {i} | {result['original']} | {result['converted']} |\n'
        else:
            summary += f'| {i} | {result['original']} | FEHLER: {result['error']} |\n'
    summary += "\n### Integration:\n1. Kopiere die Klasse CurrencyConverter in utils/currency.py\n2. Importiere in main.py: `from utils.currency import CurrencyConverter`\n3. Erstelle eine Instanz: `converter = CurrencyConverter()`\n4. Verwende die convert-Methode: `result = converter.convert(100, 'EUR', 'USD')`\n"
    with open(os.path.join(os.path.dirname(__file__), 'currency_experiment_results.md'), 'w') as f:
        f.write(summary)
    logging.info('=' * 50)
    logging.info('EXPERIMENT BEENDET: Währungsumrechner')
    logging.info('=' * 50)
    logging.info(f'Zusammenfassung gespeichert in currency_experiment_results.md')
    logging.info('Um diese Ergebnisse in die README zu integrieren, führe aus:')
    logging.info('python update_readme.py --section experimente --file experiments/currency_experiment_results.md')
if __name__ == '__main__':
    log_dir = os.path.dirname(log_file)
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    run_experiment()
