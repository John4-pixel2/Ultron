"""
🚀 Multica Swarm Adapter
Verbindet Enhanced Swarm Command System mit Multica Workspace Management
"""

import asyncio
import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.commands.enhanced_swarm_command import EnhancedSwarmCommand
from multica_integration_config import MulticaIntegration

logger = logging.getLogger(__name__)

class MulticaSwarmAdapter:
    """
    Adapter für nahtlose Integration zwischen Swarm System und Multica
    """
    
    def __init__(self):
        self.swarm_command = EnhancedSwarmCommand()
        self.multica_config = MulticaIntegration()
        
        # Multica-spezifische Konfiguration
        self.active_issues = {}
        self.agent_assignments = {}
        self.workspace_context = self.multica_config.get_workspace_context()
        
        logger.info("🚀 Multica Swarm Adapter initialized")
    
    async def handle_multica_issue(self, issue_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Verarbeitet Multica Issues und startet entsprechende Swarm-Aktionen
        
        Args:
            issue_data: Multica Issue mit Titel, Beschreibung, Status, etc.
        """
        issue_id = issue_data.get("id")
        title = issue_data.get("title", "")
        description = issue_data.get("description", "")
        status = issue_data.get("status", "backlog")
        assigned_agent = issue_data.get("assigned_agent", "")
        
        logger.info(f"📋 Processing Multica Issue #{issue_id}: {title}")
        
        # Issue speichern
        self.active_issues[issue_id] = {
            "title": title,
            "description": description,
            "status": status,
            "assigned_agent": assigned_agent,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        # Nur bei Todo-Status starten
        if status == "todo" and assigned_agent == "master_sommelier":
            return await self._execute_issue(issue_data)
        else:
            return {
                "success": True,
                "action": "issue_registered",
                "message": f"Issue #{issue_id} registered. Waiting for Todo status.",
                "issue_id": issue_id
            }
    
    async def handle_multica_mention(self, mention_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Verarbeitet @mention Commands in Multica
        
        Args:
            mention_data: Enthält user, question, context
        """
        user = mention_data.get("user", "")
        question = mention_data.get("question", "")
        context = mention_data.get("context", {})
        
        logger.info(f"💬 Processing @mention from {user}: {question[:50]}...")
        
        # Direkte Verarbeitung als Swarm Command
        swarm_result = await self.swarm_command.process_command(question)
        
        return {
            "success": swarm_result.get("success", False),
            "response": swarm_result,
            "user": user,
            "question": question,
            "timestamp": datetime.now().isoformat()
        }
    
    async def _execute_issue(self, issue_data: Dict[str, Any]) -> Dict[str, Any]:
        """Führt Issue aus mit Swarm-Koordination"""
        title = issue_data.get("title", "")
        description = issue_data.get("description", "")
        issue_id = issue_data.get("id")
        
        # Natürliche Sprache analysieren
        combined_input = f"{title}. {description}"
        
        # Swarm Command ausführen
        swarm_result = await self.swarm_command.process_command(combined_input)
        
        # Issue Status aktualisieren
        if swarm_result.get("success"):
            self.active_issues[issue_id]["status"] = "in_progress"
            self.active_issues[issue_id]["swarm_id"] = swarm_result.get("swarm_id")
            self.active_issues[issue_id]["updated_at"] = datetime.now().isoformat()
        
        return {
            "success": swarm_result.get("success", False),
            "issue_id": issue_id,
            "swarm_result": swarm_result,
            "action": "issue_executed",
            "message": f"Issue #{issue_id} executed with swarm coordination"
        }
    
    def get_workspace_status(self) -> Dict[str, Any]:
        """Gibt aktuellen Workspace Status für Multica zurück"""
        active_swarms = []
        for issue_id, data in self.active_issues.items():
            if data.get("status") == "in_progress" and data.get("swarm_id"):
                active_swarms.append({
                    "issue_id": issue_id,
                    "title": data.get("title"),
                    "swarm_id": data.get("swarm_id"),
                    "started_at": data.get("updated_at")
                })
        
        return {
            "workspace_context": self.workspace_context,
            "active_issues": len(self.active_issues),
            "in_progress": len([i for i in self.active_issues.values() if i.get("status") == "in_progress"]),
            "active_swarms": active_swarms,
            "agent_assignments": self.agent_assignments,
            "timestamp": datetime.now().isoformat()
        }
    
    def generate_multica_response(self, scenario: str, context: Dict[str, Any] = None) -> str:
        """Generiert responses für Multica Interactions"""
        language = context.get("language", "en") if context else "en"
        
        if scenario == "introduction":
            return self.multica_config.generate_agent_response("introduction", language)
        elif scenario == "issue_assigned":
            issue_id = context.get("issue_id") if context else "unknown"
            return f"🎯 Issue #{issue_id} assigned! Starting swarm coordination..."
        elif scenario == "mention_response":
            user = context.get("user") if context else "there"
            return f"💬 Hi @{user}! Processing your request..."
        else:
            return self.multica_config.generate_agent_response("mission_ready", language)

# Multica Adapter Instanz
multica_adapter = MulticaSwarmAdapter()

# Convenience Functions für Multica Integration
async def handle_multica_webhook(webhook_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Haupt-Handler für Multica Webhooks
    
    Args:
        webhook_data: Enthält event_type, issue_data, mention_data, etc.
    """
    event_type = webhook_data.get("event_type")
    
    if event_type == "issue_assigned":
        return await multica_adapter.handle_multica_issue(webhook_data.get("issue_data", {}))
    elif event_type == "mention_received":
        return await multica_adapter.handle_multica_mention(webhook_data.get("mention_data", {}))
    elif event_type == "status_update":
        # Status Updates verarbeiten
        return {"success": True, "action": "status_updated"}
    else:
        return {"success": False, "error": f"Unknown event type: {event_type}"}

if __name__ == "__main__":
    # Test Multica Integration
    async def test_multica_integration():
        print("🚀 Testing Multica Swarm Integration")
        print("=" * 50)
        
        # Test Issue Assignment
        test_issue = {
            "id": "MAS-001",
            "title": "Banking App Security Analysis",
            "description": "Analyze payment vulnerabilities in banking system",
            "status": "todo",
            "assigned_agent": "master_sommelier"
        }
        
        result = await handle_multica_webhook({
            "event_type": "issue_assigned",
            "issue_data": test_issue
        })
        
        print(f"✅ Issue Result: {result['success']}")
        print(f"📋 Action: {result.get('action')}")
        
        # Test Mention
        mention_result = await handle_multica_webhook({
            "event_type": "mention_received",
            "mention_data": {
                "user": "John",
                "question": "What's the current swarm status?",
                "context": {"language": "en"}
            }
        })
        
        print(f"💬 Mention Result: {mention_result['success']}")
        
        # Workspace Status
        status = multica_adapter.get_workspace_status()
        print(f"📊 Active Issues: {status['active_issues']}")
        print(f"🐝 Active Swarms: {len(status['active_swarms'])}")
        
        print("\n🎉 Multica Integration Test completed!")
    
    asyncio.run(test_multica_integration())
