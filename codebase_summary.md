# Codebase Structure Summary

- Directory: **PythonProject10**

  Modules:

  - `pylint_ignore_manager.py`: Verwaltet datei-spezifische Pylint-Ignores

    Functions: `__init__`, `__init__`, `add_file_ignores`, `_get_ignores_for_file`, `_add_ignores_to_file`

    Classes: `PylintIgnoreManager`, `PylintIgnoreManager`

  - `readability_improver.py`: Verbessert Code-Lesbarkeit und Wartbarkeit

    Functions: `__init__`, `analyze_naming_violations`, `add_missing_docstrings`, `_suggest_function_name`, `_suggest_class_name`, `_generate_function_docstring`

    Classes: `ReadabilityImprover`

  - `groq_script.py`: No docstring

    Functions: `ask_groq`

  - `diagnose_import_error.py`: Diagnose-Skript für Import-Probleme

    Functions: `diagnose_import_problem`, `analyze_imports_in_file`

  - `smart_savings_advisor.py`: Smart Savings Advisor (EXPERIMENTAL)

This experimental module uses Groq to analyze a user's financi...

    Functions: `__init__`, `get_user_financial_profile`, `generate_savings_plan`, `get_formatted_savings_plan`

    Classes: `SmartSavingsAdvisor`

  - `fix_project_structure.py`: Korrigiert Projektstruktur für korrekte Imports

    Functions: `fix_project_structure`, `create_missing_init_files`, `fix_src_structure`, `create_placeholder_module`, `__init__`, `analyze_project`, `generate_architecture`, `main`, `create_setup_py`

    Classes: `ProjectArchitectAI`

  - `test_readme_updater.py`: No docstring

    Functions: `fallback_update_markdown_section`, `setUp`, `tearDown`, `_write_to_file`, `_read_file`, `test_update_existing_section`, `test_section_not_found_no_create`, `test_create_section_if_missing`, `test_source_file_not_found`, `test_empty_source_file`, `test_section_at_start_of_file`, `test_section_at_end_of_file`, `test_create_section_in_empty_file`

    Classes: `TestReadmeUpdater`

  - `ai_test_chatter.py`: AI Test Chatter

This script automates the process of testing the various AI assistants
in the syste...

    Functions: `__init__`, `wait`, `simulate_chat`, `run_scenario`, `main`

    Classes: `APIRateLimiter`

  - `supervisor.py`: No docstring

    Functions: `run_debugger_and_stream`, `get_file_content`, `apply_fix_to_file`, `analyze_tool_crash`, `execute_refactoring_plan`, `_handle_failed_tests`, `_handle_quality_issues`, `review_and_act_on_project_status`, `run_and_supervise`

  - `banking_system_oop.py`: No docstring

    Functions: `log_message`, `__init__`, `deposit`, `withdraw`, `get_balance`, `_add_transaction`, `get_transaction_history`, `to_dict`, `from_dict`, `__init__`, `_load_data`, `_save_data`, `create_account`, `find_account_by_owner`, `get_account`, `login`, `deposit`, `withdraw`, `view_balance`, `view_transaction_history`, `main_oop`

    Classes: `InsufficientFundsError`, `AccountNotFoundError`, `AccountExistsError`, `BankAccount`, `BankingSystem`

  - `run_customer_ai.py`: No docstring

    Functions: `main`

  - `banking_promt.py`: Banking App Prompt Utilities

This module contains various prompt templates and utilities for using ...

    Functions: `ask_groq`

  - `old_bank.py`: No docstring

  - `success_tracker.py`: No docstring

  - `standalone_banking_assistant.py`: Standalone Banking Assistant

This is a self-contained example of using Groq for a banking assistant...

    Functions: `__init__`, `add_to_history`, `reset_conversation`

    Classes: `BankingAssistant`

  - `quality_monitor.py`: Kontinuierliche Qualitätsüberwachung

    Functions: `__init__`, `run_quality_check`, `_run_pylint`, `_run_coverage`, `generate_quality_report`, `_save_metrics`

    Classes: `QualityMetrics`, `QualityMonitor`

  - `pylint_fixes.py`: Automatische Pylint-Korrekturen

    Functions: `fix_unused_imports`, `fix_formatting`, `add_missing_docstrings`

    Classes: `AutoFixer`

  - `ai_test_runner_simple.py`: No docstring

    Functions: `run_simple_test`

  - `setup.py`: No docstring

  - `konstrukteur_fixed.py`: Korrigierte Version von konstrukteur.py mit robusten Imports

    Functions: `setup_python_path`, `safe_import_project_architect`, `create_mock_project_architect`, `__init__`, `analyze_project`, `generate_architecture`, `__init__`, `construct_project`, `_create_project_structure`

    Classes: `MockProjectArchitectAI`, `Konstrukteur`

  - `pylint_analysis.py`: No docstring

    Functions: `__init__`, `analyze_report`, `generate_improvement_plan`

    Classes: `PylintAnalyzer`

  - `update_readme.py`: No docstring

    Functions: `setup_logging`, `update_section`, `update_from_file`, `get_available_sections`, `get_available_result_files`, `interactive_mode`, `main`

  - `pylint_ignore_recommendations.py`: Empfohlene Pylint-Ignores für bessere Produktivität

  - `ai_log_collector.py`: No docstring

    Functions: `collect_logs`, `collect_experiment_results`, `collect_source_code`, `generate_ai_analysis_file`, `main`

  - `project_cli.py`: No docstring

    Functions: `run_experiment`, `create_experiment_file`, `create_logger`, `process_log_file`, `update_markdown_section`, `display_ai_data`, `handle_check_ai_data_command`, `handle_update_readme_command`, `main_cli`

  - `new.py`: No docstring

    Functions: `__init__`, `create_feature`

    Classes: `Konstrukteur`

  - `new2.py`: No docstring

  - `auto_refactor.py`: Automatisierte Refactoring-Tools für Pylint-Optimierung

    Functions: `__init__`, `run_autoflake`, `run_black`, `run_isort`, `add_type_annotations`, `run_comprehensive_refactor`

    Classes: `AutoRefactorer`

  - `transaction_insights.py`: Transaction Insights Module

