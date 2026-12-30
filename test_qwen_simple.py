"""
Simple test for Qwen API connectivity.
"""

import os

import dashscope


def main():
    api_key = os.environ.get("QWEN_API_KEY")
    if not api_key:
        print("Error: QWEN_API_KEY environment variable not set")
        return False
    print(f"Using API key: {api_key[:5]}...{api_key[-5:]}")
    dashscope.api_key = api_key
    try:
        print("\nTesting API connectivity...")
        response = dashscope.Generation.call(
            model="qwen-max",
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=5,
        )
        print(f"\nResponse status: {response.status_code}")
        print(f"Response message: {response.message}")
        if hasattr(response, "output"):
            print(f"Response output: {response.output}")
        return True
    except Exception as e:
        print(f"\nError: {str(e)}")
        return False


if __name__ == "__main__":
    print("=== Qwen API Simple Test ===\n")
    success = main()
    if success:
        print("\n✅ Test completed successfully!")
    else:
        print("\n❌ Test failed.")
