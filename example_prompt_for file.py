import os
import sys

try:
    _current_script_path = os.path.abspath(__file__)
    PROJECT_ROOT = os.path.dirname(_current_script_path)
    if "src" not in os.listdir(PROJECT_ROOT):
        PROJECT_ROOT = os.path.dirname(PROJECT_ROOT)
    if PROJECT_ROOT not in sys.path:
        sys.path.insert(0, PROJECT_ROOT)
except Exception as e:
    print(
        f"Error setting up project root: {e}. Ensure the script can find your project structure."
    )
    PROJECT_ROOT = "."
try:
    from groq import Groq

    groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
except ImportError:
    print("Groq library not installed. pip install groq")
    groq_client = None
except Exception as e:
    print(f"Error initializing Groq client: {e}")
    groq_client = None


def ask_groq_generic(
    system_prompt_content, user_prompt_content, model="llama3-8b-8192"
):
    if not groq_client:
        return "Groq client not initialized. Cannot make API call."
    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt_content},
                {"role": "user", "content": user_prompt_content},
            ],
            model=model,
            temperature=0.5,
            max_tokens=1500,
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"Error communicating with Groq API: {e}"


def get_file_content(file_path_relative_to_project_root):
    """Reads and returns the content of a specified file."""
    full_path = os.path.join(PROJECT_ROOT, file_path_relative_to_project_root)
    try:
        with open(full_path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return f"Error: File not found at {full_path}"
    except Exception as e:
        return f"Error reading file {full_path}: {e}"


if __name__ == "__main__":
    target_file_path = "src/accounts/manage_accounts.py"
    file_content = get_file_content(target_file_path)
    if "Error:" in file_content:
        print(file_content)
    else:
        system_prompt_file_explanation = (
            "You are a Python code explanation assistant. Be concise and clear."
        )
        user_prompt_file_explanation = f"\n        Here is the content of the file '{target_file_path}':\n\n        {file_content}\n\n        Please explain what this file does and its main functions.\n        "
        explanation = ask_groq_generic(
            system_prompt_file_explanation, user_prompt_file_explanation
        )
        print("\n=== File Explanation ===")
        print(explanation)