This module enhances the banking app with AI-powered insights about
use...

    Functions: `__init__`, `get_transaction_data`, `format_transactions_for_prompt`, `get_spending_insights`

    Classes: `TransactionInsights`

  - `currency.py`: No docstring

    Functions: `__init__`, `fetch_live_rates`, `convert`, `_convert_with_live_rates`, `_convert_with_manual_rates`

    Classes: `CurrencyConverter`

  - `example_prompt_for file.py`: No docstring

    Functions: `ask_groq_generic`, `get_file_content`

  - `critical_fixes_analyzer.py`: Analysiert und behebt kritische Pylint-Fehler

    Functions: `__init__`, `analyze_pylint_output`, `_parse_pylint_line`, `_is_auto_fixable`, `generate_fix_plan`

    Classes: `CriticalityLevel`, `PylintIssue`, `CriticalErrorAnalyzer`

  - `ai_test_runner.py`: No docstring

    Functions: `test_placeholder`, `test_placeholder`, `test_placeholder`, `run_integration_test`, `run_all_tests_and_log`, `print_test_summary_to_console`, `test_run_all_tests`, `main`

    Classes: `TestBankAccount`, `TestBankingSystem`, `TestGuardianChat`, `AITestRunnerAsUnittest`

  - `run_ai_debugger.py`: No docstring

    Functions: `get_current_git_branch`, `switch_to_dev_branch`, `_extract_failure_details`, `run_tests_and_get_results`, `find_and_report_empty_packages`, `run_linter_and_get_results`, `parse_pylint_report`, `run_internal_quick_fixes`, `_handle_simple_lint_issues_directly`, `update_project_status`, `pre_flight_check`, `run_batch_refactoring_with_ai`, `run_full_refactoring_cycle`

  - `ai_code_analyzer.py`: No docstring

    Functions: `scan_directory`, `analyze_python_file`, `generate_summary`, `process_directory`, `main`

  - `score_optimizer.py`: Optimiert Pylint-Score durch gezielte Refactorings

    Functions: `__init__`, `analyze_score_potential`, `_find_unused_imports`, `_find_code_duplicates`, `_find_complex_functions`, `_calculate_complexity`, `generate_refactoring_plan`

    Classes: `ScoreOptimizer`

  - Directory: **tools**

    Modules:

    - `code_mapper.py`: Code-Mapper Sub-Agent

This module contains a specialized AI agent responsible for analyzing multipl...

      Functions: `__init__`, `create_code_map`

      Classes: `CodeMapper`

    - `share_with_ai_v2.py`: No docstring

      Functions: `get_file_content`, `call_grok_with_retry`, `chat_with_groq`, `main`

    - `run_scenarios.py`: Scenario Runner for the Project Guardian

This tool runs a set of predefined conversational scenario...

      Functions: `run_scenario`, `main`

    - `dev_tools.py`: No docstring

      Functions: `_add_knowledge_interactive`, `run_dev_tools_menu`, `handle_plan_feedback`, `show_secret_log`, `create_test_transaction`, `_run_interactive_ai_developer_assistant`, `_get_memory_file_for_expert`, `_execute_ai_task`

    - `share_with_ai_v4..py`: No docstring

      Functions: `get_file_content`, `run_strategic_analysis`, `_get_summary_from_ai`, `_prune_chat_history`, `call_grok_with_retry`, `run_performance_profile`, `map_code_with_sub_agent`, `run_data_extraction`, `run_database_insertion`, `chat_with_groq`, `main`

    - `test_proactive_fixer.py`: No docstring

      Functions: `main`

    - `test_data_extraction.py`: No docstring

      Functions: `fetch_dummy_json`

    - `__init__.py`: Tools Package

This package contains various standalone command-line tools for developers
to interac...

    - `manager_dashboard_api.py`: Manager Dashboard API for Dyad.

