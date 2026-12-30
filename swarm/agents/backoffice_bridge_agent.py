#!/usr/bin/env python3
"""
🏢 Backoffice Bridge Agent - Self-Improving Swarm
Verbindung zum Admin-Panel und Backoffice für Service-Entwicklung
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid


class ServiceStatus(Enum):
    """Status eines Service-Requests"""
    PENDING = "pending"
    IN_REVIEW = "in_review"
    IN_DEVELOPMENT = "in_development"
    TESTING = "testing"
    DEPLOYED = "deployed"
    REJECTED = "rejected"
    ARCHIVED = "archived"


class ServicePriority(Enum):
    """Priorität eines Service-Requests"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ServiceType(Enum):
    """Typ eines Services"""
    FEATURE = "feature"
    BUGFIX = "bugfix"
    OPTIMIZATION = "optimization"
    INTEGRATION = "integration"
    CONTENT = "content"
    ANALYTICS = "analytics"


@dataclass
class ServiceRequest:
    """Ein Service-Request im Backoffice"""
    request_id: str
    user_id: str
    title: str
    description: str
    service_type: ServiceType
    priority: ServicePriority
    status: ServiceStatus
    created_at: datetime
    updated_at: datetime
    attachments: List[Dict] = field(default_factory=list)
    comments: List[Dict] = field(default_factory=list)
    estimated_hours: Optional[int] = None
    assigned_to: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "request_id": self.request_id,
            "user_id": self.user_id,
            "title": self.title,
            "description": self.description,
            "service_type": self.service_type.value,
            "priority": self.priority.value,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "attachments": self.attachments,
            "comments": self.comments,
            "estimated_hours": self.estimated_hours,
            "assigned_to": self.assigned_to,
            "tags": self.tags
        }


@dataclass
class BackofficeUser:
    """Nutzer mit Backoffice-Zugang"""
    user_id: str
    access_level: str  # "viewer", "contributor", "developer", "admin"
    permissions: List[str] = field(default_factory=list)
    assigned_tickets: List[str] = field(default_factory=list)
    created_services: List[str] = field(default_factory=list)
    last_login: Optional[datetime] = None


