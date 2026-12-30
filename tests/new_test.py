def setUp(self):
    current_script_path = os.path.abspath(__file__)
    tests_dir = os.path.dirname(current_script_path)
    self.project_root = os.path.dirname(tests_dir)
    self.test_db_file_path = os.path.join(self.project_root, 'test_bank_accounts.json')
    if os.path.exists(self.test_db_file_path):
        try:
            os.remove(self.test_db_file_path)
        except OSError as e:
            print(f'DEBUG: Error removing {self.test_db_file_path} in setUp: {e}')
    self.system = BankingSystem(filename=self.test_db_file_path)

    @patch('builtins.input')
    @patch('sys.stdout', new_callable=StringIO)
    def test_deposit_flow_only_main_account(self, mock_stdout, mock_input):
        mock_input.side_effect = ['50']
        print_separator()
        print(f'=== {get_text('deposit_title', 'Deposit')} ===')
        sub_account_names = list(current_user.sub_accounts.keys())
        selected_sub_account_name = 'Main'
        if len(sub_account_names) == 1 and sub_account_names[0] == 'Main':
            print(get_text('depositing_to_main_only', f'Depositing to: Main (only sub-account available)'))
        else:
            self.fail('Sub-account selection should have been skipped.')
        try:
            prompt_text_for_amount = get_text('enter_deposit_amount', 'Enter deposit amount: ')
            amount_str = input(prompt_text_for_amount).strip()
            amount = float(amount_str)
            success, message_key_or_text = current_user.deposit(amount, selected_sub_account_name)
            print(get_text(message_key_or_text, message_key_or_text))
            if success:
                banking_system.save_accounts()
        except ValueError:
            print(get_text('invalid_amount_format', 'Invalid amount. Please enter a number.'))
        print_separator()
        output = mock_stdout.getvalue()
        self.assertIn('Depositing to: Main (only sub-account available)', output)
        mock_input.assert_called_once_with(prompt_text_for_amount)
        self.assertIn('Deposited 50.0 to Main.', output)
        self.assertEqual(current_user.get_balance('Main'), 150.0)
    with patch('sys.stdout', new=StringIO()) as fake_out:
        output = self.system.deposit(account_id)
        self.assertEqual(output, 'Deposited 50.0 to Alice.')
        captured_output = fake_out.getvalue()
        self.assertIn('Enter deposit amount:', captured_output)