This script provides a simple FastAPI endpoint that serves project ...

      Functions: `get_project_status`, `get_latest_mission_status`, `get_tool_health`, `get_dashboard_data`

    - `share_with_ai.py`: No docstring

      Functions: `get_chat_system_prompt`, `get_developer_system_prompt`, `read_file`, `create_code_map`, `run_supervisor`, `apply_code_change`, `delegate_to_swarm`, `call_grok_with_retry`, `run_chat_session`, `get_verified_client`, `main`

    - `test_i18n.py`: A simple script to test the internationalization (i18n) functionality.
This demonstrates how to corr...

      Functions: `main`

    - `run_ai_fixer.py`: No docstring

      Functions: `__init__`, `run_pylint`, `fix_file`, `run`, `main`

      Classes: `AICodeFixer`

    - `generate_report.py`: Report Generation Utility

This script reads data from the AI Success Tracker and generates a
text-b...

      Functions: `generate_performance_report`

    - `agentic_demo_ui.py`: Database Agent

This module contains a specialized agent for interacting with a Supabase
database, h...

      Functions: `__init__`, `is_available`, `insert_products`

      Classes: `DatabaseAgent`

    - `run_evaluator.py`: Evaluator Agent Tool

This script acts as a meta-cognitive agent. It analyzes mission logs and
succe...

      Functions: `run_evaluation`

    - `check_supabase_connection.py`: A standalone utility script to check the Supabase connection.

This tool loads secrets and attempts ...

      Functions: `check_connection`

    - `share_with_ai_enhance.py`: No docstring

      Functions: `debug_print`, `track_performance`, `handle_errors`, `log_api_call`, `inspect_object`, `gather_context`, `start_grok_chat_session_enhanced`, `generate_local_file_enhanced`, `main_enhanced`

      Classes: `ProjectContextGathererEnhanced`

    - `check_xai_connection.py`: A standalone utility script to check the X.AI (Grok-4) connection.

      Functions: `check_xai_connection`

    - `share_with_ai_v1.py`: No docstring

      Functions: `__init__`, `_get_project_structure`, `get_single_file_content`, `_get_summary_from_ai`

      Classes: `ProjectContextGatherer`

  - Directory: **test**

    Modules:

    - `test_tools.py`: Tests for the internal development and automation tools like run_ai_debugger.

      Functions: `test_run_internal_quick_fixes_with_no_fixable_issues`, `test_run_internal_quick_fixes_with_fixable_issue`

      Classes: `TestRunAIDebugger`

  - Directory: **.pytest_cache**

    - Directory: **v**

      - Directory: **cache**

  - Directory: **success_tracker**

    Modules:

    - `cli.py`: Command Line Interface für Success Tracker

  - Directory: **touch**

  - Directory: **.streamlit**

  - Directory: **experiments**

    Modules:

    - `ocr_document_manager.py`: No docstring

      Functions: `extract_text_from_image`, `extract_text_from_youtube`, `summarize_text_with_ai`, `run_ocr_workflow`

    - `currency_converter.py`: No docstring

      Functions: `setup_logging`, `__init__`, `convert`, `update_rates`, `save_rates`, `load_rates`, `run_experiment`

      Classes: `CurrencyConverter`

    - `my_test_feature.py`: No docstring

    - `bank_account_advanced.py`: No docstring

      Functions: `setup_logging`, `__init__`, `_generate_customer_number`, `deposit`, `withdraw`, `create_sub_account`, `rename_sub_account`, `transfer_between_sub_accounts`, `get_sub_account_balance`, `currency_calc`, `to_dict`, `from_dict`

      Classes: `BankAccount`

    - `sample_experiment.py`: No docstring

    - `grok2_promt.py`: No docstring

      Functions: `get_ai_response`, `create_sample_bank_account_data`, `load_json_file`

    - Directory: **logs**

      - Directory: **ai_analysis**

    - Directory: **src**

      - Directory: **features**

  - Directory: **tests**

    Modules:

    - `test_ai_modules.py`: Unit tests for core AI modules.
Validates the functionality of AI components in isolation using mock...

      Functions: `setUp`, `test_initialization`, `test_propose_fix_successful`, `test_propose_fix_when_client_unavailable`, `setUp`, `test_review_code_approved`, `test_review_code_rejected`, `test_review_code_api_error`, `setUp`, `test_enhance_prompt_with_mock`

      Classes: `TestDeveloperAI`, `TestDesignReviewer`, `TestPromptEnhancer`

    - `test_utils.py`: Utilities for running tests in isolated, sandboxed environments.

      Functions: `run_tests_in_multi_file_sandbox`

    - `new_test.py`: No docstring

      Functions: `setUp`, `test_deposit_flow_only_main_account`

    - `test_ai_test_runner.py`: Tests for the AI Test Runner itself.
