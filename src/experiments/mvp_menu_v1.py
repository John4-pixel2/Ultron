"""Module for new."""
import json
import os
import sys

_main_file_path = os.path.abspath(__file__)
_src_dir = os.path.dirname(_main_file_path)
_project_root = os.path.dirname(_src_dir)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)
from dev_tools import run_dev_tools_menu
from src.accounts.manage_accounts import BankAccount
from src.auth.login import login_user
from src.config import settings
from src.core.banking_system import BankingSystem
from src.features.currency_converter import CurrencyConverter

from app_utils.ai_logging import log_for_ai, setup_logging
from app_utils.i18n.language_tools import choose_language
from app_utils.i18n.texts import LANGUAGES, TEXTS

try:
    from groq import Groq
except ImportError:
    Groq = None
logger = setup_logging(__name__)
logger.info('Banking System application (main.py) started.')
log_for_ai('application_lifecycle', {'event': 'main_script_started', 'status': 'success'}, 'Banking system main.py has started and logging is initialized.')
_data_file_path = os.path.join(_project_root, 'bank_accounts.json')
banking_system = BankingSystem(filename=_data_file_path)
current_user: BankAccount | None = None
preferred_currency = 'EUR'
is_manager = False
MANAGER_PASSWORD = 'admin123'

def get_text(key, default_text_english='[Text Missing]'):
    """Gets text from TEXTS based on the currently set language."""
    return TEXTS.get(key, {}).get(settings.CURRENT_LANGUAGE, default_text_english)

def print_separator(char='=', length=72):
    """Prints a separator line for better readability in the terminal."""
    print(char * length)

def cli_choose_language():
    """Lets the user choose a language and updates the global settings."""
    new_language = choose_language()
    settings.CURRENT_LANGUAGE = new_language
    return new_language

def select_currency():
    """Lets the user select a currency for display."""
    print(f'\n{get_text('available_currencies_title', 'Available currencies:')}')
    currency_options = {'1': {'code': 'EUR', 'display': get_text('currency_eur', 'EUR (€)')}, '2': {'code': 'USD', 'display': get_text('currency_usd', 'USD ($)')}, '3': {'code': 'GBP', 'display': get_text('currency_gbp', 'GBP (£)')}, '4': {'code': 'JPY', 'display': get_text('currency_jpy', 'JPY (¥)')}, '5': {'code': 'CHF', 'display': get_text('currency_chf', 'CHF (CHF)')}}
    for key, data in currency_options.items():
        print(f'{key}. {data['display']}')
    choice = input(get_text('select_currency_prompt', 'Select currency: ')).strip()
    if choice in currency_options:
        return currency_options[choice]['code']
    print(get_text('invalid_currency_choice', 'Invalid choice. Defaulting to EUR.'))
    return 'EUR'

def display_balance(account: BankAccount, currency: str=None, sub_account: str='Main') -> str:
    """Displays the account balance in the specified currency and for the specified sub-account."""
    global preferred_currency
    target_currency = currency if currency is not None else preferred_currency
    sub_balance_val = account.get_balance(sub_account)
    if sub_balance_val is None:
        return 'N/A'
    converter = CurrencyConverter()
    currency_info = converter.convert(sub_balance_val, 'EUR', target_currency)
    if currency_info.get('error'):
        return f'{sub_balance_val:.2f} € ({get_text('conversion_error_label', 'Error')})'
    return f'{currency_info.get('amount', 0.0):.2f} {currency_info.get('symbol', '?')}'

def create_account_flow(bs: BankingSystem):
    """Handles the account creation process."""
    print_separator()
    print(f'=== {get_text('create_account_title', 'Create New Account')} ===')
    owner_name = input(f'{get_text('enter_account_owner', 'Enter name')}: ').strip()
    if not owner_name:
        print(get_text('name_required', 'Name is required.'))
        return
    new_account = bs.create_account(owner_name)
    if new_account:
        print(f'\n{get_text('account_created', 'Account created!')}')
        print(f'{get_text('customer_number', 'Customer Number')}: {new_account.customer_number}')

def user_logout():
    """Logs out the current user or manager."""
    global current_user, is_manager
    print(get_text('logout_message', 'Logged out successfully.'))
    current_user = None
    is_manager = False

