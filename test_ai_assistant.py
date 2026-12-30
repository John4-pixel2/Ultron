from scripts.ai_assistant import AIDeveloper


def main():
    try:
        assistant = AIDeveloper()
        task = "\n        Create a Python function called 'calculate_fibonacci' that:\n        1. Takes an integer n as input\n        2. Returns the nth Fibonacci number\n        3. Includes type hints and a docstring\n        4. Handles edge cases (negative numbers, non-integers, etc.)\n        "
        print("Generating Fibonacci function...")
        fibonacci_code = assistant.generate_code(task)
        print("\nGenerated Fibonacci function:")
        print(fibonacci_code)
        print("\nGenerating tests...")
        test_code = assistant.write_tests(fibonacci_code)
        print("\nGenerated tests:")
        print(test_code)
    except Exception as e:
        print(f"Error: {e}")
        print("\nPlease make sure you have set up your OpenAI API key in the .env file")


if __name__ == "__main__":
    main()
