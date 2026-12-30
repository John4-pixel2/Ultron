import os

os.environ["GROQ_API_KEY"] = os.environ.get("GROQ_API_KEY", "fallback_key")
print("🛡️  SECURITY NET: Test environment secured")
import logging
import os
import unittest

from src.accounts.manage_accounts import BankAccount
from src.core.banking_system import BankingSystem

logger = logging.getLogger(__name__)


class TestBankAccount(unittest.TestCase):

    def setUp(self):
        self.account = BankAccount(account_id=1, owner="Test User", initial_balance=100)

    def test_initial_balance(self):
        self.assertEqual(self.account.get_total_balance(), 100.0)
        self.assertEqual(self.account.get_balance("Main"), 100.0)

    def test_deposit(self):
        success, _ = self.account.deposit(50)
        self.assertTrue(success)
        self.assertEqual(self.account.get_total_balance(), 150.0)
        self.assertEqual(self.account.get_balance("Main"), 150.0)

    def test_deposit_negative_amount(self):
        success, msg = self.account.deposit(-10)
        self.assertFalse(success)
        self.assertEqual(self.account.get_total_balance(), 100.0)
        self.assertEqual(msg, "Deposit amount must be positive.")

    def test_withdraw(self):
        success, _ = self.account.withdraw(30)
        self.assertTrue(success)
        self.assertEqual(self.account.get_total_balance(), 70.0)
        self.assertEqual(self.account.get_balance("Main"), 70.0)

    def test_withdraw_insufficient_funds(self):
        success, msg = self.account.withdraw(200)
        self.assertFalse(success)
        self.assertEqual(self.account.get_total_balance(), 100.0)
        self.assertEqual(msg, "Insufficient funds in Main.")

    def test_create_sub_account(self):
        success, msg = self.account.create_sub_account("Savings", 50)
        self.assertTrue(success, msg)
        self.assertEqual(self.account.get_balance("Savings"), 50.0)
        self.assertEqual(self.account.get_total_balance(), 100.0)

    def test_deposit_to_sub_account(self):
        success_create, msg_create = self.account.create_sub_account("Holiday", 0)
        self.assertTrue(success_create, msg_create)
        success_deposit, _ = self.account.deposit(25, "Holiday")
        self.assertTrue(success_deposit)
        self.assertEqual(self.account.get_balance("Holiday"), 25.0)
        self.assertEqual(self.account.get_total_balance(), 125.0)

    def test_create_sub_account_duplicate_name(self):
        """Test creating a sub-account with a name that already exists."""
        success, msg = self.account.create_sub_account("Savings", 50)
        self.assertTrue(success, "First creation should succeed")
        success_duplicate, msg_duplicate = self.account.create_sub_account(
            "Savings", 10
        )
        self.assertFalse(success_duplicate, "Duplicate creation should fail")
        self.assertEqual(msg_duplicate, "Sub-account 'Savings' already exists.")
        self.assertEqual(
            self.account.get_balance("Savings"),
            50.0,
            "Balance of original Savings should be unchanged",
        )
        self.assertEqual(self.account.get_total_balance(), 100.0)

    def test_create_sub_account_insufficient_funds_for_transfer(self):
        """Test creating a sub-account when Main has insufficient funds for initial transfer."""
        success, msg = self.account.create_sub_account("Holiday", 200)
        self.assertFalse(
            success, "Creation should fail due to insufficient funds in Main"
        )
        self.assertEqual(
            msg,
            "Insufficient funds in Main to transfer 200.0 to new sub-account Holiday.",
        )
        self.assertIsNone(
            self.account.get_balance("Holiday"),
            "Holiday sub-account should not be created",
        )
        self.assertEqual(
            self.account.get_balance("Main"), 100.0, "Main balance should be unchanged"
        )

    def test_rename_sub_account_success(self):
        """Test renaming an existing sub-account successfully."""
        self.account.create_sub_account("OldName", 20)
        self.assertEqual(self.account.get_balance("OldName"), 20.0)
        success, msg = self.account.rename_sub_account("OldName", "NewName")
        self.assertTrue(success, msg)
        self.assertEqual(msg, "Sub-account 'OldName' renamed to 'NewName'.")
        self.assertIsNone(
            self.account.get_balance("OldName"), "OldName should no longer exist"
        )
        self.assertEqual(
            self.account.get_balance("NewName"),
            20.0,
            "NewName should have the balance of OldName",
        )
        self.assertIn("NewName", self.account.sub_accounts)
        self.assertNotIn("OldName", self.account.sub_accounts)
        self.assertEqual(self.account.get_total_balance(), 100.0)

    def test_rename_sub_account_main(self):
        """Test attempting to rename the 'Main' sub-account."""
        success, msg = self.account.rename_sub_account("Main", "Primary")
        self.assertFalse(success)
        self.assertEqual(msg, "Cannot rename the 'Main' sub-account.")
        self.assertIsNotNone(self.account.get_balance("Main"))

    def test_rename_sub_account_non_existent(self):
        """Test attempting to rename a non-existent sub-account."""
        success, msg = self.account.rename_sub_account("NonExistent", "NewName")
        self.assertFalse(success)
        self.assertEqual(msg, "Sub-account 'NonExistent' not found.")

    def test_rename_sub_account_to_existing_name(self):
        """Test attempting to rename a sub-account to a name that already exists."""
        self.account.create_sub_account("Savings", 10)
        self.account.create_sub_account("Holiday", 5)
        success, msg = self.account.rename_sub_account("Holiday", "Savings")
        self.assertFalse(success)
        self.assertEqual(msg, "Sub-account name 'Savings' already exists.")
        self.assertEqual(self.account.get_balance("Holiday"), 5.0)

    def test_transfer_between_sub_accounts_success(self):
        """Test successful transfer between sub-accounts."""
        self.account.create_sub_account("Savings", 0)
        success, msg = self.account.transfer_between_sub_accounts("Main", "Savings", 30)
        self.assertTrue(success, msg)
        self.assertEqual(msg, "Transferred 30.0 from Main to Savings.")
        self.assertEqual(self.account.get_balance("Main"), 70.0)
        self.assertEqual(self.account.get_balance("Savings"), 30.0)
        self.assertEqual(self.account.get_total_balance(), 100.0)

    def test_transfer_between_sub_accounts_insufficient_funds(self):
        """Test transfer with insufficient funds in the source sub-account."""
        self.account.create_sub_account("Savings", 10)
        success, msg = self.account.transfer_between_sub_accounts("Savings", "Main", 20)
        self.assertFalse(success)
        self.assertEqual(msg, "Insufficient funds in Savings to transfer 20.0.")
        self.assertEqual(self.account.get_balance("Savings"), 10.0)
        self.assertEqual(self.account.get_balance("Main"), 90.0)

    def test_transfer_between_sub_accounts_non_existent_source(self):
        """Test transfer from a non-existent source sub-account."""
        self.account.create_sub_account("Savings", 10)
        success, msg = self.account.transfer_between_sub_accounts(
            "NonExistent", "Savings", 5
        )
        self.assertFalse(success)
        self.assertEqual(msg, "Source sub-account 'NonExistent' not found.")

    def test_transfer_between_sub_accounts_non_existent_target(self):
        """Test transfer to a non-existent target sub-account (should create it)."""
        success, msg = self.account.transfer_between_sub_accounts(
            "Main", "NewTarget", 20
        )
        self.assertTrue(success, msg)
        self.assertEqual(msg, "Transferred 20.0 from Main to NewTarget.")
        self.assertEqual(self.account.get_balance("Main"), 80.0)
        self.assertEqual(self.account.get_balance("NewTarget"), 20.0)
        self.assertIn("NewTarget", self.account.sub_accounts)

    def test_withdraw_from_sub_account(self):
        """Test withdrawing from a specific sub-account."""
        self.account.create_sub_account("Savings", 30)
        success, msg = self.account.withdraw(20, "Savings")
        self.assertTrue(success, msg)
        self.assertEqual(self.account.get_balance("Savings"), 10.0)
        self.assertEqual(self.account.get_balance("Main"), 70.0)
        self.assertEqual(self.account.get_total_balance(), 80.0)

    def test_withdraw_from_non_existent_sub_account(self):
        """Test withdrawing from a sub-account that doesn't exist."""
        success, msg = self.account.withdraw(10, "NonExistent")
        self.assertFalse(success)
        self.assertEqual(msg, "Sub-account 'NonExistent' not found.")
        self.assertEqual(self.account.get_total_balance(), 100.0)


