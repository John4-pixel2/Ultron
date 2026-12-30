"""
Currency Conversion Module

This module provides a simple currency converter.
For this initial version, it uses hardcoded exchange rates for demonstration purposes.
In a real-world application, this would be replaced with a live API call.
"""


class CurrencyConverter:
    """Handles currency conversion logic."""

    def __init__(self):
        self.dummy_rates = {
            "USD": 1.08,
            "GBP": 0.85,
            "JPY": 164.5,
            "CHF": 0.97,
            "EUR": 1.0,
        }

    def get_available_currencies(self) -> list[str]:
        """Returns a list of available currencies."""
        return sorted(list(self.dummy_rates.keys()))

    def convert(
        self, amount: float, from_currency: str, to_currency: str
    ) -> float | None:
        """Converts an amount from one currency to another."""
        if from_currency not in self.dummy_rates or to_currency not in self.dummy_rates:
            return None
        amount_in_eur = amount / self.dummy_rates[from_currency]
        converted_amount = amount_in_eur * self.dummy_rates[to_currency]
        return round(converted_amount, 2)


if __name__ == "__main__":
    converter = CurrencyConverter()
    print(f"Available currencies: {converter.get_available_currencies()}")
    AMOUNT_TO_CONVERT = 100
    FROM_CURR = "USD"
    TO_CURR = "JPY"
    result = converter.convert(amount_to_convert, from_curr, to_curr)
    if result is not None:
        print(f"{amount_to_convert} {from_curr} is equal to {result} {to_curr}")
    else:
        print("Conversion failed. Invalid currency specified.")
