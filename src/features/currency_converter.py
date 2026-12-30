"""Module for currency converter."""
import json
import os
from datetime import datetime

import requests

from app_utils.ai_logging import log_for_ai, setup_ai_logging, setup_logging

logger = setup_logging(__name__)
"\nBeispiel-Experiment: Währungsumrechner\n\nDieses Skript demonstriert ein experimentelles Feature zur Währungsumrechnung.\nEs konvertiert Beträge zwischen verschiedenen Währungen und protokolliert die Ergebnisse.\n\nIntegration in Hauptprojekt:\n1. Kopiere die Klasse CurrencyConverter in utils/currency.py\n2. Importiere in main.py: from utils.currency import CurrencyConverter\n3. Erstelle eine Instanz: converter = CurrencyConverter()\n4. Verwende die convert-Methode: result = converter.convert(100, 'EUR', 'USD')\n"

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
        self.default_rates = {'EUR': 1.0, 'USD': 1.08, 'GBP': 0.85, 'JPY': 160.0, 'CHF': 0.96, 'CAD': 1.47, 'AUD': 1.63, 'CNY': 7.81, 'RUB': 90.0}
        self.symbols = {'EUR': '€', 'USD': '$', 'GBP': '£', 'JPY': '¥', 'CHF': 'CHF', 'CAD': 'C$', 'AUD': 'A$', 'CNY': '¥', 'RUB': '₽'}
        self.exchange_rates = exchange_rates or self.default_rates.copy()
        self.last_updated = None
        logger.info(f'Währungsumrechner initialisiert mit Kursen: {self.exchange_rates}')

    def fetch_live_rates(self):
        """Fetch current exchange rates from an API."""
        try:
            response = requests.get('https://api.exchangerate-api.com/v4/latest/EUR')
            response.raise_for_status()
            data = response.json()
            if 'rates' in data:
                self.exchange_rates = {'EUR': 1.0}
                self.exchange_rates.update(data['rates'])
                self.last_updated = datetime.now()
                logger.info(f'Exchange rates updated from API: {len(self.exchange_rates)} currencies')
                return True
            else:
                logger.error(f'Invalid API response format: {data}')
                return False
        except requests.exceptions.RequestException as e:
            logger.error(f'API request failed for live exchange rates: {str(e)}')
            return False
        except Exception as e:
            logger.error(f'Failed to fetch or process live exchange rates: {str(e)}')
            return False

    def convert(self, amount, from_currency, to_currency):
        from_currency = from_currency.upper()
        to_currency = to_currency.upper()
        original_symbol = self.symbols.get(from_currency, from_currency)
        "\n        Konvertiert einen Betrag von einer Währung in eine andere.\n\n        Args:\n            amount (float): Der zu konvertierende Betrag\n            from_currency (str): Quellwährung (z.B. 'EUR')\n            to_currency (str): Zielwährung (z.B. 'USD')\n\n        Returns:\n            float: Der konvertierte Betrag\n\n        Raises:\n            ValueError: Wenn eine der Währungen nicht unterstützt wird\n        "
        if from_currency not in self.exchange_rates:
            error_msg = f'Quellwährung {from_currency} nicht unterstützt'
            logger.error(error_msg)
            return {'error': error_msg, 'amount': float(amount), 'symbol': original_symbol}
        if to_currency not in self.exchange_rates:
            error_msg = f'Zielwährung {to_currency} nicht unterstützt'
            logger.error(error_msg)
            return {'error': error_msg, 'amount': float(amount), 'symbol': original_symbol}
        if from_currency == to_currency:
            logger.info(f'Keine Konvertierung nötig: {amount:.2f} {to_currency}')
            return {'amount': float(amount), 'symbol': self.symbols.get(to_currency, to_currency), 'error': None}
        try:
            amount_in_eur = float(amount) / self.exchange_rates[from_currency]
            converted_amount = amount_in_eur * self.exchange_rates[to_currency]
            logger.info(f'Konvertiert: {amount} {from_currency} = {converted_amount:.2f} {to_currency}')
            return {'amount': converted_amount, 'symbol': self.symbols.get(to_currency, to_currency), 'error': None}
        except ZeroDivisionError:
            error_msg = f'Fehlerhafter Wechselkurs für {from_currency} (Division durch Null).'
            logger.error(error_msg)
            return {'error': error_msg, 'amount': amount, 'symbol': original_symbol}
        except Exception as e:
            error_msg = f'Unbekannter Fehler bei der Währungsumrechnung: {str(e)}'
            logger.error(error_msg, exc_info=True)
            return {'error': error_msg, 'amount': float(amount), 'symbol': original_symbol}

    def update_rates(self, new_rates):
        """
        Aktualisiert die Wechselkurse.

        Args:
            new_rates (dict): Wörterbuch mit neuen Wechselkursen
        """
        self.exchange_rates.update(new_rates)
        logger.info(f'Wechselkurse aktualisiert: {new_rates}')

    def save_rates(self, filename='exchange_rates.json'):
        """
        Speichert die aktuellen Wechselkurse in einer JSON-Datei.

        Args:
            filename (str): Name der Zieldatei
        """
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            src_dir = os.path.dirname(current_dir)
            project_root_converter = os.path.dirname(src_dir)
            target_file = os.path.join(project_root_converter, filename)
            with open(target_file, 'w') as f:
                json.dump(self.exchange_rates, f, indent=4)
            logger.info(f'Wechselkurse gespeichert in {target_file}')
        except Exception as e:
            logger.error(f'Fehler beim Speichern der Wechselkurse: {str(e)}')

    def load_rates(self, filename='exchange_rates.json'):
        """
        Lädt Wechselkurse aus einer JSON-Datei.
        Args:
            filename (str): Name der Quelldatei
        """
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            src_dir = os.path.dirname(current_dir)
            project_root_converter = os.path.dirname(src_dir)
            source_file = os.path.join(project_root_converter, filename)
            with open(source_file, 'r') as f:
                self.exchange_rates = json.load(f)
            logger.info(f'Wechselkurse geladen aus {source_file}')
        except FileNotFoundError:
            logger.warning(f'Datei {source_file} nicht gefunden. Standardkurse werden verwendet.')
            self.exchange_rates = self.default_rates.copy()
        except Exception as e:
            logger.error(f'Fehler beim Laden der Wechselkurse aus {source_file}: {str(e)}. Standardkurse werden verwendet.')
            self.exchange_rates = self.default_rates.copy()

