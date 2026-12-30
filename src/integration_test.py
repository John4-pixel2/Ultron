"""
Integrationstests für das Banking-System
Testet das Zusammenspiel aller Komponenten
"""

import os
import sys
import traceback
from typing import Optional, Tuple

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT in sys.path:
    sys.path.remove(PROJECT_ROOT)
sys.path.insert(0, PROJECT_ROOT)

from src.accounts.manage_accounts import BankAccount
from src.core.banking_system import BankingSystem

from app_utils.ai_collector import AIDataCollector
from app_utils.ai_logging import log_for_ai, setup_ai_logging, setup_logging

logger = setup_logging("integration_tests")


class BankingIntegrationTest:
    def __init__(self):
        self.test_db_filename = os.path.join(
            PROJECT_ROOT, "integration_test_accounts.json"
        )
        self.banking_system: Optional[BankingSystem] = None
        self.alice: Optional[BankAccount] = None
        self.bob: Optional[BankAccount] = None

    def setup_test(self):
        """Initialisiert die Testumgebung."""
        logger.info("=== Starte Integrationstest ===")
        setup_ai_logging()
        log_for_ai(
            "test_start", {"name": "integration_test"}, "Integrationstest gestartet"
        )

        if os.path.exists(self.test_db_filename):
            os.remove(self.test_db_filename)
            logger.info(f"Alte Test-DB {self.test_db_filename} gelöscht.")

        self.banking_system = BankingSystem(self.test_db_filename)
        logger.info(f"BankingSystem mit DB '{self.test_db_filename}' initialisiert.")

    def test_create_accounts(self) -> bool:
        """Schritt 1: Konten erstellen"""
        logger.info("1. Konten erstellen")
        alice_address = {
            "street": "Hauptstr. 1",
            "city": "Berlin",
            "postal_code": "10115",
            "country": "DE",
        }
        bob_address = {
            "street": "Parkweg 5",
            "city": "München",
            "postal_code": "80331",
            "country": "DE",
        }

        self.alice = self.banking_system.create_account(
            "Alice Schmidt", 2000.0, "Savings", alice_address, verbose=False
        )
        self.bob = self.banking_system.create_account(
            "Bob Müller", 1500.0, "Checking", bob_address, verbose=False
        )

        if not self.alice or not self.bob:
            logger.error("Fehler bei der Kontoerstellung für Alice oder Bob.")
            return False

        log_for_ai(
            "accounts_created",
            {"alice_id": self.alice.id, "bob_id": self.bob.id},
            "Testkonten wurden erstellt",
        )
        logger.info(
            f"Konten erstellt: Alice (ID: {self.alice.id}), Bob (ID: {self.bob.id})"
        )
        return True

    def test_create_sub_accounts(self):
        """Schritt 2: Sub-Accounts erstellen"""
        logger.info("2. Sub-Accounts erstellen")
        self.alice.create_sub_account("Urlaub", 500.0)
        self.alice.create_sub_account("Auto", 300.0)
        self.bob.create_sub_account("Notgroschen", 200.0)
        logger.info("Sub-Accounts erstellt.")

    def test_transactions(self):
        """Schritt 3: Einzahlungen und Abhebungen"""
        logger.info("3. Einzahlungen und Abhebungen")
        self.alice.deposit(300.0, "Urlaub")
        self.bob.withdraw(100.0, "Main")
        logger.info("Einzahlungen und Abhebungen durchgeführt.")

    def test_transfers(self):
        """Schritt 4: Transfers"""
        logger.info("4. Transfers")
        logger.info("4a. Externer Transfer (simuliert)")

        transfer_amount = 50.0
        alice_before = self.alice.get_balance("Main")
        bob_before = self.bob.get_balance("Main")

        success_withdraw, _ = self.alice.withdraw(transfer_amount, "Main")
        assert success_withdraw, "Abhebung fehlgeschlagen"

        success_deposit, _ = self.bob.deposit(transfer_amount, "Main")
        assert success_deposit, "Einzahlung fehlgeschlagen"

        assert (
            abs(self.alice.get_balance("Main") - (alice_before - transfer_amount))
            < 0.01
        )
        assert abs(self.bob.get_balance("Main") - (bob_before + transfer_amount)) < 0.01
        logger.info("Externer Transfer (simuliert) erfolgreich.")

    def test_verification(self):
        """Schritt 5: Kontodetails überprüfen"""
        logger.info("5. Kontodetails überprüfen")
        assert abs(self.alice.get_balance("Urlaub") - 800.0) < 0.01
        assert abs(self.alice.get_balance("Auto") - 300.0) < 0.01
        assert abs(self.bob.get_balance("Notgroschen") - 200.0) < 0.01
        logger.info("Kontodetails überprüft.")

    def test_persistence(self):
        """Schritt 6: Speichern und neu laden"""
        logger.info("6. Speichern und neu laden")
        self.banking_system.save_accounts()

        new_system = BankingSystem(self.test_db_filename)
        loaded_alice = new_system.get_account(self.alice.id)
        loaded_bob = new_system.get_account(self.bob.id)

        assert loaded_alice is not None
        assert loaded_bob is not None
        assert loaded_alice.owner == "Alice Schmidt"
        assert abs(loaded_alice.get_balance("Urlaub") - 800.0) < 0.01
        logger.info("Speichern und Laden erfolgreich getestet.")

    def teardown_test(self):
        """Aufräumarbeiten nach dem Test."""
        logger.info("--- Integrationstest Aufräumarbeiten ---")
        if os.path.exists(self.test_db_filename):
            try:
                os.remove(self.test_db_filename)
                logger.info(f"Test-DB {self.test_db_filename} erfolgreich gelöscht.")
            except OSError as e:
                logger.error(f"Fehler beim Löschen der Test-DB: {e}")

        if self.alice and self.bob:
            try:
                collector = AIDataCollector()
                result = collector.collect_data([self.alice, self.bob])
                logger.info(
                    f"AI Data Collection: {len(result.get('accounts_summary', []))} Konten gesammelt."
                )
            except Exception as e:
                logger.error(f"Fehler während AI Data Collection: {e}")


def run_integration_test() -> bool:
    """Führt einen vollständigen Integrationstest durch."""
    test = BankingIntegrationTest()
    try:
        test.setup_test()
        if not test.test_create_accounts():
            return False
        test.test_create_sub_accounts()
        test.test_transactions()
        test.test_transfers()
        test.test_verification()
        test.test_persistence()

        logger.info("Integrationstest erfolgreich abgeschlossen!")
        log_for_ai(
            "test_complete",
            {"success": True},
            "Integrationstest erfolgreich abgeschlossen",
        )
        return True

    except AssertionError as ae:
        logger.error(f"Integrationstest fehlgeschlagen (AssertionError): {ae}")
        return False
    except Exception as e:
        logger.error(f"Integrationstest fehlgeschlagen (Fehler): {e}")
        logger.error(traceback.format_exc())
        return False
    finally:
        test.teardown_test()


if __name__ == "__main__":
    if run_integration_test():
        sys.exit(0)
    else:
        sys.exit(1)
