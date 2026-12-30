"""Module for new."""

import os
import sys
from typing import TYPE_CHECKING, Optional

from src.core.banking_system import BankingSystem

from app_utils.ai_logging import log_for_ai, setup_logging

if TYPE_CHECKING:
    from src.accounts.manage_accounts import BankAccount
logger = setup_logging(__name__)


def login_user(
    banking_system_instance: BankingSystem,
    manager_password_config: str,
    display_balance_func,
) -> tuple[Optional["BankAccount"], bool]:
    """
    Führt einen intelligenten und benutzerfreundlichen Login-Prozess durch.
    Fragt den Benutzer nach Name, ID oder Kundennummer und leitet den Suchtyp automatisch ab.

    Args:
        banking_system_instance (BankingSystem): Die Instanz des Banking-Systems.
        manager_password_config (str): Das Passwort für den Manager-Login.
        display_balance_func (callable): Eine Funktion zum Anzeigen des Kontostands.

    Returns:
        tuple: (account_object_or_none, is_manager_flag)
               - account_object_or_none: Das BankAccount-Objekt oder None.
               - is_manager_flag: True, wenn der Manager eingeloggt ist.
    """
    logger.info("Login-Prozess gestartet.")
    log_for_ai(
        category="login_flow",
        data={"event": "login_process_started"},
        description="Der Login-Prozess wurde initiiert.",
    )
    print("\n=== Login ===")
    login_type = input("Login as (1) Customer or (2) Manager? ")
    if login_type == "2":
        password = input("Enter manager password: ")
        if password == manager_password_config:
            logger.info("Manager-Login erfolgreich.")
            print("Logged in as Manager.")
            return (None, True)
        else:
            logger.warning("Manager-Login fehlgeschlagen: Falsches Passwort.")
            print("Incorrect manager password.")
            return (None, False)
    elif login_type == "1":
        login_input = input("Enter Name, ID, or Customer Number to log in: ").strip()
        log_for_ai(
            category="authentication",
            data={
                "user_type": "customer",
                "search_method": "smart_search",
                "query": login_input,
            },
            description=f"Kunden-Login-Versuch per Smart Search: {login_input}",
        )
        account: Optional["BankAccount"] = None
        try:
            id_num = int(login_input)
            account = banking_system_instance.get_account(id_num)
            if not account:
                account = banking_system_instance.get_account_by_customer_number(
                    login_input
                )
        except ValueError:
            pass
        if account:
            logger.info(
                f"Kunde '{account.owner}' (ID: {account.id}) per ID/Kundennummer eingeloggt."
            )
            print(f"Logged in as {account.owner}.")
            return (account, False)
        matching_accounts = banking_system_instance.get_accounts_by_owner(login_input)
        if not matching_accounts:
            logger.info(f"Kein Konto für '{login_input}' gefunden.")
            print(f"No account found for '{login_input}'.")
            return (None, False)
        if len(matching_accounts) == 1:
            user = matching_accounts[0]
            logger.info(f"Kunde '{user.owner}' (ID: {user.id}) per Name eingeloggt.")
            print(f"Logged in as {user.owner}.")
            return (user, False)
        logger.info(
            f"{len(matching_accounts)} Konten für '{login_input}' gefunden. Auswahl erforderlich."
        )
        print(f"\nFound {len(matching_accounts)} accounts for '{login_input}':")
        for i, acc in enumerate(matching_accounts, 1):
            print(
                f"{i}. Customer No: {acc.customer_number}, Type: {acc.account_type}, Balance: {display_balance_func(acc)}"
            )
        choice = input(f"Select an account (1-{len(matching_accounts)}): ")
        try:
            choice_num = int(choice)
            if 1 <= choice_num <= len(matching_accounts):
                user = matching_accounts[choice_num - 1]
                logger.info(
                    f"Kunde '{user.owner}' (ID: {user.id}) aus Mehrfachauswahl eingeloggt."
                )
                print(f"Logged in as {user.owner}.")
                return (user, False)
            else:
                logger.warning("Ungültige Auswahl bei Mehrfachkonten.")
                print("Invalid choice.")
                return (None, False)
        except ValueError:
            logger.warning("Ungültige Eingabe bei Mehrfachkonten-Auswahl (keine Zahl).")
            print("Invalid choice.")
            return (None, False)
    else:
        logger.warning(f"Ungültige Login-Auswahl: {login_type}")
        print("Invalid login type selected.")
        return (None, False)
