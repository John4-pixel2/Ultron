"""Module for new2."""


def start_customer_ai_chat(account: BankAccount):
    """
    Starts a secure, restricted AI chat session for a customer,
    using only their personal account data as context.
    """
    if not Groq:
        print(get_text("ai_chat_not_available", "AI chat is currently unavailable."))
        return
    customer_context = {
        "owner": account.owner,
        "account_type": account.account_type,
        "sub_accounts": account.sub_accounts,
        "transaction_history": account.transaction_history[-10:],
    }
    context_str = json.dumps(customer_context, indent=2)
    system_prompt = "You are a helpful banking assistant. You will answer questions ONLY based on the JSON data provided about the user's account. Do NOT invent or infer information. Do NOT discuss programming, code, or the application's structure. Your role is to help the user understand their account activity."
    print(
        get_text(
            "feature_not_implemented",
            "The customer AI chat is not fully implemented yet.",
        )
    )


def start_customer_ai_chat(account: BankAccount):
    """
    Starts a secure, restricted AI chat session for a customer,
    using only their personal account data as context.
    """
    if not Groq:
        print(get_text("ai_chat_not_available", "AI chat is currently unavailable."))
        return
    customer_context = {
        "owner": account.owner,
        "account_type": account.account_type,
        "sub_accounts": account.sub_accounts,
        "transaction_history": account.transaction_history[-10:],
    }
    context_str = json.dumps(customer_context, indent=2)
    system_prompt = "You are a helpful banking assistant. You will answer questions ONLY based on the JSON data provided about the user's account. Do NOT invent or infer information. Do NOT discuss programming, code, or the application's structure. Your role is to help the user understand their account activity."
    print(
        get_text(
            "feature_not_implemented",
            "The customer AI chat is not fully implemented yet.",
        )
    )
