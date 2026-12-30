import requests


class CurrencyConverter:

    def __init__(self, use_live_api=True):
        self.symbols = {
            "EUR": "€",
            "USD": "$",
            "GBP": "£",
            "JPY": "¥",
            "CHF": "CHF",
            "RUB": "₽",
            "CNY": "¥",
        }
        self.manual_exchange_rates = {
            "EUR_USD": 1.08,
            "GBP_JPY": 188.235,
            "JPY_CHF": 0.006,
            "EUR_CHF": 0.96,
            "EUR_RUB": 98.0,
            "EUR_CNY": 7.8,
        }
        self.live_rates = {}
        self.use_live_api = use_live_api
        if self.use_live_api:
            try:
                self.fetch_live_rates()
            except requests.exceptions.RequestException as e:
                print(f"Could not fetch live rates: {e}. Falling back to manual rates.")
                self.use_live_api = False

    def fetch_live_rates(self, base_currency="USD"):
        """Fetches and stores live exchange rates from an API."""
        url = f"https://open.er-api.com/v6/latest/{base_currency}"
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        if data.get("result") == "success":
            self.live_rates = data["rates"]
            self.live_rates_base = base_currency
            print("Successfully updated live exchange rates.")
        else:
            print("Failed to fetch live rates from API. Using manual rates.")
            self.use_live_api = False

    def convert(self, amount: float, from_currency: str, to_currency: str) -> dict:
        from_currency = from_currency.upper()
        to_currency = to_currency.upper()
        target_symbol = self.symbols.get(to_currency, to_currency)
        try:
            amount = float(amount)
        except ValueError:
            return {"error": "Ungültiger Betrag für die Umrechnung."}
        if from_currency == to_currency:
            return {"amount": amount, "symbol": target_symbol}
        if self.use_live_api and self.live_rates:
            return self._convert_with_live_rates(
                amount, from_currency, to_currency, target_symbol
            )
        else:
            return self._convert_with_manual_rates(
                amount, from_currency, to_currency, target_symbol
            )

    def _convert_with_live_rates(
        self, amount: float, from_currency: str, to_currency: str, target_symbol: str
    ) -> dict:
        try:
            rate_from = self.live_rates.get(from_currency)
            rate_to = self.live_rates.get(to_currency)
            if not rate_from or not rate_to:
                return {
                    "error": f"Währung nicht in Live-Daten gefunden: {from_currency} oder {to_currency}"
                }
            converted_amount = amount / rate_from * rate_to
            return {"amount": converted_amount, "symbol": target_symbol}
        except Exception as e:
            return {"error": f"Live-Konvertierungsfehler: {str(e)}"}

    def _convert_with_manual_rates(
        self, amount: float, from_currency: str, to_currency: str, target_symbol: str
    ) -> dict:
        try:
            rate_key = f"{from_currency}_{to_currency}"
            if rate_key in self.manual_exchange_rates:
                converted_amount = amount * self.manual_exchange_rates[rate_key]
                return {"amount": converted_amount, "symbol": target_symbol}
            inverse_key = f"{to_currency}_{from_currency}"
            if inverse_key in self.manual_exchange_rates:
                rate = self.manual_exchange_rates[inverse_key]
                if rate == 0:
                    return {"error": "Division durch Null bei inverser Rate."}
                converted_amount = amount / rate
                return {"amount": converted_amount, "symbol": target_symbol}
            if from_currency != "EUR" and to_currency != "EUR":
                eur_result = self._convert_with_manual_rates(
                    amount, from_currency, "EUR", "€"
                )
                if "error" in eur_result:
                    return eur_result
                final_result = self._convert_with_manual_rates(
                    eur_result["amount"], "EUR", to_currency, target_symbol
                )
                return final_result
            return {
                "error": f"Keine manuelle Umrechnungsrate für {from_currency} zu {to_currency}"
            }
        except Exception as e:
            return {"error": f"Manuller Konvertierungsfehler: {str(e)}"}
