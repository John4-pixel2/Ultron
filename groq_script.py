import os

from groq import Groq

try:
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
except Exception as e:
    print(f"Error initializing Groq client: {e}")
    print(
        "Please ensure the 'groq' library is installed (pip install groq) and GROQ_API_KEY is set."
    )
    exit()


def ask_groq(system_prompt_content, user_prompt_content, model="llama3-8b-8192"):
    """
    Sends a structured prompt to the Groq API and returns the response.
    """
    if not client:
        return "Groq client not initialized."
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt_content},
                {"role": "user", "content": user_prompt_content},
            ],
            model=model,
            temperature=0.7,
            max_tokens=1024,
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"Error communicating with Groq API: {e}"
