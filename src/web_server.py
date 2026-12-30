"""
Main web server for the AQUAL Banking App.
This server uses Flask to serve the HTML templates and handle application logic.
"""

import os
import sys
from pathlib import Path

from flask import Flask, redirect, render_template, request, session, url_for

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.accounts.manage_accounts import BankAccount
from src.ai.chatbot_manager import get_assistant_for_user
from src.ai.grok_interface import GrokAPIClient

template_dir = PROJECT_ROOT / "templates"
app = Flask(__name__, template_folder=str(template_dir))
app.secret_key = "super_secret_key_for_mvp"
ACCOUNTS_DB = {
    "1001": BankAccount(
        account_id=1, owner="Alice", initial_balance=5000.0, customer_number="1001"
    ),
    "9999": BankAccount(
        account_id=99,
        owner="Mr. Manager",
        initial_balance=1000000.0,
        customer_number="9999",
    ),
}
ACCOUNTS_DB["9999"].is_manager = True


@app.route("/")
def index():
    if "customer_number" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/login", methods=["POST"])
def login():
    customer_number = request.form.get("customer_number")
    if customer_number in ACCOUNTS_DB:
        session["customer_number"] = customer_number
        return redirect(url_for("dashboard"))
    else:
        return render_template(
            "partials/login_form_error.html", error="Invalid customer number."
        )


@app.route("/dashboard")
def dashboard():
    customer_number = session.get("customer_number")
    if not customer_number:
        return redirect(url_for("index"))
    account = ACCOUNTS_DB.get(customer_number)
    if not account:
        session.clear()
        return redirect(url_for("index"))
    return render_template("partials/dashboard.html", account=account.to_dict())


@app.route("/chat", methods=["POST"])
def chat():
    customer_number = session.get("customer_number")
    if not customer_number:
        return ("<div>Authentication error</div>", 401)
    account = ACCOUNTS_DB.get(customer_number)
    if not account:
        return ("<div>Account not found</div>", 401)
    user_prompt = request.form.get("prompt", "")
    if not user_prompt:
        return ("<div>Empty prompt</div>", 400)
    try:
        ai_client = GrokAPIClient()
        expert_name, system_prompt, use_tools = get_assistant_for_user(
            account, user_prompt, ai_client
        )
        ai_response_text = (
            f"({expert_name}): You said '{user_prompt}'. This is a simulated response."
        )
    except Exception:
        ai_response_text = f"AI Client not configured. You said: '{user_prompt}'"
    return render_template("partials/ai_chat_bubble.html", response=ai_response_text)


@app.route("/deposit", methods=["POST"])
def deposit():
    customer_number = session.get("customer_number")
    if not customer_number:
        return ("<div>Authentication error</div>", 401)
    account = ACCOUNTS_DB.get(customer_number)
    if not account:
        return ("<div>Account not found</div>", 401)
    try:
        amount = float(request.form.get("amount", "0"))
    except (ValueError, TypeError):
        return render_template(
            "partials/deposit_response.html",
            success=False,
            message="Invalid amount entered.",
        )
    success, message = account.deposit(amount)
    return render_template(
        "partials/deposit_response.html",
        success=success,
        message=message,
        new_balance=account.get_total_balance(),
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True, port=5001)
