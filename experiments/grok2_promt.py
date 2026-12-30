import json
import os
import sys

from groq import Groq

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
DEFAULT_MODEL = "llama3-8b-8192"
try:
    GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY environment variable not found. Please set it using 'export GROQ_API_KEY=your_key'"
        )
    groq_client = Groq(api_key=GROQ_API_KEY)
    print("✅ Groq client initialized successfully.")
except (ValueError, Exception) as e:
    print(f"❌ Error initializing Groq client: {e}")
    print("Please ensure 'pip install groq' is run and GROQ_API_KEY is set.")
    groq_client = None


def get_ai_response(
    system_prompt: str, user_prompt: str, model: str = DEFAULT_MODEL
) -> str:
    """
    Sends a structured prompt to the Groq API and returns the AI's response.
    """
    if not groq_client:
        return "Groq client is not available."
    try:
        print("\n" + "=" * 20 + " Sending Request to Groq " + "=" * 20)
        print(f"System Prompt: {system_prompt[:100]}...")
        print(f"User Prompt: {user_prompt[:100]}...")
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            model=model,
            temperature=0.2,
            max_tokens=1024,
        )
        response_content = chat_completion.choices[0].message.content
        print("✅ Received response from Groq.")
        return response_content
    except Exception as e:
        print(f"❌ An error occurred while communicating with Groq: {e}")
        return f"API Error: {e}"


