import json

import requests


class RetrievalAgent:
    """A sub-agent that fetches and processes data from URLs."""

    def fetch_and_summarize(self, url: str) -> dict:
        """
        Fetches data from a URL, expecting a JSON response with a 'products' key.

        Returns:
            A dictionary containing ONLY the list of products on success,
            or an empty list on failure.
        """
        print(f"INFO: RetrievalAgent fetching data from {url}...")
        try:
            response = requests.get(url, timeout=15)
            response.raise_for_status()
            data = response.json()
            products = data.get("products", [])
            summary = f"Successfully retrieved data from {url}. Found {len(products)} products."
            print(f"INFO: RetrievalAgent Summary: {summary}")
            return {"products": products}
        except requests.exceptions.HTTPError as e:
            print(
                f"ERROR: HTTP Error occurred: {e.response.status_code} - {e.response.reason}"
            )
            return {"products": []}
        except requests.exceptions.ConnectionError:
            print(
                f"ERROR: Connection Error. Could not connect to {url}. Please check the network."
            )
            return {"products": []}
        except requests.exceptions.Timeout:
            print(f"ERROR: Request timed out while trying to fetch data from {url}.")
            return {"products": []}
        except requests.RequestException as e:
            print(f"ERROR: Could not fetch data from {url}. Error: {e}")
            return {"products": []}
        except json.JSONDecodeError:
            print("ERROR: The response from the URL was not valid JSON.")
            return {"products": []}
