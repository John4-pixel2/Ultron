"""
Master Sommelier - Modular App Core (Open Source)
MIT License - Community contributions welcome
"""

from enum import Enum
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import asyncio
import uuid
from datetime import datetime

class AppType(Enum):
    NOTE_TAKER = "note_taker"
    TASK_MANAGER = "task_manager"
    CHAT_BOT = "chat_bot"
    DASHBOARD = "dashboard"
    API_SERVICE = "api_service"
    CUSTOM = "custom"

@dataclass
class AppConfig:
    app_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    app_type: AppType = AppType.CUSTOM
    name: str = "Untitled App"
    description: str = ""
    version: str = "1.0.0"
    author: str = "Community"
    created_at: datetime = field(default_factory=datetime.now)
    enable_auth: bool = True
    enable_storage: bool = True
    enable_api: bool = True
    enable_ui: bool = True
    theme: str = "dark"
    language: str = "en"
    responsive: bool = True
    api_version: str = "v1"
    rate_limiting: bool = True
    caching: bool = True
    database_type: str = "sqlite"
    enable_cache: bool = True
    enable_backup: bool = True

class UserAuthentication:
    def __init__(self):
        self.users = {}
        self.sessions = {}

    async def register_user(self, username: str, password: str, email: str) -> Dict[str, Any]:
        if username in self.users:
            return {"success": False, "error": "Username already exists"}
        user_id = str(uuid.uuid4())
        self.users[username] = {
            "id": user_id,
            "username": username,
            "password": password,
            "email": email,
            "created_at": datetime.now().isoformat(),
            "role": "user"
        }
        return {"success": True, "user_id": user_id, "message": "User registered"}

    async def login(self, username: str, password: str) -> Dict[str, Any]:
        if username not in self.users:
            return {"success": False, "error": "User not found"}
        if self.users[username]["password"] != password:
            return {"success": False, "error": "Invalid password"}
        session_token = str(uuid.uuid4())
        self.sessions[session_token] = {
            "user_id": self.users[username]["id"],
            "username": username,
            "created_at": datetime.now().isoformat()
        }
        return {"success": True, "session_token": session_token, "user": self.users[username]}

    async def validate_session(self, token: str) -> bool:
        return token in self.sessions

class DataStorage:
    def __init__(self, db_type: str = "sqlite"):
        self.db_type = db_type
        self.data = {}
        self.metadata = {}

    async def store(self, key: str, value: Any, metadata: Optional[Dict] = None) -> bool:
        self.data[key] = value
        if metadata:
            self.metadata[key] = metadata
        return True

    async def retrieve(self, key: str) -> Optional[Any]:
        return self.data.get(key)

    async def delete(self, key: str) -> bool:
        if key in self.data:
            del self.data[key]
            if key in self.metadata:
                del self.metadata[key]
            return True
        return False

    async def list_all(self) -> List[str]:
        return list(self.data.keys())

class APIHandler:
    def __init__(self):
        self.routes = {}
        self.middleware = []

    def add_route(self, path: str, method: str, handler: callable):
        if path not in self.routes:
            self.routes[path] = {}
        self.routes[path][method] = handler

    async def handle_request(self, path: str, method: str, data: Dict = None) -> Dict[str, Any]:
        if path not in self.routes or method not in self.routes[path]:
            return {"error": "Route not found", "status": 404}
        handler = self.routes[path][method]
        try:
            result = await handler(data or {})
            return {"success": True, "data": result, "status": 200}
        except Exception as e:
            return {"error": str(e), "status": 500}

class ModularAppCore:
    def __init__(self, config: Optional[AppConfig] = None):
        self.config = config or AppConfig()
        self.app_id = self.config.app_id
        self.auth = UserAuthentication()
        self.storage = DataStorage(self.config.database_type)
        self.api = APIHandler()
        self.apps = {}

    async def create_app(self, app_type: AppType, name: str, custom_config: Optional[Dict] = None) -> Dict[str, Any]:
        app_config = AppConfig(app_type=app_type, name=name, **(custom_config or {}))
        app = ModularAppCore(app_config)
        self.apps[app.app_id] = app
        return {"success": True, "app_id": app.app_id, "name": name, "type": app_type.value}

    async def register_default_routes(self):
        self.api.add_route("/health", "GET", self._health_check)
        if self.config.enable_auth:
            self.api.add_route("/auth/register", "POST", self._register_user)
            self.api.add_route("/auth/login", "POST", self._login_user)
            self.api.add_route("/auth/validate", "GET", self._validate_session)
        if self.config.enable_storage:
            self.api.add_route("/data/store", "POST", self._store_data)
            self.api.add_route("/data/retrieve", "GET", self._retrieve_data)
            self.api.add_route("/data/delete", "DELETE", self._delete_data)
            self.api.add_route("/data/list", "GET", self._list_data)

    async def _health_check(self, data: Dict) -> Dict[str, Any]:
        return {"status": "healthy", "app_id": self.app_id, "timestamp": datetime.now().isoformat()}

    async def _register_user(self, data: Dict) -> Dict[str, Any]:
        return await self.auth.register_user(data.get("username", ""), data.get("password", ""), data.get("email", ""))

    async def _login_user(self, data: Dict) -> Dict[str, Any]:
        return await self.auth.login(data.get("username", ""), data.get("password", ""))

    async def _validate_session(self, data: Dict) -> Dict[str, Any]:
        return {"valid": await self.auth.validate_session(data.get("token", ""))}

    async def _store_data(self, data: Dict) -> Dict[str, Any]:
        success = await self.storage.store(data.get("key"), data.get("value"), data.get("metadata"))
        return {"success": success, "key": data.get("key")}

    async def _retrieve_data(self, data: Dict) -> Dict[str, Any]:
        return {"key": data.get("key"), "value": await self.storage.retrieve(data.get("key"))}

    async def _delete_data(self, data: Dict) -> Dict[str, Any]:
        return {"success": await self.storage.delete(data.get("key")), "key": data.get("key")}

    async def _list_data(self, data: Dict) -> Dict[str, Any]:
        keys = await self.storage.list_all()
        return {"keys": keys, "count": len(keys)}

    def get_app_info(self) -> Dict[str, Any]:
        return {
            "app_id": self.app_id,
            "name": self.config.name,
            "type": self.config.app_type.value,
            "version": self.config.version,
            "created_at": self.config.created_at.isoformat(),
            "features": {
                "auth": self.config.enable_auth,
                "storage": self.config.enable_storage,
                "api": self.config.enable_api,
                "ui": self.config.enable_ui
            }
        }

async def demo():
    print("=" * 60)
    print("ModularAppCore Demo (Open Source)")
    print("=" * 60)
    core = ModularAppCore(AppConfig(name="Demo App", app_type=AppType.CUSTOM))
    await core.register_default_routes()
    health = await core.api.handle_request("/health", "GET")
    print(f"Health Check: {health}")
    reg = await core.api.handle_request("/auth/register", "POST", {"username": "demo", "password": "demo", "email": "demo@example.com"})
    print(f"Register: {reg}")
    login = await core.api.handle_request("/auth/login", "POST", {"username": "demo", "password": "demo"})
    print(f"Login: {login}")
    store = await core.api.handle_request("/data/store", "POST", {"key": "test", "value": {"msg": "Hello"}, "metadata": {"cat": "demo"}})
    print(f"Store: {store}")
    retrieve = await core.api.handle_request("/data/retrieve", "GET", {"key": "test"})
    print(f"Retrieve: {retrieve}")
    print(f"App Info: {core.get_app_info()}")

if __name__ == "__main__":
    asyncio.run(demo())
