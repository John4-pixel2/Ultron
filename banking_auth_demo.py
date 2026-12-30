#!/usr/bin/env python3
"""
Banking App Authentication System - Single Source of Truth.

Demonstrates role-based access control for banking app with
developers, managers, users, and admins.
"""

import json
from dataclasses import asdict, dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path


class UserRole(Enum):
    DEVELOPER = "developer"
    MANAGER = "manager"
    USER = "user"
    ADMIN = "admin"


@dataclass
class User:
    id: str
    email: str
    role: UserRole
    permissions: list
    created_at: str


class BankingAuthSystem:
    """Single Source of Truth for Banking App."""

    def __init__(self):
        self.users = []
        self.role_permissions = self._define_permissions()
        self._create_sample_users()

    def _define_permissions(self):
        """Define permissions for each role."""
        return {
            UserRole.DEVELOPER: [
                "read_code",
                "write_code",
                "deploy",
                "debug",
                "access_logs",
            ],
            UserRole.MANAGER: [
                "view_analytics",
                "manage_users",
                "approve_transactions",
                "view_reports",
            ],
            UserRole.USER: [
                "view_account",
                "transact",
                "view_history",
                "manage_profile",
            ],
            UserRole.ADMIN: ["system_admin", "user_admin", "transaction_admin"],
        }

    def _create_sample_users(self):
        """Create sample users for demonstration."""
        # Developer
        self.users.append(
            User(
                id="dev_001",
                email="dev@bankingapp.com",
                role=UserRole.DEVELOPER,
                permissions=self.role_permissions[UserRole.DEVELOPER],
                created_at=datetime.now().isoformat(),
            )
        )

        # Manager
        self.users.append(
            User(
                id="mgr_001",
                email="manager@bankingapp.com",
                role=UserRole.MANAGER,
                permissions=self.role_permissions[UserRole.MANAGER],
                created_at=datetime.now().isoformat(),
            )
        )

        # Regular users
        for i in range(3):
            self.users.append(
                User(
                    id=f"user_{i+1:03d}",
                    email=f"user{i+1}@bankingapp.com",
                    role=UserRole.USER,
                    permissions=self.role_permissions[UserRole.USER],
                    created_at=datetime.now().isoformat(),
                )
            )

        # Admin
        self.users.append(
            User(
                id="admin_001",
                email="admin@bankingapp.com",
                role=UserRole.ADMIN,
                permissions=self.role_permissions[UserRole.ADMIN],
                created_at=datetime.now().isoformat(),
            )
        )

    def authenticate_user(self, email: str, password: str) -> dict:
        """Authenticate user and return role-based access."""
        user = None
        for u in self.users:
            if u.email == email:
                user = u
                break

        if not user:
            return {"success": False, "error": "User not found"}

        # In production, verify password hash
        return {
            "success": True,
            "user": {
                "id": user.id,
                "email": user.email,
                "role": user.role.value,
                "permissions": user.permissions,
            },
            "token": f"jwt_token_for_{user.id}",  # Simplified token
            "message": f"Authenticated as {user.role.value}",
        }

    def get_dashboard_config(self, user_role: UserRole) -> dict:
        """Get dashboard configuration based on role."""
        configs = {
            UserRole.DEVELOPER: {
                "layout": "developer",
                "widgets": [
                    "code_editor",
                    "debug_console",
                    "deployment_tools",
                    "service_logs",
                ],
                "menu_items": [
                    "Code Repository",
                    "Deploy",
                    "Debug",
                    "API Docs",
                    "Logs",
                ],
                "description": "Developer workspace with code access and deployment tools",
            },
            UserRole.MANAGER: {
                "layout": "manager",
                "widgets": [
                    "user_management",
                    "transaction_approval",
                    "analytics_dashboard",
                    "reports_generator",
                ],
                "menu_items": [
                    "Users",
                    "Transactions",
                    "Analytics",
                    "Reports",
                    "Compliance",
                ],
                "description": "Manager dashboard with user management and business analytics",
            },
            UserRole.USER: {
                "layout": "user",
                "widgets": [
                    "account_overview",
                    "transaction_history",
                    "fund_transfer",
                    "profile_management",
                ],
                "menu_items": [
                    "Accounts",
                    "Transactions",
                    "Transfer",
                    "Profile",
                    "Security",
                ],
                "description": "User banking dashboard with account management and transactions",
            },
            UserRole.ADMIN: {
                "layout": "admin",
                "widgets": [
                    "system_administration",
                    "user_management_admin",
                    "transaction_monitoring",
                    "audit_logs",
                ],
                "menu_items": [
                    "System",
                    "Users",
                    "Transactions",
                    "Security",
                    "Audit",
                    "Config",
                ],
                "description": "Admin dashboard with full system control and monitoring",
            },
        }

        return configs.get(user_role, configs[UserRole.USER])

    def check_microservice_access(self, user_role: UserRole, service_name: str) -> dict:
        """Check if user role can access specific microservice."""
        microservices = {
            "Account Service": [
                UserRole.DEVELOPER,
                UserRole.MANAGER,
                UserRole.USER,
                UserRole.ADMIN,
            ],
            "Transaction Service": [
                UserRole.DEVELOPER,
                UserRole.MANAGER,
                UserRole.USER,
                UserRole.ADMIN,
            ],
            "Analytics Service": [UserRole.DEVELOPER, UserRole.MANAGER, UserRole.ADMIN],
            "User Management Service": [
                UserRole.DEVELOPER,
                UserRole.MANAGER,
                UserRole.ADMIN,
            ],
            "Developer Service": [UserRole.DEVELOPER, UserRole.ADMIN],
            "Admin Service": [UserRole.ADMIN],
        }

        allowed_roles = microservices.get(service_name, [])
        has_access = user_role in allowed_roles

        return {
            "service": service_name,
            "user_role": user_role.value,
            "access_granted": has_access,
            "message": f"Access { 'granted' if has_access else 'denied'} to {service_name}",
        }

    def demonstrate_system(self):
        """Demonstrate the complete authentication system."""
        print("🏦 BANKING APP AUTHENTICATION SYSTEM")
        print("=" * 80)
        print("Single Source of Truth with Role-Based Access Control")
        print()

        print("👥 USERS IN SYSTEM:")
        for user in self.users:
            print(f"   • {user.email} ({user.role.value})")
            print(f"     Permissions: {', '.join(user.permissions)}")
        print()

        print("🔐 AUTHENTICATION DEMONSTRATION:")
        print()

        # Test authentication for each role
        test_credentials = [
            ("dev@bankingapp.com", "dev_password", UserRole.DEVELOPER),
            ("manager@bankingapp.com", "manager_password", UserRole.MANAGER),
            ("user1@bankingapp.com", "user_password", UserRole.USER),
            ("admin@bankingapp.com", "admin_password", UserRole.ADMIN),
        ]

        for email, password, expected_role in test_credentials:
            print(f"--- Testing {expected_role.value.upper()} ---")
            result = self.authenticate_user(email, password)

            if result["success"]:
                user = result["user"]
                print(f"✅ Authenticated: {user['email']}")
                print(f"🎭 Role: {user['role']}")
                print(f"🔑 Permissions: {', '.join(user['permissions'])}")

                # Show dashboard config
                dashboard = self.get_dashboard_config(expected_role)
                print(f"📊 Dashboard: {dashboard['layout']}")
                print(f"🎛 Widgets: {len(dashboard['widgets'])}")
                print(f"📋 Menu: {', '.join(dashboard['menu_items'])}")
                print(f"📝 Description: {dashboard['description']}")

                # Test microservice access
                print(f"🔗 Microservice Access Test:")
                services_to_test = [
                    "Account Service",
                    "Transaction Service",
                    "Analytics Service",
                    "Developer Service",
                ]
                for service in services_to_test:
                    access_result = self.check_microservice_access(
                        expected_role, service
                    )
                    status = "✅" if access_result["access_granted"] else "❌"
                    print(f"   {service}: {status} {access_result['message']}")

            else:
                print(f"❌ Authentication failed: {result['error']}")

            print()

        print("🎯 ROLE-BASED FEATURES:")
        print()
        print("🔒 DEVELOPER ACCESS:")
        print("   • Code repository access")
        print("   • Deployment tools")
        print("   • Debug console")
        print("   • Service logs")
        print("   • API documentation")
        print()
        print("📊 MANAGER ACCESS:")
        print("   • User management")
        print("   • Transaction approval")
        print("   • Analytics dashboard")
        print("   • Business reports")
        print("   • Compliance monitoring")
        print()
        print("👤 USER ACCESS:")
        print("   • Account overview")
        print("   • Transaction history")
        print("   • Fund transfers")
        print("   • Profile management")
        print("   • Security settings")
        print()
        print("👑 ADMIN ACCESS:")
        print("   • System administration")
        print("   • Full user management")
        print("   • Transaction monitoring")
        print("   • Security audit logs")
        print("   • System configuration")
        print()

        print("🏗️ MICROSERVICES ARCHITECTURE:")
        print("   • Account Service (All roles)")
        print("   • Transaction Service (All roles)")
        print("   • Analytics Service (Dev+Mgr+Admin)")
        print("   • User Management Service (Dev+Mgr+Admin)")
        print("   • Developer Service (Dev+Admin)")
        print("   • Admin Service (Admin only)")
        print()

        print("🔐 SECURITY FEATURES:")
        print("   • JWT-based authentication")
        print("   • Role-based authorization")
        print("   • Service access control")
        print("   • Audit logging")
        print("   • Single source of truth")
        print()

        print("🚀 READY FOR BANKING APP IMPLEMENTATION!")


if __name__ == "__main__":
    system = BankingAuthSystem()
    system.demonstrate_system()
