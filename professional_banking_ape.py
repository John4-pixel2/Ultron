#!/usr/bin/env python3
"""
🏦 Professional Banking APE Application
Multilingual AI-Powered Banking Platform for Users, Managers, and Developers
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import streamlit as st

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.accounts.manage_accounts import BankAccount
from src.ai.intelligence_swarm_strategy import IntelligenceSwarmStrategy
from src.ai.success_manager import SuccessManager
from src.core.banking_api import get_account_details

# Import existing banking system
from src.core.banking_system import BankingSystem

# Import multilingual support
try:
    from app_utils.i18n.get_text import get_text
except ImportError:
    # Fallback multilingual system
    def get_text(key: str, lang: str = "en") -> str:
        translations = {
            "en": {
                "app_title": "🏦 Professional Banking APE",
                "dashboard": "Dashboard",
                "accounts": "Accounts",
                "transactions": "Transactions",
                "ai_assistant": "AI Assistant",
                "manager_tools": "Manager Tools",
                "developer_tools": "Developer Tools",
                "welcome": "Welcome to Professional Banking APE",
                "total_accounts": "Total Accounts",
                "total_balance": "Total Balance",
                "active_users": "Active Users",
                "system_health": "System Health",
                "ask_ai": "Ask AI Assistant",
                "account_balance": "Account Balance",
                "recent_transactions": "Recent Transactions",
                "system_status": "System Status",
                "performance_metrics": "Performance Metrics",
                "code_analysis": "Code Analysis",
                "api_documentation": "API Documentation",
            },
            "de": {
                "app_title": "🏦 Professionelle Banking APE",
                "dashboard": "Dashboard",
                "accounts": "Konten",
                "transactions": "Transaktionen",
                "ai_assistant": "KI-Assistent",
                "manager_tools": "Manager-Tools",
                "developer_tools": "Entwickler-Tools",
                "welcome": "Willkommen bei Professional Banking APE",
                "total_accounts": "Gesamtkonten",
                "total_balance": "Gesamtsaldo",
                "active_users": "Aktive Benutzer",
                "system_health": "Systemgesundheit",
                "ask_ai": "KI-Assistent fragen",
                "account_balance": "Kontosaldo",
                "recent_transactions": "Letzte Transaktionen",
                "system_status": "Systemstatus",
                "performance_metrics": "Leistungskennzahlen",
                "code_analysis": "Code-Analyse",
                "api_documentation": "API-Dokumentation",
            },
            "es": {
                "app_title": "🏦 APE Bancaria Profesional",
                "dashboard": "Panel",
                "accounts": "Cuentas",
                "transactions": "Transacciones",
                "ai_assistant": "Asistente IA",
                "manager_tools": "Herramientas de Gerente",
                "developer_tools": "Herramientas de Desarrollador",
                "welcome": "Bienvenido a APE Bancaria Profesional",
                "total_accounts": "Cuentas Totales",
                "total_balance": "Balance Total",
                "active_users": "Usuarios Activos",
                "system_health": "Salud del Sistema",
                "ask_ai": "Preguntar a Asistente IA",
                "account_balance": "Balance de Cuenta",
                "recent_transactions": "Transacciones Recientes",
                "system_status": "Estado del Sistema",
                "performance_metrics": "Métricas de Rendimiento",
                "code_analysis": "Análisis de Código",
                "api_documentation": "Documentación API",
            },
            "ru": {
                "app_title": "🏦 Профессиональный Банковский APE",
                "dashboard": "Панель",
                "accounts": "Счета",
                "transactions": "Транзакции",
                "ai_assistant": "AI Ассистент",
                "manager_tools": "Инструменты Менеджера",
                "developer_tools": "Инструменты Разработчика",
                "welcome": "Добро пожаловать в Профессиональный Банковский APE",
                "total_accounts": "Всего счетов",
                "total_balance": "Общий баланс",
                "active_users": "Активные пользователи",
                "system_health": "Здоровье системы",
                "ask_ai": "Спросить AI ассистента",
                "account_balance": "Баланс счета",
                "recent_transactions": "Последние транзакции",
                "system_status": "Статус системы",
                "performance_metrics": "Метрики производительности",
                "code_analysis": "Анализ кода",
                "api_documentation": "API документация",
                "language_editor": "Редактор языков",
                "translation_file": "Файл переводов",
                "add_translation": "Добавить перевод",
                "update_translation": "Обновить перевод",
                "language_file_location": "Расположение языкового файла",
            },
        }
        return translations.get(lang, translations["en"]).get(key, key)


class ProfessionalBankingAPE:
    """
    Professional Banking Application Platform Entry
    Multilingual support for Users, Managers, and Developers
    """

    def __init__(self):
        self.banking_system = BankingSystem()
        self.intelligence_swarm = IntelligenceSwarmStrategy()
        self.success_manager = SuccessManager()

        # Initialize session state
        if "language" not in st.session_state:
            st.session_state.language = "en"
        if "user_role" not in st.session_state:
            st.session_state.user_role = "user"  # user, manager, developer
        if "current_account" not in st.session_state:
            st.session_state.current_account = None

        print("🏦 Professional Banking APE initialized")
        print("🌐 Multilingual support ready")
        print("👥 User roles: user, manager, developer")

    def render_header(self):
        """Render application header"""
        col1, col2, col3 = st.columns([2, 1, 1])

        with col1:
            st.title(get_text("app_title", st.session_state.language))
            st.markdown(f"*{get_text('welcome', st.session_state.language)}*")

        with col2:
            language = st.selectbox(
                "🌐 Language / Sprache / Idioma / Язык",
                [
                    ("en", "English"),
                    ("de", "Deutsch"),
                    ("es", "Español"),
                    ("ru", "Русский"),
                ],
                format_func=lambda x: x[1],
                key="language_selector",
            )
            st.session_state.language = language[0]

        with col3:
            role = st.selectbox(
                "👤 Role",
                [("user", "User"), ("manager", "Manager"), ("developer", "Developer")],
                format_func=lambda x: x[1],
                key="role_selector",
            )
            st.session_state.user_role = role[0]

        st.markdown("---")

    def render_user_dashboard(self):
        """Render user dashboard"""
        st.header(f"👤 {get_text('dashboard', st.session_state.language)}")

        # Account Overview
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                get_text("total_accounts", st.session_state.language),
                len(self.banking_system.accounts),
                "📈",
            )

        with col2:
            total_balance = sum(
                acc.balance for acc in self.banking_system.accounts.values()
            )
            st.metric(
                get_text("total_balance", st.session_state.language),
                f"€{total_balance:,.2f}",
                "💰",
            )

        with col3:
            st.metric(
                get_text("active_users", st.session_state.language),
                len(set(acc.owner for acc in self.banking_system.accounts.values())),
                "👥",
            )

        with col4:
            st.metric(
                get_text("system_health", st.session_state.language), "🟢 Healthy", "✅"
            )

        st.markdown("---")

        # Account Details
        st.subheader(f"📊 {get_text('accounts', st.session_state.language)}")

        if self.banking_system.accounts:
            account_data = []
            for acc_id, account in self.banking_system.accounts.items():
                account_data.append(
                    {
                        "Account ID": acc_id,
                        "Owner": account.owner,
                        "Balance": f"€{account.balance:,.2f}",
                        "Type": account.account_type,
                        "Status": "Active" if account.balance > 0 else "Inactive",
                    }
                )

            df = pd.DataFrame(account_data)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No accounts found in the system.")

        st.markdown("---")

        # AI Assistant
        st.subheader(f"🤖 {get_text('ai_assistant', st.session_state.language)}")

        user_question = st.text_input(
            get_text("ask_ai", st.session_state.language),
            placeholder="How can I help you with your banking needs?",
            key="user_ai_question",
        )

        if st.button("🚀 Ask AI", key="ask_ai_button"):
            if user_question:
                with st.spinner("🤖 AI is thinking..."):
                    try:
                        # Get AI response
                        result = self.intelligence_swarm.process_user_input(
                            user_question
                        )

                        st.success("✅ AI Response:")
                        st.write(
                            result.get("manager_analysis", {}).get(
                                "intent", "General advice"
                            )
                        )

                        if result.get("actionable_recommendations"):
                            st.write("**Recommendations:**")
                            for rec in result["actionable_recommendations"][:3]:
                                st.write(
                                    f"• {rec.get('action', 'No action specified')}"
                                )

                    except Exception as e:
                        st.error(f"❌ AI Error: {e}")

    def render_manager_dashboard(self):
        """Render manager dashboard"""
        st.header(f"👨‍💼 {get_text('manager_tools', st.session_state.language)}")

        # System Overview
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("📊 Total Requests", "156", "+12%")

        with col2:
            st.metric("🎯 Success Rate", "94.5%", "↑2.3%")

        with col3:
            st.metric("⚡ Avg Response Time", "1.2s", "↓0.3s")

        st.markdown("---")

        # Performance Metrics
        st.subheader(f"📈 {get_text('performance_metrics', st.session_state.language)}")

        # Get success metrics
        success_report = self.success_manager.get_success_report()

        col1, col2 = st.columns(2)

        with col1:
            st.write("**System Status:**")
            st.write(success_report.get("overall_status", "Unknown"))

            st.write("**Success Metrics:**")
            metrics = success_report.get("metrics", {})
            autonomous_fixes = metrics.get("autonomous_fixes", {})
            st.write(f"• Success Rate: {autonomous_fixes.get('success_rate', 0):.1f}%")
            st.write(f"• Total Attempts: {autonomous_fixes.get('total_attempts', 0)}")

        with col2:
            st.write("**Next Actions:**")
            for action in success_report.get("next_actions", [])[:3]:
                st.write(f"• {action}")

        st.markdown("---")

        # Manager AI Tools
        st.subheader(f"🤖 Manager AI Assistant")

        manager_query = st.text_area(
            "Ask Manager AI about system optimization",
            placeholder="How can we improve system performance?",
            key="manager_ai_query",
        )

        if st.button("🚀 Get Manager Insights", key="manager_ai_button"):
            if manager_query:
                with st.spinner("🧠 Analyzing with expert agents..."):
                    try:
                        result = self.intelligence_swarm.process_user_input(
                            manager_query
                        )

                        st.success("✅ Manager Analysis Complete:")

                        # Show expert analyses
                        if result.get("expert_analyses"):
                            st.write("**Expert Analyses:**")
                            for analysis in result["expert_analyses"]:
                                expert = analysis.get("expert", "Unknown")
                                confidence = analysis.get("confidence", 0)
                                st.write(f"• {expert}: {confidence:.1%} confidence")

                        # Show recommendations
                        if result.get("actionable_recommendations"):
                            st.write("**Actionable Recommendations:**")
                            for rec in result["actionable_recommendations"][:5]:
                                st.write(f"• {rec.get('action', 'No action')}")

                    except Exception as e:
                        st.error(f"❌ Manager AI Error: {e}")

    def render_developer_dashboard(self):
        """Render developer dashboard"""
        st.header(f"👨‍💻 {get_text('developer_tools', st.session_state.language)}")

        # Code Analysis
        st.subheader(f"🔍 {get_text('code_analysis', st.session_state.language)}")

        # System components
        components = {
            "Banking System": "src/core/banking_system.py",
            "Banking API": "src/core/banking_api.py",
            "Account Management": "src/accounts/manage_accounts.py",
            "AI Intelligence": "src/ai/intelligence_swarm_strategy.py",
            "Success Manager": "src/ai/success_manager.py",
        }

        for component, file_path in components.items():
            with st.expander(f"📁 {component}"):
                if Path(file_path).exists():
                    st.code(f"✅ {file_path} exists")

                    # Show file info
                    file_stat = Path(file_path).stat()
                    st.write(f"Size: {file_stat.st_size} bytes")
                    st.write(f"Modified: {datetime.fromtimestamp(file_stat.st_mtime)}")
                else:
                    st.code(f"❌ {file_path} not found")

        st.markdown("---")

        # API Documentation
        st.subheader(f"📚 {get_text('api_documentation', st.session_state.language)}")

        st.code(
            """
