"""Test different API key formats with Qwen API."""

import os

import dashscope


def test_key(api_key, description):
    print(f"\nTesting key: {description}")
    print(f"Key: {api_key[:5]}...{(api_key[-5:] if len(api_key) > 10 else api_key)}")
    try:
        dashscope.api_key = api_key
        response = dashscope.Generation.call(
            model="qwen-max",
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=5,
        )
        print(f"Status: {response.status_code}")
        print(f"Message: {response.message}")
        return True
    except Exception as e:
        print(f"Error: {str(e)}")
        return False


def main():
    test_cases = [
        ("sk-or-v1-88", "Original key"),
        ("sk-or-v1-88" + "0" * 53, "Extended key (64 chars)"),
        (os.environ.get("QWEN_API_KEY", ""), "Environment variable"),
        (os.environ.get("OLD_QWEN_API", ""), "Old Qwen API key"),
    ]
    print("=== Testing API Key Formats ===\n")
    for key, desc in test_cases:
        if not key:
            print(f"\nSkipping {desc}: Key not provided")
            continue
        success = test_key(key, desc)
        if success:
            print(f"✅ {desc} worked!")
            return
    print(
        "\n❌ None of the provided keys worked. Please check your API key and try again."
    )


if __name__ == "__main__":
    main()
