import json

import requests


def fetch_dummy_json(url: str):
    """Fetches data from a dummy JSON API."""
    print(f"--- Testing Data Extraction from: {url} ---")
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        print("✅ Success! Received data.")
        print(json.dumps(data.get("products", [])[:3], indent=2))
    except requests.exceptions.RequestException as e:
        print(f"🔴 FAILED: Could not connect to the API. Error: {e}")
    except json.JSONDecodeError:
        print("🔴 FAILED: Could not parse the response as JSON.")


if __name__ == "__main__":
    fetch_dummy_json("https://dummyjson.com/products")