def start_customer_ai_chat(account: BankAccount):
    """
    Starts a secure, restricted AI chat session for a customer,
    using only their personal account data as context.
    """
    if not Groq:
        print(get_text('ai_chat_not_available', "AI chat is currently unavailable. Please install the 'groq' library."))
        return
    try:
        client = Groq()
    except Exception as e:
        print(get_text('ai_client_error', 'Could not initialize AI client. Please check your API key.'))
        logger.error(f'Groq client initialization failed: {e}')
        return
    customer_context = {'owner': account.owner, 'account_type': account.account_type, 'sub_accounts': account.sub_accounts, 'transaction_history': account.transaction_history[-10:]}
    context_str = json.dumps(customer_context, indent=2)
    system_prompt = "You are a helpful banking assistant. You will answer questions ONLY based on the JSON data provided about the user's account. Do NOT invent or infer information. Do NOT discuss programming, code, or the application's structure. Your role is to help the user understand their account activity."
    messages = [{'role': 'system', 'content': system_prompt}, {'role': 'user', 'content': f'Here is my account data. Please help me with my questions.\n\n{context_str}'}]
    print(get_text('ai_chat_welcome', "You are now chatting with the AI assistant. Type 'exit' to quit."))
    while True:
        try:
            user_input = input(f'{account.owner}: ').strip()
            if user_input.lower() in ['exit', 'quit', 'q']:
                print(get_text('ai_chat_goodbye', 'Exiting AI chat. Returning to the main menu.'))
                break
            messages.append({'role': 'user', 'content': user_input})
            completion = client.chat.completions.create(model='llama3-8b-8192', messages=messages, temperature=0.7)
            ai_response = completion.choices[0].message.content
            print(f'AI Assistant: {ai_response}')
            messages.append({'role': 'assistant', 'content': ai_response})
        except Exception as e:
            error_msg = get_text('ai_chat_error', 'An error occurred during the chat. Please try again.')
            print(error_msg)
            logger.error(f'Error in customer AI chat loop: {e}')
            if messages[-1]['role'] == 'user':
                messages.pop()

def display_logged_out_menu():
    """Displays the menu for non-logged-in users."""
    print(f'=== {get_text('main_menu_logged_out_title', 'Banking System')} ===')
    print(f'1. {get_text('main_menu_logged_out_option1', 'Create Account')}')
    print(f'2. {get_text('main_menu_logged_out_option2', 'Login')}')
    print(f'3. {get_text('main_menu_logged_out_option3', 'Exit')}')
    print(f'9. {get_text('main_menu_logged_out_option_language', 'Change Language')}')

def display_customer_menu():
    """Displays the menu for logged-in customers."""
    print(f'=== {get_text('customer_menu_title', 'Customer Menu')} ===')
    print(get_text('logged_in_as', 'Logged in as: {name}').format(name=current_user.owner))
    print(f'{get_text('account_balance_label', 'Balance:')} {display_balance(current_user)}')
    print(f'1. {get_text('customer_menu_option1', 'View Details')}')
    print(f'2. {get_text('customer_menu_option2', 'Deposit')}')
    print(f'3. {get_text('customer_menu_option3', 'Withdraw')}')
    print(f'4. {get_text('customer_menu_option4', 'Transfer')}')
    print(f'5. {get_text('customer_menu_option5', 'History')}')
    print(f'6. {get_text('customer_menu_option6', 'Sub-Accounts')}')
    print(f'7. {get_text('customer_menu_option7', 'Change Currency')}')
    print(f'8. {get_text('customer_menu_option_logout', 'Logout')}')
    print(f'9. {get_text('customer_menu_option9_ai', 'Ask AI about your Account')}')

def display_manager_menu():
    """Displays the menu for logged-in managers."""
    print(f'=== {get_text('manager_menu_title', 'Manager Menu')} ===')
    print(get_text('logged_in_as_manager', 'Logged in as: Manager'))
    print(f'1. {get_text('manager_menu_option1', 'View All Accounts')}')
    print(f'2. {get_text('manager_menu_option2', 'Search Accounts')}')
    print(f'3. {get_text('manager_menu_option3', 'Create Account')}')
    print(f'4. {get_text('manager_menu_option4', 'Delete Account')}')
    print(f'5. {get_text('manager_menu_option_logout', 'Logout')}')
    print(f'6. {get_text('manager_menu_option_devtools', 'Developer Tools')}')

