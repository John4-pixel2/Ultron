"""Module for ai context loader."""

import os

_current_script_path = os.path.abspath(__file__)
_features_dir = os.path.dirname(_current_script_path)
_src_dir = os.path.dirname(_features_dir)
_project_root = os.path.dirname(_src_dir)
DEFAULT_CONTEXT_FILE_NAME = "context_for_ai.txt"
DEFAULT_CONTEXT_FILE_PATH = os.path.join(_project_root, DEFAULT_CONTEXT_FILE_NAME)


def load_ai_context_from_file(filepath: str = DEFAULT_CONTEXT_FILE_PATH) -> str:
    """
    Loads the AI context from the specified file.

    Args:
        filepath (str): The path to the context file.
                        Defaults to 'context_for_ai.txt' in the project root.

    Returns:
        str: The content of the context file.
             Returns a warning message and an empty string if the file is not found or unreadable.
    """
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        error_message = f"Warning: AI context file not found at '{filepath}'. AI features might lack full context."
        print(error_message)
        return "AI Context file not found. Application context is unavailable."
    except Exception as e:
        error_message = f"Warning: Error reading AI context file at '{filepath}': {e}. AI features might lack full context."
        print(error_message)
        return "Error loading AI Context. Application context is unavailable."


def get_ai_context() -> str:
    """
    Retrieves the AI context string from the default context file.

    This function is intended to be the primary way other modules
    access the application's AI context.

    Returns:
        str: The content of the AI context file.
    """
    return load_ai_context_from_file()


if __name__ == "__main__":
    print(f"Attempting to load AI context from: {DEFAULT_CONTEXT_FILE_PATH}")
    CREATED_DUMMY_FILE = False
    if not os.path.exists(DEFAULT_CONTEXT_FILE_PATH):
        print(
            f"'{DEFAULT_CONTEXT_FILE_NAME}' not found. Creating a dummy file for testing..."
        )
        try:
            with open(DEFAULT_CONTEXT_FILE_PATH, "w", encoding="utf-8") as f:
                f.write(
                    "This is a dummy AI context for the PythonProject10 banking app.\nCapabilities include: Account creation, Login, Deposits, Withdrawals, Transfers, Sub-accounts.\nThe app supports multiple languages and currency conversion."
                )
            CREATED_DUMMY_FILE = True
            print(
                f"Dummy '{DEFAULT_CONTEXT_FILE_NAME}' created successfully at '{DEFAULT_CONTEXT_FILE_PATH}'."
            )
        except Exception as e:
            print(f"Could not create dummy context file: {e}")
    context = get_ai_context()
    print("\n--- Loaded AI Context ---")
    print(context)
    print("------------------------")
    if created_dummy_file:
        try:
            os.remove(DEFAULT_CONTEXT_FILE_PATH)
            print(f"Dummy '{DEFAULT_CONTEXT_FILE_NAME}' removed.")
        except Exception as e:
            print(f"Could not remove dummy context file: {e}")