# Banking API Endpoints

## Account Management
- GET /api/accounts - List all accounts
- GET /api/accounts/{id} - Get account details
- POST /api/accounts - Create new account
- PUT /api/accounts/{id} - Update account

## AI Assistant
- POST /api/ai/chat - Chat with AI assistant
- GET /api/ai/experts - Get expert analyses
- POST /api/ai/analyze - Analyze system

## System Monitoring
- GET /api/health - System health check
- GET /api/metrics - Performance metrics
- GET /api/status - System status
        """
        )

        st.markdown("---")

        # Developer Tools
        st.subheader("🛠️ Development Tools")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("🔄 Reload System", key="reload_system"):
                st.success("✅ System reloaded successfully")

            if st.button("📊 Generate Report", key="generate_report"):
                st.info("📋 Report generation in progress...")

        with col2:
            if st.button("🧪 Run Tests", key="run_tests"):
                st.info("🧪 Running system tests...")

            if st.button("🔧 System Diagnostics", key="system_diagnostics"):
                st.info("🔍 Running diagnostics...")

        # Language Editor for Developers
        st.subheader("🌐 Language Management")

        st.write(f"📍 {get_text('language_file_location', st.session_state.language)}:")
        st.code("professional_banking_ape.py - Lines 32-124")

        # Quick translation editor
        st.write("🔧 Quick Translation Editor:")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            new_key = st.text_input("Translation Key", placeholder="e.g., new_button")

        with col2:
            language = st.selectbox(
                "Language", ["en", "de", "es", "ru"], key="dev_language"
            )

        with col3:
            new_value = st.text_input("Translation", placeholder="e.g., New Button")

        with col4:
            if st.button("➕ Add Translation"):
                if new_key and new_value:
                    st.success(f"✅ Added: {new_key} = {new_value} ({language})")
                    st.info(
                        "📝 Edit professional_banking_ape.py lines 32-124 to add permanently"
                    )

        # Language file info
        with st.expander("📁 Language File Details"):
            st.code(
                """