Ensures that the runner correctly executes test suites and repo...

      Classes: `TestAITestRunnerExecution`

    - `test_comprehensive_validation.py`: No docstring

    - `test_qwen_connectivity.py`: No docstring

      Functions: `test_qwen_api`

    - `test_banking.py`: No docstring

      Functions: `setUp`, `test_initial_balance`, `test_deposit`, `test_deposit_negative_amount`, `test_withdraw`, `test_withdraw_insufficient_funds`, `test_create_sub_account`, `test_deposit_to_sub_account`, `test_create_sub_account_duplicate_name`, `test_create_sub_account_insufficient_funds_for_transfer`, `test_rename_sub_account_success`, `test_rename_sub_account_main`, `test_rename_sub_account_non_existent`, `test_rename_sub_account_to_existing_name`, `test_transfer_between_sub_accounts_success`, `test_transfer_between_sub_accounts_insufficient_funds`, `test_transfer_between_sub_accounts_non_existent_source`, `test_transfer_between_sub_accounts_non_existent_target`, `test_withdraw_from_sub_account`, `test_withdraw_from_non_existent_sub_account`, `setUp`, `tearDown`, `test_create_account`, `test_get_account`, `test_save_and_load_accounts`, `test_get_account_by_customer_number`, `test_update_account_details`, `test_update_non_existent_account`, `test_delete_account_success`, `test_delete_non_existent_account`, `test_list_all_accounts`, `test_check_name_exists`

      Classes: `TestBankAccount`, `TestBankingSystem`

    - `test_i18n.py`: Unit tests for the internationalization (i18n) system.
Ensures that text keys are correctly translat...

      Functions: `test_language_switching_for_key`, `test_all_languages_have_same_keys`

    - `test_guardian_chat.py`: No docstring

      Functions: `_create_mock_api_response`, `_create_mock_tool_call`, `test_groq_client_initialization`, `test_groq_client_methods`

      Classes: `TestGuardianChat`

    - `test_currency.py`: Unit tests for the CurrencyConverter class, verifying both live API and manual fallback logic.

      Functions: `mock_successful_api_response`, `mock_failed_api_response`, `test_live_conversion_successful`, `test_api_failure_fallback_to_manual`, `test_manual_conversion_works_as_expected`

    - `validation_runner.py`: Unit tests for the RetrievalAgent.

These tests use mocking to simulate network requests, allowing u...

      Functions: `setUp`, `test_fetch_and_summarize_success`, `test_fetch_and_summarize_http_error`, `test_fetch_and_summarize_connection_error`, `test_fetch_and_summarize_invalid_json`

      Classes: `TestRetrievalAgent`

    - `test_metacognition.py`: Metacognition Test Suite

This file is designed to test the supervisor's "meta-cognition" - its abil...

      Functions: `cause_error`, `test_handles_misleading_traceback`

      Classes: `MisleadingError`, `TestSupervisorMetacognition`

    - `test_supervisor_validation.py`: Testplan für supervisor.py - Validierung der aktuellen, funktionsbasierten Implementierung.

      Functions: `setUp`, `tearDown`, `test_automated_cycle_runs_without_crashing`, `test_manual_mode_triggers_refactoring`, `test_review_logic_for_failed_tests`, `test_review_logic_for_quality_issues`

      Classes: `TestSupervisorValidation`

    - `test_share_with_ai_validation.py`: No docstring

    - `test_success_tracker.py`: Tests für den SuccessTracker (JSON-Event-Storage und Knowledge-Base-Trigger).

      Functions: `setUp`, `tearDown`, `test_records_and_persists_events`, `test_success_rate_overall_and_by_type`, `test_successful_fix_triggers_knowledge_base`, `test_non_success_or_non_code_fix_does_not_trigger_kb`

      Classes: `TestSuccessTracker`

    - Directory: **unit**

      Modules:

      - `test_agent_factory_and_retriever.py`: Unit tests for the AgentFactory and the ContextualRetrieverAgent.

These tests validate the core log...

        Functions: `test_factory_selects_first_available_model`, `setUp`, `test_summarization_with_primary_client_success`, `test_summarization_with_fallback_client`

        Classes: `TestAgentFactory`, `TestContextualRetrieverAgent`

      - `test_code_mapper.py`: Unit tests for the CodeMapper agent.

These tests verify that the CodeMapper can accurately parse a ...

        Functions: `setUp`, `test_parse_file_with_class_and_function`, `__init__`, `greet`, `standalone_function`

        Classes: `TestCodeMapper`, `MyTestClass`

      - `test_database_agent.py`: Unit tests for the DatabaseAgent.

These tests use mocking to simulate the Supabase client, allowing...

        Functions: `setUp`, `test_insert_data_success`, `test_insert_data_database_error`, `test_execute_query_success`, `test_execute_query_database_error`, `test_agent_disabled_if_no_credentials`

        Classes: `TestDatabaseAgent`

      - `test_grok_interface.py`: No docstring

        Functions: `test_authentication_success`, `test_authentication_failure_no_key`, `test_get_text_response_success`, `test_get_json_response_success`, `test_get_json_response_parsing_failure`, `test_supervisor_can_start_refactoring_plan`

        Classes: `TestGrokAPIClient`

      - `test_save_executor.py`: Unit tests for the SafeExecutor class.

