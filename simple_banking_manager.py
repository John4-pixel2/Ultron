#!/usr/bin/env python3
"""
Simple Manager-Controlled Banking App.

Back to basics: Manager controls everything, users get AI chatbot access only when manager allows.
"""

import json
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path


class UserRole(Enum):
    MANAGER = "manager"
    USER = "user"


@dataclass
class User:
    id: str
    email: str
    role: UserRole
    ai_chatbot_enabled: bool = False
    created_at: str = None
    last_login: str = None


class SimpleBankingManager:
    """
    Simple manager-controlled system.

    Manager has full control, users get AI chatbot access when manager enables it.
    """

    def __init__(self):
        self.users = []
        self.manager_controls = {
            "ai_chatbot_global": True,  # Manager can turn on/off globally
            "user_access": {},  # Per-user control
            "system_logs": [],
        }
        self._create_initial_users()

    def _create_initial_users(self):
        """Create manager and sample users."""
        # Manager (you)
        self.users.append(
            User(
                id="manager_001",
                email="manager@bankingapp.com",
                role=UserRole.MANAGER,
                ai_chatbot_enabled=True,
                created_at=datetime.now().isoformat(),
            )
        )

        # Sample users
        for i in range(3):
            self.users.append(
                User(
                    id=f"user_{i+1:03d}",
                    email=f"user{i+1}@bankingapp.com",
                    role=UserRole.USER,
                    ai_chatbot_enabled=False,  # Default: no access
                    created_at=datetime.now().isoformat(),
                )
            )

    def authenticate_user(self, email: str, password: str) -> dict:
        """Simple authentication."""
        user = None
        for u in self.users:
            if u.email == email:
                user = u
                break

        if not user:
            return {"success": False, "error": "User not found"}

        # Update last login
        user.last_login = datetime.now().isoformat()

        return {
            "success": True,
            "user": {
                "id": user.id,
                "email": user.email,
                "role": user.role.value,
                "ai_chatbot_enabled": user.ai_chatbot_enabled,
            },
        }

    def manager_toggle_ai_access(
        self, user_id: str, enable: bool, manager_email: str
    ) -> dict:
        """Manager can enable/disable AI chatbot for specific user."""
        # Verify it's the manager
        if not manager_email == "manager@bankingapp.com":
            return {"success": False, "error": "Only manager can control AI access"}

        # Find user
        user = None
        for u in self.users:
            if u.id == user_id:
                user = u
                break

        if not user:
            return {"success": False, "error": "User not found"}

        # Update AI access
        old_status = user.ai_chatbot_enabled
        user.ai_chatbot_enabled = enable

        # Log the change
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "manager": manager_email,
            "user_id": user_id,
            "action": f"AI chatbot {'enabled' if enable else 'disabled'}",
            "old_status": old_status,
            "new_status": enable,
        }
        self.manager_controls["system_logs"].append(log_entry)

        return {
            "success": True,
            "user_id": user_id,
            "user_email": user.email,
            "ai_chatbot_enabled": enable,
            "action": f"AI chatbot {'enabled' if enable else 'disabled'}",
            "timestamp": log_entry["timestamp"],
        }

    def manager_toggle_global_ai(self, enable: bool, manager_email: str) -> dict:
        """Manager can turn AI chatbot on/off for everyone."""
        if not manager_email == "manager@bankingapp.com":
            return {"success": False, "error": "Only manager can control AI access"}

        old_status = self.manager_controls["ai_chatbot_global"]
        self.manager_controls["ai_chatbot_global"] = enable

        # Update all users
        for user in self.users:
            if user.role == UserRole.USER:
                user.ai_chatbot_enabled = enable

        # Log the change
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "manager": manager_email,
            "action": f"Global AI chatbot {'enabled' if enable else 'disabled'}",
            "old_status": old_status,
            "new_status": enable,
        }
        self.manager_controls["system_logs"].append(log_entry)

        return {
            "success": True,
            "action": f"Global AI chatbot {'enabled' if enable else 'disabled'}",
            "affected_users": len([u for u in self.users if u.role == UserRole.USER]),
            "timestamp": log_entry["timestamp"],
        }

    def get_user_ai_status(self, user_id: str) -> dict:
        """Check if user has AI chatbot access."""
        user = None
        for u in self.users:
            if u.id == user_id:
                user = u
                break

        if not user:
            return {"success": False, "error": "User not found"}

        # Check global setting
        global_enabled = self.manager_controls["ai_chatbot_global"]
        user_enabled = user.ai_chatbot_enabled

        return {
            "success": True,
            "user_id": user_id,
            "user_email": user.email,
            "ai_chatbot_enabled": global_enabled and user_enabled,
            "global_setting": global_enabled,
            "user_setting": user_enabled,
        }

    def get_manager_dashboard(self) -> dict:
        """Get manager control dashboard data."""
        users_data = []
        for user in self.users:
            if user.role == UserRole.USER:
                users_data.append(
                    {
                        "id": user.id,
                        "email": user.email,
                        "ai_chatbot_enabled": user.ai_chatbot_enabled,
                        "last_login": user.last_login,
                        "created_at": user.created_at,
                    }
                )

        return {
            "manager_email": "manager@bankingapp.com",
            "global_ai_enabled": self.manager_controls["ai_chatbot_global"],
            "total_users": len(users_data),
            "users_with_ai": len([u for u in users_data if u["ai_chatbot_enabled"]]),
            "users": users_data,
            "recent_logs": self.manager_controls["system_logs"][-10:],  # Last 10 logs
            "system_status": "active",
        }

    def get_user_dashboard(self, user_id: str) -> dict:
        """Get user dashboard data."""
        user = None
        for u in self.users:
            if u.id == user_id:
                user = u
                break

        if not user:
            return {"success": False, "error": "User not found"}

        ai_status = self.get_user_ai_status(user_id)

        return {
            "success": True,
            "user": {
                "id": user.id,
                "email": user.email,
                "role": user.role.value,
                "last_login": user.last_login,
            },
            "ai_chatbot": {
                "enabled": ai_status["ai_chatbot_enabled"],
                "message": (
                    "AI chatbot is available"
                    if ai_status["ai_chatbot_enabled"]
                    else "AI chatbot access is disabled by manager"
                ),
            },
            "banking_features": [
                "Account Overview",
                "Transaction History",
                "Fund Transfer",
                "Profile Management",
            ],
        }

    def demonstrate_simple_system(self):
        """Demonstrate the simple manager-controlled system."""
        print("🏦 SIMPLE MANAGER-CONTROLLED BANKING APP")
        print("=" * 80)
        print("Back to basics: Manager controls everything")
        print()

        print("👥 USERS IN SYSTEM:")
        for user in self.users:
            status = "👑" if user.role == UserRole.MANAGER else "👤"
            ai_status = "🤖" if user.ai_chatbot_enabled else "🚫"
            print(f"   {status} {user.email} {ai_status}")
        print()

        print("🎛️ MANAGER CONTROLS:")
        print(
            f"   Global AI Chatbot: {'🟢 ON' if self.manager_controls['ai_chatbot_global'] else '🔴 OFF'}"
        )
        print()

        # Demonstrate manager enabling AI for a user
        print("🔧 MANAGER ACTIONS:")
        print("1. Enable AI chatbot for user1@bankingapp.com")
        result1 = self.manager_toggle_ai_access(
            "user_001", True, "manager@bankingapp.com"
        )
        print(f"   ✅ {result1['action']} for {result1['user_email']}")

        print("2. Enable AI chatbot for user2@bankingapp.com")
        result2 = self.manager_toggle_ai_access(
            "user_002", True, "manager@bankingapp.com"
        )
        print(f"   ✅ {result2['action']} for {result2['user_email']}")

        print("3. Disable AI chatbot globally")
        result3 = self.manager_toggle_global_ai(False, "manager@bankingapp.com")
        print(f"   ✅ {result3['action']} (affected {result3['affected_users']} users)")
        print()

        # Show current status
        print("📊 CURRENT STATUS:")
        print("User AI Access:")
        for user in self.users:
            if user.role == UserRole.USER:
                ai_status = self.get_user_ai_status(user.id)
                status = "🤖" if ai_status["ai_chatbot_enabled"] else "🚫"
                print(f"   {user.email}: {status}")
        print()

        # Show manager dashboard
        print("🎛️ MANAGER DASHBOARD:")
        dashboard = self.get_manager_dashboard()
        print(f"   Total Users: {dashboard['total_users']}")
        print(f"   Users with AI: {dashboard['users_with_ai']}")
        print(f"   Global AI: {'🟢' if dashboard['global_ai_enabled'] else '🔴'}")
        print()

        print("📋 RECENT MANAGER ACTIONS:")
        for log in dashboard["recent_logs"]:
            print(f"   {log['timestamp']}: {log['action']}")
        print()

        print("🎯 SIMPLE ONBOARDING:")
        print("1. User registers → Manager reviews")
        print("2. Manager enables AI access → User gets chatbot")
        print("3. Manager can disable anytime → User loses access")
        print("4. Manager controls everything → Clear accountability")
        print()

        print("🚀 READY FOR INTEGRATION WITH http://localhost:8505/ai_agents")