def create_sample_bank_account_data() -> dict:
    """
    Creates a sample dictionary representing a BankAccount object,
    similar to what your `to_dict()` method would produce.
    """
    return {
        "next_id": 8,
        "accounts": {
            "1": {
                "id": 1,
                "owner": "Johannes Schreiber",
                "balance": 2640.0,
                "account_type": "Savings",
                "address": {
                    "street": "Hausdorffstraße 81",
                    "city": "Bonn",
                    "state": "Germany",
                    "postal_code": "53129",
                    "country": "Germany",
                },
                "customer_number": 63616032,
                "sub_accounts": {"Main": 2240.0, "Insurance": 400.0},
                "transaction_history": [
                    {
                        "type": "transfer",
                        "amount": 400.0,
                        "date": "2025-05-07 15:54:53",
                        "from": "Main",
                        "to": "Insurance",
                    },
                    {
                        "type": "withdrawal",
                        "amount": 400.0,
                        "date": "2025-05-07 15:56:06",
                        "sub_account": "Insurance",
                    },
                    {
                        "type": "deposit",
                        "amount": 400.0,
                        "date": "2025-05-07 15:57:12",
                        "sub_account": "Insurance",
                    },
                    {
                        "type": "deposit",
                        "amount": 100.0,
                        "date": "2025-05-08 00:57:17",
                        "sub_account": "Main",
                    },
                    {
                        "timestamp": "2025-05-16T17:03:23.190213",
                        "type": "Deposit",
                        "amount": 500.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 2200.0,
                    },
                    {
                        "timestamp": "2025-05-16T19:14:11.167547",
                        "type": "Deposit",
                        "amount": 10.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 2210.0,
                    },
                    {
                        "timestamp": "2025-05-28T01:48:22.349386",
                        "type": "Deposit",
                        "amount": 10.0,
                        "sub_account": "Main",
                        "new_balance_sub": 2220.0,
                        "new_balance_total": 2620.0,
                    },
                    {
                        "timestamp": "2025-05-28T08:55:57.734280",
                        "type": "Deposit",
                        "amount": 10.0,
                        "sub_account": "Main",
                        "new_balance_sub": 2230.0,
                        "new_balance_total": 2630.0,
                    },
                    {
                        "timestamp": "2025-05-30T19:28:07.155070",
                        "type": "Deposit",
                        "amount": 10.0,
                        "sub_account": "Main",
                        "new_balance_sub": 2240.0,
                        "new_balance_total": 2640.0,
                    },
                ],
                "notes": [],
            },
            "2": {
                "id": 2,
                "owner": "Pezhman",
                "balance": 2003.0,
                "account_type": "Business",
                "address": {
                    "street": "q",
                    "city": "q",
                    "state": "s",
                    "postal_code": "3455",
                    "country": "DE",
                },
                "customer_number": 67670826,
                "sub_accounts": {"Main": 2003.0},
                "transaction_history": [
                    {
                        "timestamp": "2025-05-16T15:34:41.210639",
                        "type": "Account created",
                        "amount": 0.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 3.0,
                    },
                    {
                        "timestamp": "2025-05-16T18:46:33.135592",
                        "type": "Deposit",
                        "amount": 2000.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 2003.0,
                    },
                ],
                "notes": [],
            },
            "3": {
                "id": 3,
                "owner": "Peter Pan",
                "balance": 600.0,
                "account_type": "Checking",
                "address": {
                    "street": "panstreet",
                    "city": "Berlin",
                    "state": "Germany",
                    "postal_code": "11111",
                    "country": "Ger",
                },
                "customer_number": 43108657,
                "sub_accounts": {"Main": 400.0, "Savings": 200.0},
                "transaction_history": [
                    {
                        "type": "withdrawal",
                        "amount": 300.0,
                        "date": "2025-05-08 00:55:10",
                        "sub_account": "Main",
                    },
                    {
                        "type": "withdrawal",
                        "amount": 100.0,
                        "date": "2025-05-08 00:57:17",
                        "sub_account": "Main",
                    },
                    {
                        "timestamp": "2025-05-24T01:34:06.013040",
                        "type": "Deposit",
                        "amount": 200.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 800.0,
                    },
                    {
                        "timestamp": "2025-05-24T01:36:05.743470",
                        "type": "Transfer to new sub-account",
                        "amount": 200.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 600.0,
                    },
                    {
                        "timestamp": "2025-05-24T01:36:05.743640",
                        "type": "Sub-account created",
                        "amount": 200.0,
                        "sub_account": "Savings",
                        "balance_after_transaction": 200.0,
                    },
                    {
                        "timestamp": "2025-05-28T04:52:14.664527",
                        "type": "Withdrawal",
                        "amount": 200.0,
                        "sub_account": "Main",
                        "new_balance_sub": 400.0,
                        "new_balance_total": 600.0,
                    },
                ],
                "notes": [],
            },
            "4": {
                "id": 4,
                "owner": "Johannes Mohamadi",
                "balance": 3899.0,
                "account_type": "Savings",
                "address": {
                    "street": "Weimarer Straße",
                    "city": "Berlin",
                    "state": "Berlin",
                    "postal_code": "10628",
                    "country": "Germany",
                },
                "customer_number": 40252758,
                "sub_accounts": {"Main": 3899.0},
                "transaction_history": [
                    {
                        "timestamp": "2025-05-16T15:34:41.210647",
                        "type": "Account created",
                        "amount": 0.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 5000.0,
                    },
                    {
                        "timestamp": "2025-05-20T13:28:33.592404",
                        "type": "Withdrawal",
                        "amount": 1.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 4999.0,
                    },
                    {
                        "timestamp": "2025-05-20T13:30:13.437101",
                        "type": "Withdrawal",
                        "amount": 100.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 4899.0,
                    },
                    {
                        "timestamp": "2025-05-29T16:20:56.383465",
                        "type": "Withdrawal",
                        "amount": 1000.0,
                        "sub_account": "Main",
                        "new_balance_sub": 3899.0,
                        "new_balance_total": 3899.0,
                    },
                ],
                "notes": [],
            },
            "5": {
                "id": 5,
                "owner": "Sandra Meloni",
                "balance": 2160.0,
                "account_type": "Savings",
                "address": {
                    "street": "Hillstreet 7",
                    "city": "Berlin",
                    "state": "NRW",
                    "postal_code": "53129",
                    "country": "Germany",
                },
                "customer_number": 52635325,
                "sub_accounts": {"Main": 2160.0},
                "transaction_history": [
                    {
                        "timestamp": "2025-05-16T15:37:31.114410",
                        "type": "Account created",
                        "amount": 0.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 2000.0,
                    },
                    {
                        "timestamp": "2025-05-16T18:37:28.900276",
                        "type": "Deposit",
                        "amount": 1000.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 3000.0,
                    },
                    {
                        "timestamp": "2025-05-16T18:37:47.704037",
                        "type": "Withdrawal",
                        "amount": 500.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 2500.0,
                    },
                    {
                        "timestamp": "2025-05-16T18:38:05.243528",
                        "type": "Withdrawal",
                        "amount": 1000.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 1500.0,
                    },
                    {
                        "timestamp": "2025-05-16T19:14:11.166880",
                        "type": "Deposit",
                        "amount": 50.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 1550.0,
                    },
                    {
                        "timestamp": "2025-05-16T19:14:11.167543",
                        "type": "Withdrawal",
                        "amount": 10.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 1540.0,
                    },
                    {
                        "timestamp": "2025-05-20T18:04:28.468056",
                        "type": "Withdrawal",
                        "amount": 500.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 1040.0,
                    },
                    {
                        "timestamp": "2025-05-28T01:48:22.348155",
                        "type": "Deposit",
                        "amount": 50.0,
                        "sub_account": "Main",
                        "new_balance_sub": 1090.0,
                        "new_balance_total": 1090.0,
                    },
                    {
                        "timestamp": "2025-05-28T01:48:22.349380",
                        "type": "Withdrawal",
                        "amount": 10.0,
                        "sub_account": "Main",
                        "new_balance_sub": 1080.0,
                        "new_balance_total": 1080.0,
                    },
                    {
                        "timestamp": "2025-05-28T08:55:57.733182",
                        "type": "Deposit",
                        "amount": 50.0,
                        "sub_account": "Main",
                        "new_balance_sub": 1130.0,
                        "new_balance_total": 1130.0,
                    },
                    {
                        "timestamp": "2025-05-28T08:55:57.734274",
                        "type": "Withdrawal",
                        "amount": 10.0,
                        "sub_account": "Main",
                        "new_balance_sub": 1120.0,
                        "new_balance_total": 1120.0,
                    },
                    {
                        "timestamp": "2025-05-29T16:20:56.384789",
                        "type": "Deposit",
                        "amount": 1000.0,
                        "sub_account": "Main",
                        "new_balance_sub": 2120.0,
                        "new_balance_total": 2120.0,
                    },
                    {
                        "timestamp": "2025-05-30T19:28:07.152782",
                        "type": "Deposit",
                        "amount": 50.0,
                        "sub_account": "Main",
                        "new_balance_sub": 2170.0,
                        "new_balance_total": 2170.0,
                    },
                    {
                        "timestamp": "2025-05-30T19:28:07.155064",
                        "type": "Withdrawal",
                        "amount": 10.0,
                        "sub_account": "Main",
                        "new_balance_sub": 2160.0,
                        "new_balance_total": 2160.0,
                    },
                ],
                "notes": [],
            },
            "6": {
                "id": 6,
                "owner": "Lisa Schreiner",
                "balance": 4000.0,
                "account_type": "Checking",
                "address": {
                    "street": "Müllerstraße ",
                    "city": "Bonn",
                    "state": "nana",
                    "postal_code": "471",
                    "country": "DE",
                },
                "customer_number": 28519941,
                "sub_accounts": {"Main": 4000.0},
                "transaction_history": [
                    {
                        "timestamp": "2025-05-17T01:22:17.094693",
                        "type": "Account created",
                        "amount": 0.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 3000.0,
                    },
                    {
                        "timestamp": "2025-05-20T18:04:28.468771",
                        "type": "Deposit",
                        "amount": 500.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 3500.0,
                    },
                    {
                        "timestamp": "2025-05-24T01:19:05.054315",
                        "type": "Deposit",
                        "amount": 500.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 4000.0,
                    },
                ],
                "notes": [],
            },
            "7": {
                "id": 7,
                "owner": "James Joyce",
                "balance": 1100.0,
                "account_type": "Checking",
                "address": {
                    "street": "Joycestraße 7",
                    "city": "Bonn",
                    "state": "NRW",
                    "postal_code": "53129",
                    "country": "Deutschland",
                },
                "customer_number": 98544289,
                "sub_accounts": {"Main": 1100.0},
                "transaction_history": [
                    {
                        "timestamp": "2025-05-24T01:30:18.199326",
                        "type": "Account created",
                        "amount": 0.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 0.0,
                    },
                    {
                        "timestamp": "2025-05-24T01:31:53.193502",
                        "type": "Deposit",
                        "amount": 1500.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 1500.0,
                    },
                    {
                        "timestamp": "2025-05-24T01:32:06.716180",
                        "type": "Withdrawal",
                        "amount": 200.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 1300.0,
                    },
                    {
                        "timestamp": "2025-05-24T01:34:06.012985",
                        "type": "Withdrawal",
                        "amount": 200.0,
                        "sub_account": "Main",
                        "balance_after_transaction": 1100.0,
                    },
                ],
                "notes": [],
            },
        },
    }