class TestBankingSystem(unittest.TestCase):

    def setUp(self):
        current_script_path = os.path.abspath(__file__)
        tests_dir = os.path.dirname(current_script_path)
        self.project_root = os.path.dirname(tests_dir)
        self.test_db_file_path = os.path.join(
            self.project_root, "test_bank_accounts.json"
        )
        if os.path.exists(self.test_db_file_path):
            try:
                os.remove(self.test_db_file_path)
            except OSError as e:
                print(f"DEBUG: Error removing {self.test_db_file_path} in setUp: {e}")
        self.system = BankingSystem(filename=self.test_db_file_path)

    def tearDown(self):
        if os.path.exists(self.test_db_file_path):
            try:
                os.remove(self.test_db_file_path)
            except OSError as e:
                print(
                    f"DEBUG: Error removing {self.test_db_file_path} in tearDown: {e}"
                )

    def test_create_account(self):
        account = self.system.create_account("Alice", 500, verbose=False)
        self.assertIsNotNone(account)
        self.assertEqual(account.owner, "Alice")
        self.assertEqual(account.get_total_balance(), 500.0)
        self.assertIn(account.id, self.system.accounts)

    def test_get_account(self):
        account_alice = self.system.create_account("Alice", 200, verbose=False)
        retrieved_account = self.system.get_account(account_alice.id)
        self.assertEqual(retrieved_account, account_alice)

    def test_save_and_load_accounts(self):
        self.system.create_account("Bob", 300, account_type="Savings", verbose=False)
        self.system.create_account("Charlie", 1000, verbose=False)
        self.system.save_accounts()
        new_system = BankingSystem(filename=self.test_db_file_path)
        self.assertEqual(len(new_system.accounts), 2)
        bob_accounts_list = new_system.get_accounts_by_owner("Bob")
        self.assertIsInstance(bob_accounts_list, list)
        self.assertTrue(len(bob_accounts_list) > 0)
        bob_account = bob_accounts_list[0]
        self.assertIsNotNone(bob_account)
        self.assertEqual(bob_account.owner, "Bob")
        self.assertEqual(bob_account.get_total_balance(), 300.0)
        self.assertEqual(bob_account.account_type, "Savings")

    def test_get_account_by_customer_number(self):
        account1 = self.system.create_account("Alice", 100, verbose=False)
        account2 = self.system.create_account("Bob", 200, verbose=False)
        retrieved_account1 = self.system.get_account_by_customer_number(
            str(account1.customer_number)
        )
        self.assertIsNotNone(retrieved_account1)
        self.assertEqual(retrieved_account1.id, account1.id)
        retrieved_account2 = self.system.get_account_by_customer_number(
            str(account2.customer_number)
        )
        self.assertIsNotNone(retrieved_account2)
        self.assertEqual(retrieved_account2.id, account2.id)
        self.assertIsNone(self.system.get_account_by_customer_number("99999999"))
        self.assertIsNone(self.system.get_account_by_customer_number("12345678"))
        self.assertIsNone(self.system.get_account_by_customer_number("not_a_number"))

    def test_update_account_details(self):
        """Test updating account owner, type, and address."""
        test_account = self.system.create_account(
            "Original Owner",
            100,
            "Checking",
            address={"street": "Old St", "city": "Old City"},
            verbose=False,
        )
        original_id = test_account.id
        original_customer_number = test_account.customer_number
        new_owner = "Updated Owner"
        new_type = "Savings"
        new_address = {
            "street": "New St",
            "city": "New City",
            "postal_code": "12345",
            "state": "NS",
            "country": "NC",
        }
        account_success, account_msg = self.system.update_account(
            original_id, owner=new_owner, account_type=new_type, address=new_address
        )
        self.assertTrue(account_success, account_msg)
        self.assertEqual(account_msg, "Account updated successfully.")
        updated_account = self.system.get_account(original_id)
        self.assertIsNotNone(updated_account)
        self.assertEqual(updated_account.owner, new_owner)
        self.assertEqual(updated_account.account_type, new_type)
        self.assertEqual(updated_account.address["street"], new_address["street"])
        self.assertEqual(updated_account.address["city"], new_address["city"])
        self.assertEqual(updated_account.customer_number, original_customer_number)
        self.system.save_accounts()
        new_system_instance = BankingSystem(filename=self.test_db_file_path)
        persisted_account = new_system_instance.get_account(original_id)
        self.assertIsNotNone(persisted_account)
        self.assertEqual(persisted_account.owner, new_owner)
        self.assertEqual(persisted_account.account_type, new_type)
        self.assertEqual(persisted_account.address["street"], new_address["street"])

    def test_update_non_existent_account(self):
        """Test updating a non-existent account."""
        update_success, update_msg = self.system.update_account(
            999, owner="Ghost Owner"
        )
        self.assertFalse(update_success)
        self.assertEqual(update_msg, "Account not found.")

    def test_delete_account_success(self):
        """Test deleting an existing account."""
        initial_accounts_count = len(self.system.accounts)
        account_to_delete = self.system.create_account("ToDelete", 50, verbose=False)
        account_id_to_delete = account_to_delete.id
        self.assertIn(account_id_to_delete, self.system.accounts)
        delete_success, delete_msg = self.system.delete_account(account_id_to_delete)
        self.assertTrue(delete_success, delete_msg)
        self.assertEqual(
            delete_msg, f"Account {account_id_to_delete} deleted successfully."
        )
        self.assertNotIn(
            account_id_to_delete,
            self.system.accounts,
            "Account should be removed from memory",
        )
        self.assertIsNone(
            self.system.get_account(account_id_to_delete),
            "get_account should return None for deleted ID",
        )
        new_system_instance_after_delete = BankingSystem(
            filename=self.test_db_file_path
        )
        self.assertIsNone(
            new_system_instance_after_delete.get_account(account_id_to_delete),
            "Account should be deleted from file",
        )
        self.assertEqual(
            len(new_system_instance_after_delete.accounts),
            initial_accounts_count,
            "Number of accounts should revert to initial count",
        )

    def test_delete_non_existent_account(self):
        """Test deleting a non-existent account."""
        delete_success, delete_msg = self.system.delete_account(999)
        self.assertFalse(delete_success)
        self.assertEqual(delete_msg, "Account not found.")

    def test_list_all_accounts(self):
        """Test listing all accounts."""
        self.assertEqual(
            len(self.system.list_all_accounts()), 0, "Should be no accounts initially"
        )
        test_account1 = self.system.create_account("Alice", 100, verbose=False)
        test_account2 = self.system.create_account("Bob", 200, verbose=False)
        all_accounts = self.system.list_all_accounts()
        self.assertEqual(len(all_accounts), 2)
        self.assertIn(test_account1, all_accounts)
        self.assertIn(test_account2, all_accounts)

    def test_check_name_exists(self):
        """Test checking if an account name exists."""
        owner_name = "Unique Name"
        self.assertEqual(
            len(self.system.check_name_exists(owner_name)),
            0,
            "Name should not exist initially",
        )
        test_account = self.system.create_account(owner_name, 100, verbose=False)
        existing = self.system.check_name_exists(owner_name)
        self.assertEqual(len(existing), 1)
        self.assertEqual(existing[0].id, test_account.id)
        existing_lower = self.system.check_name_exists(owner_name.lower())
        self.assertEqual(len(existing_lower), 1)
        self.assertEqual(existing_lower[0].id, test_account.id)
        existing_upper = self.system.check_name_exists(owner_name.upper())
        self.assertEqual(len(existing_upper), 1)
        self.assertEqual(existing_upper[0].id, test_account.id)
        self.assertEqual(len(self.system.check_name_exists("NonExistent Name")), 0)

    if __name__ == "__main__":
        unittest.main()