def run_experiment():
    """Führt das Experiment aus und protokolliert die Ergebnisse."""
    logger.info('=' * 50)
    logger.info('EXPERIMENT GESTARTET: Währungsumrechner')
    logger.info('=' * 50)
    converter = CurrencyConverter()
    test_cases = [(100, 'EUR', 'USD'), (50, 'USD', 'EUR'), (75, 'GBP', 'JPY'), (1000, 'JPY', 'CHF'), (100, 'EUR', 'RUB'), (100, 'EUR', 'XYZ'), (100, 'ABC', 'EUR')]
    results = []
    for amount, from_curr, to_curr in test_cases:
        result_dict = converter.convert(amount, from_curr, to_curr)
        if result_dict.get('error'):
            results.append({'original': f'{amount} {from_curr}', 'error': result_dict['error'], 'success': False})
        else:
            results.append({'original': f"{amount} {from_curr}", 'converted': f"{result_dict['amount']:.2f} {result_dict['symbol']}", 'success': True})
    logger.info('Testergebnisse:')
    for i, result in enumerate(results, 1):
        if result['success']:
            logger.info(f"Test {i}: {result['original']} = {result['converted']}")
        else:
            logger.info(f"Test {i}: {result['original']} -> FEHLER: {result['error']}")
    summary = f"## Währungsumrechner-Experiment\n\nGetestet am: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n### Ergebnisse:\n| Nr. | Original | Ergebnis |\n|-----|----------|----------|\n"
    for i, result in enumerate(results, 1):
        if result['success']:
            summary += f"| {i} | {result['original']} | {result['converted']} |\n"
        else:
            summary += f"| {i} | {result['original']} | FEHLER: {result['error']} |\n"
    summary += "\n### Integration:\n1. Die Klasse CurrencyConverter ist in src/features/currency_converter.py.\n2. Importiere in main.py: `from src.features.currency_converter import CurrencyConverter`\n3. Erstelle eine Instanz in main.py (z.B. in display_balance): `converter = CurrencyConverter()`\n4. Verwende die convert-Methode: `result_dict = converter.convert(100, 'EUR', 'USD')`\n   Behandle das `result_dict` (prüfe auf 'error', verwende 'amount' und 'symbol').\n"
    results_md_filename = 'currency_experiment_results.md'
    results_md_filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), results_md_filename)
    with open(os.path.join(os.path.dirname(__file__), 'currency_experiment_results.md'), 'w') as f:
        f.write(summary)
    logger.info('=' * 50)
    logger.info('EXPERIMENT BEENDET: Währungsumrechner')
    logger.info('=' * 50)
    logger.info(f'Zusammenfassung gespeichert in currency_experiment_results.md')
    logger.info('Um diese Ergebnisse in die README zu integrieren, führe aus:')
    logger.info('python update_readme.py --section experimente --file experiments/currency_experiment_results.md')
if __name__ == '__main__':
    run_experiment()