def handle_logged_out_menu(choice: str):
    """Handles menu choices when no user is logged in."""
    global current_user, is_manager
    if choice == '1':
        create_account_flow(banking_system)
    elif choice == '2':
        user_account, manager_status = login_user(banking_system, MANAGER_PASSWORD, display_balance)
        if user_account:
            current_user = user_account
        elif manager_status:
            is_manager = True
    elif choice == '3':
        print(get_text('goodbye_message', 'Goodbye!'))
        sys.exit(0)
    elif choice == '9':
        cli_choose_language()
    else:
        print(get_text('invalid_choice', 'Invalid choice.'))

def _handle_view_details():
    print_separator()
    print(f'=== {get_text('account_details_title', 'Account Details')} ===')
    print(f'{get_text('account_detail_customer_no', 'Customer Number')}: {current_user.customer_number}')
    print(f'{get_text('account_detail_owner', 'Owner')}: {current_user.owner}')
    print(f'{get_text('account_detail_type', 'Account Type')}: {current_user.account_type}')
    print(f'{get_text('account_detail_total_balance', 'Total Balance')}: {display_balance(current_user)}')

def _handle_deposit():
    print_separator()
    print(f'=== {get_text('deposit_title', 'Deposit')} ===')
    try:
        amount = float(input(f'{get_text('enter_deposit_amount', 'Enter amount to deposit: ')}'))
        success, msg = current_user.deposit(amount)
        print(get_text(msg, msg))
        if success:
            banking_system.save_accounts()
    except ValueError:
        print(get_text('invalid_amount', 'Invalid amount.'))

def _handle_withdraw():
    print_separator()
    print(f'=== {get_text('withdraw_title', 'Withdraw')} ===')
    try:
        amount = float(input(f'{get_text('enter_withdrawal_amount', 'Enter withdrawal amount: ')}'))
        success, msg = current_user.withdraw(amount)
        print(get_text(msg, msg))
        if success:
            banking_system.save_accounts()
    except ValueError:
        print(get_text('invalid_amount', 'Invalid amount.'))

def _handle_transfer():
    print_separator()
    print(f'=== {get_text('transfer_title', 'Transfer')} ===')
    print(f'1. {get_text('transfer_type_sub_accounts', 'Transfer between your sub-accounts')}')
    print(f'2. {get_text('transfer_type_other_account', 'Transfer to another customer account')}')
    transfer_type_choice = input(f'{get_text('select_transfer_type', 'Select transfer type: ')}').strip()
    if transfer_type_choice == '1':
        from_sub = input(f'{get_text('transfer_from_sub_prompt', 'Transfer from (sub-account name): ')}').strip()
        to_sub = input(f'{get_text('transfer_to_sub_prompt', 'Transfer to (sub-account name): ')}').strip()
        try:
            amount = float(input(f'{get_text('enter_transfer_amount', 'Enter transfer amount: ')}').strip())
            success, msg = current_user.transfer_between_sub_accounts(from_sub, to_sub, amount)
            print(get_text(msg, msg))
            if success:
                banking_system.save_accounts()
        except ValueError:
            print(get_text('invalid_amount_format', 'Invalid amount. Please enter a number.'))
    elif transfer_type_choice == '2':
        target_cn = input(get_text('enter_recipient_customer_no', "Enter recipient's Customer Number: ")).strip()
        target_account = banking_system.get_account_by_customer_number(target_cn)
        if not target_account:
            print(get_text('recipient_not_found_customer_no', f'No account found with Customer Number {target_cn}.'))
        else:
            print(get_text('recipient_found_name', f'Recipient: {target_account.owner}'))
            try:
                amount = float(input(f'{get_text('enter_transfer_amount', 'Enter transfer amount: ')}').strip())
                success, msg = banking_system.transfer_between_customers(current_user.id, 'Main', target_account.id, 'Main', amount)
                print(get_text(msg, msg))
            except ValueError:
                print(get_text('invalid_amount_format', 'Invalid amount. Please enter a number.'))

def _handle_history():
    print_separator()
    print(f'=== {get_text('transaction_history_title', 'Transaction History')} ===')
    if not current_user.transaction_history:
        print(get_text('no_transactions_found', 'No transactions found.'))
    else:
        for i, transaction in enumerate(reversed(current_user.transaction_history), 1):
            print(f'\n--- {get_text('transaction_label', 'Transaction')} {i} ---')
            for key, value in transaction.items():
                trans_key_text = get_text(f'transaction_field_{key}', key.replace('_', ' ').capitalize())
                print(f'{trans_key_text}: {value}')

