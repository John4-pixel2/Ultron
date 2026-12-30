## Währungsumrechner-Experiment

Getestet am: 2025-05-28 01:45:06

### Ergebnisse:
| Nr. | Original | Ergebnis |
|-----|----------|----------|
| 1 | 100 EUR | 108.00 USD |
| 2 | 50 USD | 46.30 EUR |
| 3 | 75 GBP | 14117.65 JPY |
| 4 | 1000 JPY | 6.00 CHF |

### Integration:
1. Kopiere die Klasse CurrencyConverter in utils/currency.py
2. Importiere in main.py: `from utils.currency import CurrencyConverter`
3. Erstelle eine Instanz: `converter = CurrencyConverter()`
4. Verwende die convert-Methode: `result = converter.convert(100, 'EUR', 'USD')`