class BackofficeBridgeAgent:
    """
    🏢 Backoffice Bridge Agent
    
    Verantwortlich für:
    - Service-Request Erstellung und Tracking
    - Backoffice-Kommunikation
    - Ticket Management
    - Nutzer-Feedback Integration
    - Service-Status Updates
    - Quick-Links und Reminder
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.requests_path = self.workspace_path / ".knowledge" / "backoffice_requests.json"
        self.users_path = self.workspace_path / ".knowledge" / "backoffice_users.json"
        
        self.requests: Dict[str, ServiceRequest] = {}
        self.users: Dict[str, BackofficeUser] = {}
        
        self._load_data()
    
    def _load_data(self):
        """Lade Backoffice-Daten"""
        if self.requests_path.exists():
            try:
                with open(self.requests_path, 'r') as f:
                    data = json.load(f)
                    for req_id, req_data in data.items():
                        self.requests[req_id] = ServiceRequest(
                            request_id=req_data["request_id"],
                            user_id=req_data["user_id"],
                            title=req_data["title"],
                            description=req_data["description"],
                            service_type=ServiceType(req_data["service_type"]),
                            priority=ServicePriority(req_data["priority"]),
                            status=ServiceStatus(req_data["status"]),
                            created_at=datetime.fromisoformat(req_data["created_at"]),
                            updated_at=datetime.fromisoformat(req_data["updated_at"]),
                            attachments=req_data.get("attachments", []),
                            comments=req_data.get("comments", []),
                            estimated_hours=req_data.get("estimated_hours"),
                            assigned_to=req_data.get("assigned_to"),
                            tags=req_data.get("tags", [])
                        )
            except Exception as e:
                print(f"⚠️ Could not load backoffice requests: {e}")
        
        if self.users_path.exists():
            try:
                with open(self.users_path, 'r') as f:
                    data = json.load(f)
                    for user_id, user_data in data.items():
                        self.users[user_id] = BackofficeUser(
                            user_id=user_id,
                            access_level=user_data["access_level"],
                            permissions=user_data.get("permissions", []),
                            assigned_tickets=user_data.get("assigned_tickets", []),
                            created_services=user_data.get("created_services", []),
                            last_login=datetime.fromisoformat(user_data["last_login"]) if user_data.get("last_login") else None
                        )
            except Exception as e:
                print(f"⚠️ Could not load backoffice users: {e}")
    
    def _save_data(self):
        """Speichere Backoffice-Daten"""
        try:
            self.requests_path.parent.mkdir(parents=True, exist_ok=True)
            requests_data = {rid: req.to_dict() for rid, req in self.requests.items()}
            with open(self.requests_path, 'w') as f:
                json.dump(requests_data, f, indent=2)
            
            users_data = {
                uid: {
                    "access_level": user.access_level,
                    "permissions": user.permissions,
                    "assigned_tickets": user.assigned_tickets,
                    "created_services": user.created_services,
                    "last_login": user.last_login.isoformat() if user.last_login else None
                }
                for uid, user in self.users.items()
            }
            with open(self.users_path, 'w') as f:
                json.dump(users_data, f, indent=2)
        except Exception as e:
            print(f"⚠️ Could not save backoffice data: {e}")
    
    def _generate_request_id(self) -> str:
        """Generiere eindeutige Request ID"""
        return f"SR-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
    
    async def create_service_request(
        self,
        user_id: str,
        title: str,
        description: str,
        service_type: ServiceType = ServiceType.FEATURE,
        priority: ServicePriority = ServicePriority.MEDIUM,
        attachments: Optional[List[Dict]] = None,
        tags: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Erstelle einen neuen Service-Request im Backoffice
        """
        request_id = self._generate_request_id()
        now = datetime.now()
        
        request = ServiceRequest(
            request_id=request_id,
            user_id=user_id,
            title=title,
            description=description,
            service_type=service_type,
            priority=priority,
            status=ServiceStatus.PENDING,
            created_at=now,
            updated_at=now,
            attachments=attachments or [],
            tags=tags or []
        )
        
        self.requests[request_id] = request
        
        # Track in user profile
        if user_id in self.users:
            self.users[user_id].created_services.append(request_id)
        
        self._save_data()
        
        return {
            "success": True,
            "request_id": request_id,
            "title": title,
            "status": request.status.value,
            "created_at": request.created_at.isoformat(),
            "message": f"✅ Service Request #{request_id} erstellt!",
            "tracking_url": f"/track/{request_id}"
        }
    
    async def get_request_status(self, request_id: str) -> Dict[str, Any]:
        """
        Hole Status eines Service-Requests
        """
        if request_id not in self.requests:
            return {
                "success": False,
                "error": f"Request #{request_id} nicht gefunden"
            }
        
        request = self.requests[request_id]
        
        # Status-Emoji mapping
        status_emojis = {
            ServiceStatus.PENDING: "⏳",
            ServiceStatus.IN_REVIEW: "👀",
            ServiceStatus.IN_DEVELOPMENT: "🛠️",
            ServiceStatus.TESTING: "🧪",
            ServiceStatus.DEPLOYED: "🚀",
            ServiceStatus.REJECTED: "❌",
            ServiceStatus.ARCHIVED: "📦"
        }
        
        # Priority-Emoji mapping
        priority_emojis = {
            ServicePriority.LOW: "🟢",
            ServicePriority.MEDIUM: "🟡",
            ServicePriority.HIGH: "🟠",
            ServicePriority.CRITICAL: "🔴"
        }
        
        return {
            "success": True,
            "request_id": request_id,
            "title": request.title,
            "status": request.status.value,
            "status_emoji": status_emojis.get(request.status, "❓"),
            "priority": request.priority.value,
            "priority_emoji": priority_emojis.get(request.priority, "⚪"),
            "service_type": request.service_type.value,
            "created_at": request.created_at.isoformat(),
            "updated_at": request.updated_at.isoformat(),
            "estimated_hours": request.estimated_hours,
            "assigned_to": request.assigned_to,
            "tags": request.tags,
            "comment_count": len(request.comments)
        }
    
    async def get_user_requests(self, user_id: str, status_filter: Optional[ServiceStatus] = None) -> List[Dict]:
        """
        Hole alle Requests eines Nutzers
        """
        user_requests = [
            req for req in self.requests.values()
            if req.user_id == user_id
        ]
        
        if status_filter:
            user_requests = [req for req in user_requests if req.status == status_filter]
        
        return [
            {
                "request_id": req.request_id,
                "title": req.title,
                "status": req.status.value,
                "priority": req.priority.value,
                "created_at": req.created_at.isoformat(),
                "updated_at": req.updated_at.isoformat()
            }
            for req in sorted(user_requests, key=lambda x: x.created_at, reverse=True)
        ]
    
    async def add_comment(
        self,
        request_id: str,
        user_id: str,
        comment: str,
        is_internal: bool = False
    ) -> Dict[str, Any]:
        """
        Füge einen Kommentar zu einem Request hinzu
        """
        if request_id not in self.requests:
            return {
                "success": False,
                "error": f"Request #{request_id} nicht gefunden"
            }
        
        request = self.requests[request_id]
        
        comment_data = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "text": comment,
            "timestamp": datetime.now().isoformat(),
            "is_internal": is_internal
        }
        
        request.comments.append(comment_data)
        request.updated_at = datetime.now()
        
        self._save_data()
        
        return {
            "success": True,
            "comment_id": comment_data["id"],
            "message": "💬 Kommentar hinzugefügt"
        }
    
    async def grant_backoffice_access(
        self,
        user_id: str,
        access_level: str,
        permissions: List[str]
    ) -> Dict[str, Any]:
        """
        Gewähre einem Nutzer Backoffice-Zugang
        """
        self.users[user_id] = BackofficeUser(
            user_id=user_id,
            access_level=access_level,
            permissions=permissions,
            last_login=datetime.now()
        )
        
        self._save_data()
        
        # Access level benefits
        benefits = {
            "viewer": ["Service-Status einsehen", "Eigene Requests tracken"],
            "contributor": ["+ Kommentare hinzufügen", "+ Dateien anhängen"],
            "developer": ["+ Requests bearbeiten", "+ Prioritäten setzen", "+ Tests durchführen"],
            "admin": ["+ Alle Berechtigungen", "+ Nutzer verwalten", "+ System-Config"]
        }
        
        return {
            "success": True,
            "user_id": user_id,
            "access_level": access_level,
            "permissions": permissions,
            "benefits": benefits.get(access_level, []),
            "message": f"🔑 Backoffice-Zugang ({access_level}) gewährt!"
        }
    
    async def check_backoffice_access(self, user_id: str) -> Dict[str, Any]:
        """
        Prüfe Backoffice-Zugang eines Nutzers
        """
        if user_id not in self.users:
            return {
                "has_access": False,
                "access_level": None,
                "message": "❌ Kein Backoffice-Zugang"
            }
        
        user = self.users[user_id]
        user.last_login = datetime.now()
        self._save_data()
        
        return {
            "has_access": True,
            "access_level": user.access_level,
            "permissions": user.permissions,
            "assigned_tickets": len(user.assigned_tickets),
            "created_services": len(user.created_services),
            "message": f"✅ Backoffice-Zugang als {user.access_level}"
        }
    
    async def get_quick_links(self, user_id: str) -> Dict[str, List[Dict]]:
        """
        Generiere Quick-Links für einen Nutzer
        """
        links = {
            "tools": [
                {"name": "Dashboard", "url": "/dashboard", "emoji": "📊"},
                {"name": "Swarm Status", "url": "/swarm/status", "emoji": "🐝"},
                {"name": "Knowledge Base", "url": "/knowledge", "emoji": "🧠"},
            ],
            "affiliates": [
                {"name": "Premium Tools", "url": "/affiliates/tools", "emoji": "⚡"},
                {"name": "Partner Network", "url": "/affiliates/partners", "emoji": "🤝"},
            ],
            "community": [
                {"name": "Support Chat", "url": "/community/support", "emoji": "💬"},
                {"name": "Knowledge Share", "url": "/community/share", "emoji": "📚"},
                {"name": "Events", "url": "/community/events", "emoji": "🎉"},
            ]
        }
        
        # Add user-specific links
        user_requests = await self.get_user_requests(user_id)
        if user_requests:
            links["my_requests"] = [
                {"name": f"Request #{req['request_id']}", "url": f"/track/{req['request_id']}", "emoji": "📋"}
                for req in user_requests[:3]  # Top 3
            ]
        
        return links
    
    async def create_reminder(
        self,
        user_id: str,
        title: str,
        reminder_time: datetime,
        related_request_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Erstelle eine Terminerinnerung
        """
        reminder_id = str(uuid.uuid4())
        
        reminder_data = {
            "id": reminder_id,
            "user_id": user_id,
            "title": title,
            "reminder_time": reminder_time.isoformat(),
            "related_request_id": related_request_id,
            "created_at": datetime.now().isoformat(),
            "sent": False
        }
        
        # Save to reminders file
        reminders_path = self.workspace_path / ".knowledge" / "reminders.json"
        reminders = []
        if reminders_path.exists():
            with open(reminders_path, 'r') as f:
                reminders = json.load(f)
        
        reminders.append(reminder_data)
        
        reminders_path.parent.mkdir(parents=True, exist_ok=True)
        with open(reminders_path, 'w') as f:
            json.dump(reminders, f, indent=2)
        
        return {
            "success": True,
            "reminder_id": reminder_id,
            "title": title,
            "time": reminder_time.isoformat(),
            "message": f"⏰ Erinnerung erstellt: {title}"
        }
    
    async def get_dashboard_summary(self) -> Dict[str, Any]:
        """
        Hole Dashboard-Summary für Backoffice
        """
        total_requests = len(self.requests)
        status_counts = {}
        for req in self.requests.values():
            status = req.status.value
            status_counts[status] = status_counts.get(status, 0) + 1
        
        # Recent activity (last 24h)
        recent_requests = [
            req for req in self.requests.values()
            if (datetime.now() - req.created_at).days < 1
        ]
        
        return {
            "total_requests": total_requests,
            "status_breakdown": status_counts,
            "recent_requests_24h": len(recent_requests),
            "active_users": len(self.users),
            "critical_pending": len([
                req for req in self.requests.values()
                if req.priority == ServicePriority.CRITICAL and req.status == ServiceStatus.PENDING
            ])
        }


# Convenience function
def get_backoffice_agent(workspace_path: Optional[Path] = None) -> BackofficeBridgeAgent:
    """Factory function to get backoffice agent instance"""
    return BackofficeBridgeAgent(workspace_path)


async def test_backoffice_agent():
    """Test the backoffice agent"""
    agent = BackofficeBridgeAgent()
    
    user_id = "test_user_123"
    
    print("\n🏢 Testing Backoffice Bridge Agent\n")
    
    # Grant access
    access = await agent.grant_backoffice_access(
        user_id=user_id,
        access_level="contributor",
        permissions=["create_request", "view_status", "add_comment"]
    )
    print(f"✅ {access['message']}")
    print(f"   Benefits: {', '.join(access['benefits'])}")
    
    # Create service request
    request = await agent.create_service_request(
        user_id=user_id,
        title="Neues Feature: Analytics Dashboard",
        description="Wir brauchen ein besseres Analytics Dashboard mit Echtzeit-Daten.",
        service_type=ServiceType.FEATURE,
        priority=ServicePriority.HIGH,
        tags=["analytics", "dashboard", "priority"]
    )
    print(f"\n📝 {request['message']}")
    
    # Check status
    status = await agent.get_request_status(request['request_id'])
    print(f"\n📊 Request Status:")
    print(f"   Title: {status['title']}")
    print(f"   Status: {status['status_emoji']} {status['status']}")
    print(f"   Priority: {status['priority_emoji']} {status['priority']}")
    
    # Quick links
    links = await agent.get_quick_links(user_id)
    print(f"\n🔗 Quick Links:")
    for category, items in links.items():
        print(f"   {category.upper()}:")
        for item in items[:2]:  # Show first 2
            print(f"      {item['emoji']} {item['name']}")
    
    # Dashboard summary
    summary = await agent.get_dashboard_summary()
    print(f"\n📈 Dashboard Summary:")
    print(f"   Total Requests: {summary['total_requests']}")
    print(f"   Active Users: {summary['active_users']}")
    print(f"   24h Activity: {summary['recent_requests_24h']} new")


if __name__ == "__main__":
    asyncio.run(test_backoffice_agent())