def _handle_sub_accounts():
    print_separator()
    print(f'=== {get_text('manage_sub_accounts_title', 'Manage Sub-Accounts')} ===')
    print(f'1. {get_text('sub_account_option_create', 'Create new sub-account')}')
    print(f'2. {get_text('sub_account_option_rename', 'Rename sub-account')}')
    print(f'3. {get_text('sub_account_option_list', 'List all sub-accounts')}')
    sub_choice = input(f'{get_text('enter_your_choice', 'Enter your choice: ')}').strip()
    if sub_choice == '1':
        new_sub_name = input(f'{get_text('enter_new_sub_account_name', 'Enter new sub-account name: ')}').strip()
        try:
            initial_transfer_str = input(f'{get_text('enter_initial_transfer_from_main', 'Enter initial transfer amount from Main account (0 for none): ')}').strip()
            initial_transfer = float(initial_transfer_str)
            success, msg = current_user.create_sub_account(new_sub_name, initial_transfer)
            print(get_text(msg, msg))
            if success:
                banking_system.save_accounts()
        except ValueError:
            print(get_text('invalid_amount_format', 'Invalid amount. Please enter a number.'))
    elif sub_choice == '3':
        print(f'\n{get_text('all_sub_accounts_list_title', 'All Sub-Accounts:')}')
        for name, _ in current_user.sub_accounts.items():
            print(f'{name}: {display_balance(current_user, sub_account=name)}')
    else:
        print(get_text('invalid_choice', 'Invalid choice. Please try again.'))

def _handle_change_currency():
    global preferred_currency
    preferred_currency = select_currency()
    print(get_text('display_currency_changed', 'Display currency changed to {currency}.').format(currency=preferred_currency))

def _handle_ai_chat():
    print_separator()
    print(f'=== {get_text('customer_ai_chat_title', 'AI Assistant')} ===')
    start_customer_ai_chat(current_user)

def handle_customer_menu(choice: str):
    """Handles all menu choices for a logged-in customer."""
    menu_options = {
        '1': _handle_view_details,
        '2': _handle_deposit,
        '3': _handle_withdraw,
        '4': _handle_transfer,
        '5': _handle_history,
        '6': _handle_sub_accounts,
        '7': _handle_change_currency,
        '8': user_logout,
        '9': _handle_ai_chat,
    }
    action = menu_options.get(choice)
    if action:
        action()
    else:
        print(get_text('invalid_choice', 'Invalid choice. Please try again.'))

def handle_manager_menu(choice: str):
    """Handles all menu choices for a logged-in manager."""
    if choice == '1':
        accounts = banking_system.list_all_accounts()
        print_separator()
        print(f'=== {get_text('manager_view_all_title', f'All Accounts ({len(accounts)})')} ===')
        for acc in accounts:
            print(f'ID: {acc.id}, Owner: {acc.owner}, CN: {acc.customer_number}, Balance: {display_balance(acc)}')
    elif choice == '3':
        create_account_flow(banking_system)
    elif choice == '4':
        print_separator()
        print(f'=== {get_text('manager_delete_account_title', 'Delete Account')} ===')
        try:
            id_to_delete = int(input('Enter account ID to delete: '))
            success, msg = banking_system.delete_account(id_to_delete)
            print(get_text(msg, msg))
        except ValueError:
            print(get_text('invalid_id_format', 'Invalid ID format.'))
    elif choice == '5':
        user_logout()
    elif choice == '6':
        run_dev_tools_menu(banking_system_instance=banking_system)
    else:
        print(get_text('feature_not_implemented', 'Feature not implemented yet.'))

def main():
    """Main function to run the banking system."""
    print_separator()
    print(' >>>>>>>>>>          WELCOME TO THE BANKING SYSTEM!          <<<<<<<<<< ')
    while True:
        print_separator()
        if current_user:
            display_customer_menu()
            choice = input(f'{get_text('enter_your_choice', 'Choice: ')}').strip()
            handle_customer_menu(choice)
        elif is_manager:
            display_manager_menu()
            choice = input(f'{get_text('enter_your_choice', 'Choice: ')}').strip()
            handle_manager_menu(choice)
        else:
            display_logged_out_menu()
            choice = input(f'{get_text('enter_your_choice', 'Choice: ')}').strip()
            handle_logged_out_menu(choice)
if __name__ == '__main__':
    main()