# Simple HTML Templates
def get_manager_dashboard_html():
    """Simple HTML template for manager dashboard."""
    return """
<!DOCTYPE html>
<html>
<head>
    <title>Banking App - Manager Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .header { background: #2c3e50; color: white; padding: 20px; border-radius: 5px; }
        .control-panel { background: #ecf0f1; padding: 20px; margin: 20px 0; border-radius: 5px; }
        .user-list { background: white; padding: 20px; border: 1px solid #ddd; border-radius: 5px; }
        .user-item { display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid #eee; }
        .toggle-btn { padding: 8px 16px; border: none; border-radius: 3px; cursor: pointer; }
        .enable { background: #27ae60; color: white; }
        .disable { background: #e74c3c; color: white; }
        .status { padding: 4px 8px; border-radius: 3px; font-size: 12px; }
        .ai-on { background: #27ae60; color: white; }
        .ai-off { background: #e74c3c; color: white; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🏦 Banking App - Manager Dashboard</h1>
        <p>Control AI chatbot access for all users</p>
    </div>

    <div class="control-panel">
        <h2>🎛️ Global Controls</h2>
        <button class="toggle-btn enable" onclick="toggleGlobalAI(true)">Enable AI Chatbot Globally</button>
        <button class="toggle-btn disable" onclick="toggleGlobalAI(false)">Disable AI Chatbot Globally</button>
    </div>

    <div class="user-list">
        <h2>👥 User Management</h2>
        <div id="userList">
            <!-- Users will be loaded here -->
        </div>
    </div>

    <script>
        // Simple JavaScript for manager controls
        function toggleGlobalAI(enable) {
            fetch('/api/manager/toggle-global-ai', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({enable: enable})
            }).then(response => response.json())
            .then(data => {
                alert(data.message);
                loadUsers();
            });
        }

        function toggleUserAI(userId, enable) {
            fetch('/api/manager/toggle-user-ai', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({user_id: userId, enable: enable})
            }).then(response => response.json())
            .then(data => {
                alert(data.message);
                loadUsers();
            });
        }

        function loadUsers() {
            fetch('/api/manager/users')
            .then(response => response.json())
            .then(data => {
                const userList = document.getElementById('userList');
                userList.innerHTML = '';

                data.users.forEach(user => {
                    const userDiv = document.createElement('div');
                    userDiv.className = 'user-item';

                    const statusClass = user.ai_chatbot_enabled ? 'ai-on' : 'ai-off';
                    const statusText = user.ai_chatbot_enabled ? '🤖 AI ON' : '🚫 AI OFF';

                    userDiv.innerHTML = `
                        <span>${user.email}</span>
                        <span class="status ${statusClass}">${statusText}</span>
                        <button class="toggle-btn ${user.ai_chatbot_enabled ? 'disable' : 'enable'}"
                                onclick="toggleUserAI('${user.id}', ${!user.ai_chatbot_enabled})">
                            ${user.ai_chatbot_enabled ? 'Disable' : 'Enable'} AI
                        </button>
                    `;

                    userList.appendChild(userDiv);
                });
            });
        }

        // Load users on page load
        loadUsers();
    </script>
</body>
</html>
    """


