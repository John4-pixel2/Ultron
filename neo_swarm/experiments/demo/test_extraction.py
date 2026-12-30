import json

import requests


def test_dummy_json_extraction():
    """Tests basic data retrieval from dummyjson.com."""
    url = "https://dummyjson.com/products/1"
    print(f"--- Testing data extraction from {url} ---")
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        print("✅ Success! Received data:")
        print(json.dumps(data, indent=2))
        return "Extraction successful."
    except requests.exceptions.RequestException as e:
        error_message = f"🔴 FAILED: Could not connect. Error: {e}"
        print(error_message)
        return error_message


if __name__ == "__main__":
    test_dummy_json_extraction()