def load_json_file(file_path):
    """Load JSON data from a file."""
    try:
        with open(file_path, "r") as file:
            return json.load(file)
    except Exception as e:
        print(f"❌ Error loading JSON file: {e}")
        return None


if __name__ == "__main__":
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        account_data = load_json_file(file_path)
        if not account_data:
            print("Falling back to sample data...")
            account_data = create_sample_bank_account_data()
    else:
        account_data = create_sample_bank_account_data()
    account_data = create_sample_bank_account_data()
    transaction_counts = {}
    for account_id, account in account_data["accounts"].items():
        owner = account["owner"]
        count = len(account["transaction_history"])
        transaction_counts[owner] = count
        account["transaction_count"] = count
    max_owner = max(transaction_counts, key=transaction_counts.get)
    max_count = transaction_counts[max_owner]
    account_data["transaction_statistics"] = {
        "user_with_most_transactions": max_owner,
        "most_transactions_count": max_count,
        "all_transaction_counts": transaction_counts,
    }
    account_data_json_string = json.dumps(account_data, indent=2)
    print("\n--- Interactive Banking AI Assistant ---")
    print("Ask questions about the sample bank account data.")
    print("Type 'exit' or 'quit' to end the session.")
    system_prompt = "You are an expert AI assistant for a banking application. You will be given a user's question and a JSON object containing their bank account data. Your tasks are to:\n1. Understand the user's question.\n2. Analyze the provided JSON data to find the answer.\n3. For questions about transaction counts, use the pre-calculated 'transaction_count' field in each account or the 'transaction_statistics' at the top level of the data.\n4. Provide a clear, concise answer. If the user asks for code, provide a complete, copyable Python code block."
    while True:
        user_question = input("\nYour Question: ").strip()
        if user_question.lower() in ["exit", "quit"]:
            print("👋 Goodbye!")
            break
        full_user_prompt = f"Here is my question: '{user_question}'\n\nPlease use the following JSON data to answer it:\n```json\n{account_data_json_string}\n```"
        ai_response = get_ai_response(system_prompt, full_user_prompt)
        print("\n--- AI Response ---")
        print(ai_response)
