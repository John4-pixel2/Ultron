## Währungsumrechner-Experiment

Getestet am: 2025-05-28 00:46:06

### Ergebnisse:
| Nr. | Original | Ergebnis |
|-----|----------|----------|
| 1 | 100 EUR | 108.00 $ |
| 2 | 50 USD | 46.30 € |
| 3 | 75 GBP | 14117.65 ¥ |
| 4 | 1000 JPY | 6.00 CHF |
| 5 | 100 EUR | 9000.00 ₽ |
| 6 | 100 EUR | FEHLER: Zielwährung XYZ nicht unterstützt |
| 7 | 100 ABC | FEHLER: Quellwährung ABC nicht unterstützt |

### Integration:
1. Die Klasse CurrencyConverter ist in src/features/currency_converter.py.
2. Importiere in main.py: `from src.features.currency_converter import CurrencyConverter`
3. Erstelle eine Instanz in main.py (z.B. in display_balance): `converter = CurrencyConverter()`
4. Verwende die convert-Methode: `result_dict = converter.convert(100, 'EUR', 'USD')`
   Behandle das `result_dict` (prüfe auf 'error', verwende 'amount' und 'symbol').