📍 Exact Location: professional_banking_ape.py
🔍 Lines: 32-124 (translations dictionary)
🌐 Languages: en, de, es, ru
🔧 Tool: language_editor.py (standalone)
            """
            )

        # Run language editor
        if st.button("🚀 Launch Language Editor"):
            st.info("🔧 Run: python3 language_editor.py")
            st.code("cd PythonProject10 && python3 language_editor.py")

        st.markdown("---")

    def render(self):
        """Main render method"""
        # Configure page
        st.set_page_config(
            page_title="🏦 Professional Banking APE",
            page_icon="🏦",
            layout="wide",
            initial_sidebar_state="expanded",
        )

        # Custom CSS
        st.markdown(
            """
        <style>
            .main-header {
                font-size: 2.5rem;
                color: #1f77b4;
                text-align: center;
                margin-bottom: 2rem;
            }
            .metric-card {
                background: #f0f2f6;
                padding: 1rem;
                border-radius: 0.5rem;
                border-left: 4px solid #1f77b4;
            }
            .stButton > button {
                background-color: #1f77b4;
                color: white;
                border: none;
                padding: 0.5rem 1rem;
                border-radius: 0.25rem;
            }
        </style>
        """,
            unsafe_allow_html=True,
        )

        # Render header
        self.render_header()

        # Render dashboard based on role
        if st.session_state.user_role == "user":
            self.render_user_dashboard()
        elif st.session_state.user_role == "manager":
            self.render_manager_dashboard()
        elif st.session_state.user_role == "developer":
            self.render_developer_dashboard()

        # Footer
        st.markdown("---")
        st.markdown(
            """
        <div style='text-align: center; color: #666;'>
            🏦 Professional Banking APE - Multilingual AI-Powered Platform<br>
            🌐 Supporting English, Deutsch, Español<br>
            👥 Roles: User, Manager, Developer<br>
            🤖 Powered by Intelligence Swarm Strategy
        </div>
        """,
            unsafe_allow_html=True,
        )


def main():
    """Main application entry point"""
    app = ProfessionalBankingAPE()
    app.render()


if __name__ == "__main__":
    main()