These tests use mocking to simulate the file system and subp...

        Functions: `setUp`, `test_non_interactive_plan_success`, `exists_side_effect`, `test_non_interactive_plan_failure_and_rollback`, `exists_side_effect`, `test_identify_and_backup_targets`, `exists_side_effect`

        Classes: `TestSafeExecutor`

      - `test_retrieval_agent.py`: No docstring

        Functions: `setUp`, `test_fetch_and_summarize_success`, `test_fetch_and_summarize_http_error`, `test_fetch_and_summarize_connection_error`, `test_fetch_and_summarize_invalid_json`

        Classes: `TestRetrievalAgent`

    - Directory: **.pytest_cache**

      - Directory: **v**

    - Directory: **integration**

      Modules:

      - `test_waechter_demo_integration.py`: Integration test for the Wächter Demo.

This test verifies the interaction and data flow between the...

        Functions: `test_full_orchestration_flow`

        Classes: `TestWaechterDemoIntegration`

    - Directory: **test_data**

    - Directory: **__init__.py**

    - Directory: **logs**

  - Directory: **performance_results**

  - Directory: **docs**

  - Directory: **logs**

    - Directory: **ai_analysis_legacy_utils**

    - Directory: **missions**

    - Directory: **ai_analysis**

    - Directory: **module_logs**

  - Directory: **.ai_backups**

    - Directory: **step_0**

    - Directory: **step_1**

  - Directory: **examples**

    Modules:

    - `webhook_integration.py`: Webhook Integration für externe Benachrichtigungen

      Functions: `__init__`, `send_quality_alert`

      Classes: `WebhookNotifier`

    - `basic_usage.py`: Grundlegende Verwendung des Success Trackers

    - `automated_monitoring.py`: Automatisierte Überwachung mit Success Tracker

      Functions: `run_quality_check`

    - `performance_dashboard.py`: Performance Dashboard mit Echtzeit-Updates

      Functions: `create_performance_dashboard`

    - `trend_analysis.py`: Trend-Analyse für Qualitätsmetriken

      Functions: `analyze_quality_trends`

    - `custom_metrics.py`: Beispiel für benutzerdefinierte Metriken

      Functions: `collect_api_response_time`, `collect_memory_usage`

  - Directory: **.github**

    - Directory: **workflows**

  - Directory: **app_utils**

    Modules:

    - `ai_logging.py`: No docstring

      Functions: `setup_logging`, `setup_ai_logging`, `log_for_ai`

    - `ai_collector.py`: No docstring

      Functions: `__init__`, `collect_test_step`, `collect_data`, `clear_data`, `get_summary`

      Classes: `AIDataCollector`

    - `__init__.py`: Internationalization (i18n) package for the Banking System.

    - Directory: **ai_logging**

    - Directory: **i18n**

      Modules:

      - `get_text.py`: No docstring

        Functions: `get_text`, `aprint`

      - `__init__.py`: Internationalization (i18n) package for the Banking System.

      - `texts.py`: No docstring

      - `language_tools.py`: No docstring

        Functions: `choose_language`, `get_available_languages`, `is_valid_language`

  - Directory: **templates**

    - Directory: **settings**

    - Directory: **partials**

  - Directory: **knowledge_base**

  - Directory: **.ai_memory**

  - Directory: **neo_swarm**

    - Directory: **experiments**

      - Directory: **demo**

        Modules:

        - `waechter_demo.py`: No docstring

          Functions: `extract_data_from_url`, `insert_data_to_db`

        - `database_agent.py`: Database Agent

A specialized agent for interacting with a Supabase database.

          Functions: `__init__`, `is_available`, `insert_products`

          Classes: `DatabaseAgent`

        - `test_extraction.py`: No docstring

          Functions: `test_dummy_json_extraction`

        - `retrieval_agent.py`: No docstring

          Functions: `fetch_and_summarize`

          Classes: `RetrievalAgent`

        - `orchestrator.py`: Robust Demo Orchestrator

This script provides a stable, non-LLM-based demonstration of the core
age...

          Functions: `run_demo_flow`

          Classes: `ProductRecord`

        - `demo_ui.py`: No docstring

          Functions: `handle_data_extraction`, `handle_database_insertion`

  - Directory: **src**

    Modules:

    - `feature_manager.py`: No docstring

      Functions: `setup_ai_logging`, `log_for_ai`, `__init__`, `_ensure_directories`, `discover_experiments`, `load_features`, `_load_features_from_file`, `_sync_features_with_filesystem`, `_add_newly_discovered_features`, `_remove_stale_features`, `save_features`, `is_enabled`, `toggle_feature`, `integrate_feature`

      Classes: `FeatureManager`

    - `feature_manager_cli.py`: Command-Line Interface for the Feature Manager.

This script provides the user-facing interaction fo...

      Functions: `setup_ai_logging`, `log_for_ai`, `_display_features_cli`, `_feature_action_menu_cli`, `run_feature_manager_cli`

    - `__init__.py`: No docstring

    - `web_server.py`: No docstring

      Functions: `get_file_content`, `apply_fix_to_file`, `display_balance_web`, `analyze_manager_data`, `_get_page_context`, `create_access_token`

      Classes: `StateSequence`

    - `run_web.py`: Web Server Runner

