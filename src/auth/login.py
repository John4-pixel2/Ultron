"""Module for login."""

from typing import TYPE_CHECKING, Callable, Optional

from app_utils.ai_logging import log_for_ai, setup_logging

if TYPE_CHECKING:
    from src.accounts.manage_accounts import BankAccount
    from src.core.banking_system import BankingSystem
logger = setup_logging(__name__)


def login_user(
    banking_system_instance: "BankingSystem",
    manager_password_config: str,
    display_balance_func: Callable,
    login_identifier: str,
    login_type: str = "1",
) -> tuple[Optional["BankAccount"], bool]:
    """
    Führt einen intelligenten Login-Prozess basierend auf übergebenen Parametern durch.
    Diese Funktion fragt NICHT mehr nach Benutzereingaben.

    Args:
        banking_system_instance (BankingSystem): Die Instanz des Banking-Systems.
        manager_password_config (str): Das Passwort für den Manager-Login.
        display_balance_func (callable): Eine Funktion zum Anzeigen des Kontostands (für die Auswahl bei mehreren Konten).
        login_identifier (str): Der vom Benutzer eingegebene Name, die ID oder die Kundennummer.
        login_type (str): "1" für Kunde, "2" für Manager.

    Returns:
        tuple: (account_object_or_none, is_manager_flag)
    """
    logger.info(
        f"Login-Versuch für Typ '{login_type}' mit Identifier '{login_identifier}'"
    )
    log_for_ai(
        category="authentication",
        data={
            "event": "login_attempt",
            "login_type": login_type,
            "identifier_provided": bool(login_identifier),
        },
        description="Login-Funktion wurde mit Parametern aufgerufen.",
    )
    if login_type in ("2", "manager"):
        if login_identifier == manager_password_config:
            logger.info("Manager-Login erfolgreich.")
            return (None, True)
        logger.warning("Manager-Login fehlgeschlagen: Falsches Passwort.")
        return (None, False)
    elif login_type in ("1", "customer"):
        account: Optional["BankAccount"] = None
        try:
            id_num = int(login_identifier)
            account = banking_system_instance.get_account(id_num)
            if not account:
                account = banking_system_instance.get_account_by_customer_number(
                    login_identifier
                )
        except ValueError:
            pass
        if account:
            logger.info(
                f"Kunde '{account.owner}' (ID: {account.id}) per ID/Kundennummer gefunden."
            )
            return (account, False)
        matching_accounts = banking_system_instance.get_accounts_by_owner(
            login_identifier
        )
        if not matching_accounts:
            logger.info(f"Kein Konto für '{login_identifier}' gefunden.")
            return (None, False)
        if len(matching_accounts) == 1:
            user = matching_accounts[0]
            logger.info(f"Kunde '{user.owner}' (ID: {user.id}) per Name gefunden.")
            return (user, False)
        logger.warning(
            f"Mehrere Konten für '{login_identifier}' gefunden. Wähle das erste."
        )
        return (matching_accounts[0], False)
    else:
        logger.warning(f"Ungültiger Login-Typ: {login_type}")
        return (None, False)