def get_user_dashboard_html():
    """Simple HTML template for user dashboard."""
    return """
<!DOCTYPE html>
<html>
<head>
    <title>Banking App - User Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .header { background: #3498db; color: white; padding: 20px; border-radius: 5px; }
        .ai-status { background: #f39c12; color: white; padding: 15px; margin: 20px 0; border-radius: 5px; text-align: center; }
        .ai-available { background: #27ae60; }
        .ai-unavailable { background: #e74c3c; }
        .features { background: #ecf0f1; padding: 20px; border-radius: 5px; }
        .feature { background: white; padding: 15px; margin: 10px 0; border-radius: 5px; border-left: 4px solid #3498db; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🏦 Banking App</h1>
        <p>Welcome to your banking dashboard</p>
    </div>

    <div id="aiStatus" class="ai-status">
        <h2>🤖 AI Chatbot Status</h2>
        <p id="aiStatusText">Loading...</p>
    </div>

    <div class="features">
        <h2>🏦 Banking Features</h2>
        <div class="feature">
            <h3>💳 Account Overview</h3>
            <p>View your account balance and details</p>
        </div>
        <div class="feature">
            <h3>📊 Transaction History</h3>
            <p>View your transaction history</p>
        </div>
        <div class="feature">
            <h3>💸 Fund Transfer</h3>
            <p>Transfer funds to other accounts</p>
        </div>
        <div class="feature">
            <h3>👤 Profile Management</h3>
            <p>Update your personal information</p>
        </div>
    </div>

    <script>
        // Check AI chatbot status
        fetch('/api/user/ai-status')
        .then(response => response.json())
        .then(data => {
            const statusDiv = document.getElementById('aiStatus');
            const statusText = document.getElementById('aiStatusText');

            if (data.ai_chatbot_enabled) {
                statusDiv.className = 'ai-status ai-available';
                statusText.innerHTML = '🤖 AI Chatbot is Available - <a href="/ai_agents">Start Chatting</a>';
            } else {
                statusDiv.className = 'ai-status ai-unavailable';
                statusText.innerHTML = '🚫 AI Chatbot is Disabled - Contact your manager for access';
            }
        });
    </script>
</body>
</html>
    """


if __name__ == "__main__":
    system = SimpleBankingManager()
    system.demonstrate_simple_system()

    print("\n📄 HTML TEMPLATES READY:")
    print("   • Manager Dashboard: Simple controls for AI access")
    print("   • User Dashboard: Clear AI status indication")
    print("   • Integration Ready: Works with localhost:8505/ai_agents")