This script starts the FastAPI web server using Uvicorn.
Run this file to start t...

    - `main.py`: Module for main.

      Functions: `print_separator`, `cli_choose_language`, `select_currency`, `display_balance`, `create_account_flow`, `user_logout`, `display_logged_out_menu`, `display_customer_menu`, `display_manager_menu`, `display_developer_menu`, `handle_logged_out_menu`, `handle_customer_menu`, `handle_transfer_flow`, `handle_history_display`, `handle_sub_account_menu`, `handle_developer_menu`, `handle_manager_menu`, `main`

    - `integration_test.py`: No docstring

      Functions: `run_integration_test`

    - Directory: **core**

      Modules:

      - `banking_system.py`: Module for banking system.

        Functions: `__init__`, `load_accounts`, `save_accounts`, `generate_customer_number`, `create_account`, `get_account`, `get_accounts_by_owner`, `get_account_by_customer_number`, `delete_account`, `list_all_accounts`, `check_name_exists`, `update_account`, `transfer_between_customers`

        Classes: `BankingSystem`

      - `banking_api.py`: Module for banking api.

        Functions: `_get_system`, `get_account_details`, `get_transaction_history`, `get_all_accounts_summary`, `get_sub_account_balance`, `api_create_account`, `api_make_deposit`, `api_make_withdrawal`, `api_transfer_funds`

      - `__init__.py`: No docstring

      - `supabase_client.py`: Supabase Client Module

This module provides a centralized, robust client for all interactions
with ...

        Functions: `__init__`, `is_available`, `get_all_accounts_data`, `save_all_accounts_data`, `get_db_client`

        Classes: `SupabaseClient`

      - Directory: **logs**

    - Directory: **config**

      Modules:

      - `config_loader.py`: Centralized Configuration Loader.

This module provides a single function to load secrets into the e...

        Functions: `load_secrets_into_environment`, `replacer`

      - `config.py`: No docstring

      - `models.py`: No docstring

      - `__init__.py`: No docstring

      - `settings.py`: Centralized settings for the application.

This module acts as a singleton to hold global state like...

        Functions: `__init__`, `set_language`, `get_language`, `get_ai_model`

        Classes: `AppSettings`

    - Directory: **auth**

      Modules:

      - `__init__.py`: No docstring

      - `login.py`: Module for login.

        Functions: `login_user`

      - Directory: **logs**

    - Directory: **experiments**

      Modules:

      - `mvp_menu_v2.py`: Module for new2.

        Functions: `start_customer_ai_chat`, `start_customer_ai_chat`

      - `mvp_menu_v1.py`: Module for new.

        Functions: `get_text`, `print_separator`, `cli_choose_language`, `select_currency`, `display_balance`, `create_account_flow`, `user_logout`, `start_customer_ai_chat`, `display_logged_out_menu`, `display_customer_menu`, `display_manager_menu`, `handle_logged_out_menu`, `handle_customer_menu`, `handle_manager_menu`, `main`

      - `sample_experiment.py`: No docstring

        Functions: `run_experiment`

      - `grok_persona_prompts.py`: Module for grok promt.

        Functions: `get_ai_response`, `create_sample_bank_account_data`

      - `login_variant_v1.py`: Module for new.

        Functions: `login_user`

    - Directory: **features**

      Modules:

      - `currency_converter.py`: Module for currency converter.

        Functions: `__init__`, `fetch_live_rates`, `convert`, `update_rates`, `save_rates`, `load_rates`, `run_experiment`

        Classes: `CurrencyConverter`

      - `__init__.py`: No docstring

      - `chat_assistant.py`: Module for chat assistant.

        Functions: `load_ai_context`

      - `ai_insights.py`: Module for ai insights.

        Functions: `load_ai_context`, `generate_insights_prompt`

      - `ai_context_loader.py`: Module for ai context loader.

        Functions: `load_ai_context_from_file`, `get_ai_context`

      - Directory: **logs**

    - Directory: **utils**

      Modules:

      - `ai_logging.py`: Compatibility shim for the ai_logging module.

This module catches imports from the old 'utils' path...

    - Directory: **logs**

      - Directory: **missions**

      - Directory: **ai_analysis**

      - Directory: **module_logs**

    - Directory: **accounts**

      Modules:

      - `manage_accounts.py`: Module for manage accounts.

        Functions: `__init__`, `_add_transaction`, `deposit`, `withdraw`, `transfer_between_sub_accounts`, `get_balance`, `get_total_balance`, `create_sub_account`, `rename_sub_account`, `to_dict`, `from_dict`

        Classes: `BankAccount`

      - `__init__.py`: No docstring

    - Directory: **ai**

      Modules:

      - `contextual_retriever_agent.py`: No docstring

        Functions: `__init__`, `_read_file`, `get_summarized_context`

        Classes: `ContextualRetrieverAgent`

      - `add_knowledge_manual.py`: Module for add knowledge manual.

        Functions: `add_specific_design_rule`

      - `customer_ai.py`: No docstring

        Functions: `__init__`, `is_available`, `_sanitize_input`, `_categorize_amount`, `get_investment_advice`

        Classes: `FinancialAdvisorAI`

      - `code_mapper.py`: Code Intelligence Engine for the AI Agent Swarm.

This module is responsible for parsing the project...

        Functions: `__init__`, `_parse_file`, `generate_and_store_map`

        Classes: `FunctionDef`, `ClassDef`, `FileMap`, `CodeMapper`

      - `performance_tuner.py`: Performance-Tuner Sub-Agent

This module uses Python's built-in cProfile to analyze the performance
...

        Functions: `profile_function`

        Classes: `PerformanceTuner`

      - `markov_analyzer.py`: Markov Chain Analyzer

This module provides a simple, dependency-free implementation of a Markov cha...

        Functions: `__init__`, `get_error_sequence`, `_get_state_from_error`, `train`, `predict_next_error`

        Classes: `MarkovAnalyzer`

      - `triage_agent.py`: No docstring

        Functions: `__init__`, `create_refactoring_plan`

        Classes: `RefactoringStep`, `RefactoringPlan`, `TriageAgent`

      - `qwen_interface.py`: No docstring

        Functions: `__init__`, `is_available`, `check_model_availability`, `get_text_response`

        Classes: `QwenAPIClient`

      - `anthropic_interface.py`: Module for Anthropic Interface

This module provides a client to interact with the Anthropic (Claude...

        Functions: `__init__`, `query`

        Classes: `AnthropicAPIClient`

      - `safe_executor.py`: Provides a SafeExecutor class to run shell commands from an AI plan
with backup, user confirmation, ...

        Functions: `__init__`, `cleanup`, `_backup_file`, `_identify_and_backup_targets`, `_rollback_step`, `_show_status`, `run_non_interactive_plan`, `run_interactive_plan`

        Classes: `SafeExecutor`

      - `knowledge_base.py`: Modul zur Verwaltung einer einfachen, dateibasierten Wissensdatenbank.
Speichert erfolgreiche Proble...

        Functions: `_ensure_kb_directory`, `save_successful_interaction`, `save_failed_interaction`, `load_relevant_knowledge`, `get_knowledge_summary_path`, `load_knowledge_summary`, `save_knowledge_summary`, `load_all_knowledge`

      - `csv_validation_agent.py`: No docstring

        Functions: `__init__`, `set_language`, `_find_closest_tables`, `validate_csv_schema`

        Classes: `Relationship`, `TableSchema`, `ValidationAgent`

      - `mission_control.py`: Mission Control: The strategic brain for the AI Supervisor.

This module will be responsible for:
- ...

        Functions: `__init__`, `_setup_log_file`, `set_status`, `add_plan_step`, `to_dict`, `__enter__`, `__exit__`

        Classes: `MissionStatus`, `Mission`

      - `ai_chat.py`: Generic AI Chat Module
Handles the interaction loop with the Groq API.

        Functions: `start_ai_chat`

      - `agent_factory.py`: No docstring

        Functions: `__init__`, `_get_verified_client`, `create_agents`

        Classes: `AgentFactory`

      - `grok_interface.py`: Module for grok interface.

This module provides a robust, reusable client for all interactions with...

        Functions: `deprecated`, `new_func`, `__init__`, `is_available`, `list_available_models`, `check_model_availability`, `_execute_chat_completion`, `get_text_response`, `get_json_response`, `query`, `stream_query`, `get_code_response`

        Classes: `GrokAPIClient`

      - `database_agent.py`: Database Agent

This module contains a specialized agent for interacting with a Supabase
database, h...

        Functions: `__init__`, `is_available`, `insert_data`, `execute_query`

        Classes: `Query`, `DatabaseAgent`

      - `retrieval_agent.py`: No docstring

        Functions: `fetch_and_summarize`

        Classes: `RetrievalAgent`

      - `success_tracker.py`: Intelligenter Success Tracker für Agenten-Schwarm

Dieses Modul stellt den SuccessTracker als zentra...

        Functions: `calculate_agent_synergy`, `identify_optimal_task_delegation`, `__init__`, `_load_data`, `_save_data`, `record_agent_event`, `_generate_learning_metadata`, `_estimate_task_complexity`, `_calculate_context_similarity`, `_trigger_adaptive_learning`, `_analyze_failure_patterns`, `_reinforce_successful_patterns`, `record_event`, `get_success_rate`, `get_agent_success_rate`, `get_swarm_performance_summary`, `_get_agent_specialization`, `_analyze_performance_trends`, `_calculate_coordination_efficiency`, `_generate_optimization_recommendations`, `_invalidate_caches`, `export_learning_data`, `get_agent_recommendations`, `_generate_agent_specific_recommendations`

        Classes: `SwarmIntelligence`, `SuccessTracker`

      - `validation_agent_demo.py`: No docstring

        Functions: `health_check`, `is_termination_message`

        Classes: `EventInput`

      - `__init__.py`: AI modules for the banking application.

      - `design_reviewer.py`: Design Reviewer Sub-Agent

This module contains a specialized AI agent responsible for reviewing cod...

        Functions: `__init__`, `review_code`

        Classes: `ReviewResult`, `DesignReviewer`

      - `konstrukteur.py`: Module for konstrukteur.

        Functions: `__init__`, `_setup_sandbox`, `_run_tests_in_sandbox`, `create_feature`

        Classes: `Konstrukteur`

      - `mission_manager.py`: Mission Manager

This module centralizes the logic for setting, loading, and clearing
the supervisor...

        Functions: `set_mission`, `load_mission`, `clear_mission`

      - `strategist_swarm.py`: Module for the Strategist Swarm.

This script runs a dedicated AutoGen swarm to perform high-level s...

        Functions: `main`

      - `ai_context_builder.py`: AI Context Builder
This module is the "memory database" for the AI. It gathers and formats
the neces...

        Functions: `_read_file_content`, `_read_json_file`, `get_project_structure`, `get_developer_context`, `get_manager_context`

      - `run_ai_fixer.py`: No docstring

        Functions: `get_file_content`, `apply_fix_to_file`, `record_rejected_fix`, `run_fixer`

      - `chatbot_manager.py`: No docstring

        Functions: `get_assistant_for_user`

      - `einpflegen_von_wissen.py`: Module for einpflegen von wissen.

        Functions: `add_design_rule_to_knowledge_base`

      - `new.py`: Unit tests for the SafeExecutor class.

These tests use mocking to simulate the file system and subp...

        Functions: `setUp`, `test_non_interactive_plan_success`, `test_non_interactive_plan_failure_and_rollback`, `test_identify_and_backup_targets`

        Classes: `TestSafeExecutor`

      - `intent_mapper.py`: Intent Mapper Sub-Agent

This module contains a specialized, fast AI agent whose sole purpose is to
...

        Functions: `__init__`, `map_user_intent`

        Classes: `IntentResponse`, `IntentMapper`

      - `developer_ai.py`: Developer AI Module
This module contains the DeveloperAI class, which acts as a specialized interfac...

        Functions: `__init__`, `is_available`, `propose_fix`

        Classes: `DeveloperAI`

      - `prompt_enhancer.py`: Prompt Enhancer Module

This module provides a centralized service for intelligently enhancing
user ...

        Functions: `_read_file_safely`, `__init__`, `get_initial_guardian_context`

        Classes: `PromptEnhancer`

      - `input_validator.py`: Input Validator Module

This module provides reusable components for validating input data
using Pyd...

        Functions: `validate_mission_params`

        Classes: `MissionParameters`

      - `system_design_agent.py`: System-Design & Performance Analysis Sub-Agent

This module contains a specialized AI agent responsi...

        Functions: `__init__`, `is_available`, `analyze_project_health`

        Classes: `SystemDesignAgent`

      - `run_ai_debugger.py`: No docstring

        Functions: `run_pylint`, `apply_internal_fixers`, `pre_flight_check`, `write_status_to_file`, `run_full_refactoring_cycle`

      - `xai_interface.py`: X.AI API Client

This module provides a dedicated client for interacting with the x.ai API (Grok-4)....

        Functions: `__init__`, `is_available`, `get_chat_response`

        Classes: `XAIClient`

      - `orchestrator_agent.py`: Orchestrator Agent Module

This module contains the OrchestratorAgent, a high-level agent responsibl...

        Functions: `__init__`, `_get_llm_config`, `_create_agent`, `get_agent`

        Classes: `OrchestratorAgent`

    - Directory: **app_utils**

      Modules:

      - `ai_logging.py`: Module for ai logging.

        Functions: `setup_logging`, `setup_ai_logging`, `log_for_ai`

      - `ai_collector.py`: No docstring

        Functions: `__init__`, `collect_test_step`, `collect_data`, `clear_data`, `get_summary`

        Classes: `AIDataCollector`

      - `__init__.py`: No docstring

      - `vector_db.py`: No docstring

        Functions: `get_weaviate_client`, `store_in_weaviate`

      - `i18n.py`: No docstring

        Functions: `get_text`

      - `currency.py`: Currency Conversion Module

This module provides a simple currency converter.
For this initial versi...

        Functions: `__init__`, `get_available_currencies`, `convert`

        Classes: `CurrencyConverter`

      - Directory: **i18n**

        Modules:

        - `get_text.py`: Module for get text.

          Functions: `get_text`, `aprint`

        - `__init__.py`: i18n module for internationalization support.

        - `texts.py`: Central repository for all internationalized text strings in the application.

This dictionary-based...

        - `language_tools.py`: No docstring

          Functions: `choose_language`, `get_available_languages`, `is_valid_language`, `detect_language`

    - Directory: **.ai_memory**

    - Directory: **i18n**

    - Directory: **project_utils**

      Modules:

      - `context_gatherer.py`: Module for gathering project context, such as file structure and contents.

        Functions: `__init__`, `_get_project_structure`, `get_single_file_content`

        Classes: `ProjectContextGatherer`

      - `__init__.py`: Project-specific utility tools.

    - Directory: **src**

      - Directory: **features**
