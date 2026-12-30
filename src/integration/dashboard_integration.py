#!/usr/bin/env python3
"""
Cross-Dashboard Integration System
Connects all dashboards with shared state, communication, and unified features
"""

import json
import asyncio
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import streamlit as st
import threading
import time

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DashboardType(Enum):
    """Types of dashboards in the system"""
    AI_PRODUCTION = "ai_production"
    FEEDBACK = "feedback"
    MODERN_SOMMELIER = "modern_sommelier"
    PARAKEET = "parakeet"
    MASTERSCHOOL = "masterschool"
    MONITORING = "monitoring"

class MessageType(Enum):
    """Types of cross-dashboard messages"""
    USER_ACTION = "user_action"
    SYSTEM_ALERT = "system_alert"
    DATA_UPDATE = "data_update"
    NAVIGATION = "navigation"
    COLLABORATION = "collaboration"
    STATUS_UPDATE = "status_update"

@dataclass
class CrossDashboardMessage:
    """Message between dashboards"""
    id: str
    type: MessageType
    source: DashboardType
    target: Optional[DashboardType]  # None = broadcast
    payload: Dict[str, Any]
    timestamp: str
    priority: str  # low, medium, high, critical

@dataclass
class DashboardState:
    """Shared state across dashboards"""
    dashboard_id: str
    dashboard_type: DashboardType
    is_active: bool
    user_count: int
    last_activity: str
    current_page: str
    shared_data: Dict[str, Any]

class CrossDashboardIntegration:
    """Central integration hub for all dashboards"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.state_file = project_root / ".mission_data" / "dashboard_state.json"
        self.messages_file = project_root / ".mission_data" / "cross_dashboard_messages.json"
        
        self.current_dashboard: Optional[DashboardType] = None
        self.dashboard_states: Dict[DashboardType, DashboardState] = {}
        self.message_handlers: Dict[MessageType, List[Callable]] = {}
        self.message_queue: List[CrossDashboardMessage] = []
        
        self._initialize_integration()
    
    def _initialize_integration(self):
        """Initialize cross-dashboard integration"""
        self.state_file.parent.mkdir(exist_ok=True)
        self.messages_file.parent.mkdir(exist_ok=True)
        
        # Load existing state
        self._load_dashboard_states()
        self._load_message_history()
        
        logger.info("Cross-Dashboard Integration initialized")
    
    def _load_dashboard_states(self):
        """Load dashboard states from file"""
        try:
            if self.state_file.exists():
                with open(self.state_file, 'r') as f:
                    data = json.load(f)
                    for dashboard_type_str, state_data in data.items():
                        try:
                            dashboard_type = DashboardType(dashboard_type_str)
                            self.dashboard_states[dashboard_type] = DashboardState(**state_data)
                        except ValueError:
                            continue
                    logger.info(f"Loaded {len(self.dashboard_states)} dashboard states")
        except Exception as e:
            logger.error(f"Error loading dashboard states: {e}")
    
    def _load_message_history(self):
        """Load message history"""
        try:
            if self.messages_file.exists():
                with open(self.messages_file, 'r') as f:
                    data = json.load(f)
                    self.message_queue = [CrossDashboardMessage(**msg) for msg in data]
                    logger.info(f"Loaded {len(self.message_queue)} messages")
        except Exception as e:
            logger.error(f"Error loading message history: {e}")
    
    def register_dashboard(self, dashboard_type: DashboardType, dashboard_id: str):
        """Register current dashboard"""
        self.current_dashboard = dashboard_type
        
        # Initialize state if not exists
        if dashboard_type not in self.dashboard_states:
            self.dashboard_states[dashboard_type] = DashboardState(
                dashboard_id=dashboard_id,
                dashboard_type=dashboard_type,
                is_active=True,
                user_count=1,
                last_activity=datetime.now().isoformat(),
                current_page="main",
                shared_data={}
            )
        
        # Update activity
        self.dashboard_states[dashboard_type].is_active = True
        self.dashboard_states[dashboard_type].last_activity = datetime.now().isoformat()
        
        self._save_dashboard_states()
        logger.info(f"Registered dashboard: {dashboard_type.value}")
    
    def send_message(
        self, 
        message_type: MessageType, 
        payload: Dict[str, Any],
        target: Optional[DashboardType] = None,
        priority: str = "medium"
    ):
        """Send message to other dashboards"""
        if not self.current_dashboard:
            logger.warning("No dashboard registered")
            return
        
        message = CrossDashboardMessage(
            id=f"msg_{int(time.time() * 1000)}",
            type=message_type,
            source=self.current_dashboard,
            target=target,
            payload=payload,
            timestamp=datetime.now().isoformat(),
            priority=priority
        )
        
        self.message_queue.append(message)
        self._save_messages()
        
        # Process message immediately
        self._process_message(message)
        
        logger.info(f"Sent {message_type.value} message from {self.current_dashboard.value}")
    
    def _process_message(self, message: CrossDashboardMessage):
        """Process incoming message"""
        # Skip if message is not for current dashboard
        if (message.target is not None and 
            message.target != self.current_dashboard):
            return
        
        # Call registered handlers
        if message.type in self.message_handlers:
            for handler in self.message_handlers[message.type]:
                try:
                    handler(message)
                except Exception as e:
                    logger.error(f"Error in message handler: {e}")
    
    def register_handler(self, message_type: MessageType, handler: Callable):
        """Register message handler"""
        if message_type not in self.message_handlers:
            self.message_handlers[message_type] = []
        
        self.message_handlers[message_type].append(handler)
        logger.info(f"Registered handler for {message_type.value}")
    
    def get_active_dashboards(self) -> List[DashboardType]:
        """Get list of active dashboards"""
        return [
            dashboard_type for dashboard_type, state in self.dashboard_states.items()
            if state.is_active
        ]
    
    def get_dashboard_state(self, dashboard_type: DashboardType) -> Optional[DashboardState]:
        """Get state of specific dashboard"""
        return self.dashboard_states.get(dashboard_type)
    
    def update_shared_data(self, key: str, value: Any):
        """Update shared data for current dashboard"""
        if not self.current_dashboard:
            return
        
        state = self.dashboard_states[self.current_dashboard]
        state.shared_data[key] = value
        state.last_activity = datetime.now().isoformat()
        
        # Broadcast update
        self.send_message(
            MessageType.DATA_UPDATE,
            {"key": key, "value": value, "source": self.current_dashboard.value}
        )
        
        self._save_dashboard_states()
    
    def get_shared_data(self, key: str) -> Any:
        """Get shared data from any dashboard"""
        for state in self.dashboard_states.values():
            if key in state.shared_data:
                return state.shared_data[key]
        return None
    
    def _save_dashboard_states(self):
        """Save dashboard states"""
        try:
            data = {
                dashboard_type.value: asdict(state)
                for dashboard_type, state in self.dashboard_states.items()
            }
            with open(self.state_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving dashboard states: {e}")
    
    def _save_messages(self):
        """Save message history"""
        try:
            # Keep only last 1000 messages
            recent_messages = self.message_queue[-1000:]
            
            with open(self.messages_file, 'w') as f:
                json.dump([asdict(msg) for msg in recent_messages], f, indent=2)
        except Exception as e:
            logger.error(f"Error saving messages: {e}")
    
    def create_navigation_widget(self):
        """Create navigation widget for dashboard switching"""
        if not self.current_dashboard:
            return
        
        active_dashboards = self.get_active_dashboards()
        
        st.sidebar.markdown("---")
        st.sidebar.subheader("🔄 Dashboard Navigation")
        
        # Dashboard info
        current_state = self.dashboard_states[self.current_dashboard]
        st.sidebar.metric(
            "Current Dashboard",
            self.current_dashboard.value.replace("_", " ").title(),
            delta=f"{len(active_dashboards)} active"
        )
        
        # Navigation buttons
        for dashboard_type in DashboardType:
            if dashboard_type in active_dashboards and dashboard_type != self.current_dashboard:
                state = self.dashboard_states[dashboard_type]
                
                # Determine port based on dashboard type
                port_map = {
                    DashboardType.AI_PRODUCTION: 8501,
                    DashboardType.FEEDBACK: 8502,
                    DashboardType.MODERN_SOMMELIER: 8503,
                    DashboardType.PARAKEET: 8504,
                    DashboardType.MASTERSCHOOL: 8510,
                    DashboardType.MONITORING: 8508
                }
                
                port = port_map.get(dashboard_type, 8500)
                
                if st.sidebar.button(
                    f"🌐 {dashboard_type.value.replace('_', ' ').title()}",
                    key=f"nav_{dashboard_type.value}"
                ):
                    # Send navigation message
                    self.send_message(
                        MessageType.NAVIGATION,
                        {
                            "from_dashboard": self.current_dashboard.value,
                            "to_dashboard": dashboard_type.value,
                            "url": f"http://localhost:{port}"
                        }
                    )
                    
                    # Open in new tab (JavaScript)
                    st.markdown(
                        f"""
                        <script>
                        window.open('http://localhost:{port}', '_blank');
                        </script>
                        """,
                        unsafe_allow_html=True
                    )
        
        st.sidebar.markdown("---")
    
    def create_shared_status_widget(self):
        """Create widget showing shared status across dashboards"""
        st.sidebar.markdown("---")
        st.sidebar.subheader("📊 System Status")
        
        active_dashboards = self.get_active_dashboards()
        
        # Status overview
        col1, col2 = st.sidebar.columns(2)
        
        with col1:
            st.metric(
                "Active Dashboards",
                len(active_dashboards),
                delta="All systems" if len(active_dashboards) >= 4 else "Partial"
            )
        
        with col2:
            total_users = sum(state.user_count for state in self.dashboard_states.values())
            st.metric(
                "Total Users",
                total_users,
                delta="Active"
            )
        
        # Individual dashboard status
        st.sidebar.markdown("**Dashboard Status:**")
        
        for dashboard_type in DashboardType:
            if dashboard_type in self.dashboard_states:
                state = self.dashboard_states[dashboard_type]
                
                status_emoji = "🟢" if state.is_active else "🔴"
                current_indicator = " ⭐" if dashboard_type == self.current_dashboard else ""
                
                st.sidebar.markdown(
                    f"{status_emoji} {dashboard_type.value.replace('_', ' ').title()}{current_indicator}"
                )
    
    def create_activity_feed(self):
        """Create activity feed showing cross-dashboard activity"""
        st.sidebar.markdown("---")
        st.sidebar.subheader("📢 Activity Feed")
        
        # Get recent messages
        recent_messages = [
            msg for msg in self.message_queue[-10:]
            if msg.type in [MessageType.USER_ACTION, MessageType.SYSTEM_ALERT, MessageType.NAVIGATION]
        ]
        
        if recent_messages:
            for message in reversed(recent_messages):
                # Format message based on type
                if message.type == MessageType.NAVIGATION:
                    text = f"🔄 Navigation from {message.source.value} to {message.payload.get('to_dashboard', 'unknown')}"
                elif message.type == MessageType.USER_ACTION:
                    text = f"👤 User action on {message.source.value}"
                elif message.type == MessageType.SYSTEM_ALERT:
                    text = f"🚨 Alert from {message.source.value}"
                else:
                    text = f"📡 {message.type.value} from {message.source.value}"
                
                st.sidebar.markdown(f"*{text}*")
                st.sidebar.caption(f"_{message.timestamp[:19]}_")
        else:
            st.sidebar.info("No recent activity")
    
    def broadcast_system_alert(self, alert_message: str, severity: str = "medium"):
        """Broadcast system alert to all dashboards"""
        self.send_message(
            MessageType.SYSTEM_ALERT,
            {
                "message": alert_message,
                "severity": severity,
                "timestamp": datetime.now().isoformat()
            },
            target=None,  # Broadcast to all
            priority="high"
        )
    
    def create_collaboration_widget(self):
        """Create collaboration widget for real-time features"""
        st.sidebar.markdown("---")
        st.sidebar.subheader("🤝 Collaboration")
        
        # Shared notes
        shared_notes = self.get_shared_data("collaboration_notes") or []
        
        with st.sidebar.expander("📝 Shared Notes"):
            new_note = st.text_input("Add note:", key="new_note")
            
            if st.button("Add Note") and new_note.strip():
                note = {
                    "text": new_note,
                    "author": self.current_dashboard.value,
                    "timestamp": datetime.now().isoformat()
                }
                shared_notes.append(note)
                self.update_shared_data("collaboration_notes", shared_notes)
            
            # Display notes
            for note in reversed(shared_notes[-5:]):
                st.markdown(f"**{note['author']}:** {note['text']}")
                st.caption(f"_{note['timestamp'][:19]}_")
        
        # Quick status updates
        with st.sidebar.expander("📢 Quick Update"):
            update_text = st.text_input("Status update:", key="status_update")
            
            if st.button("Share Update") and update_text.strip():
                self.send_message(
                    MessageType.STATUS_UPDATE,
                    {
                        "message": update_text,
                        "dashboard": self.current_dashboard.value
                    }
                )

# Global integration instance
_integration_instance: Optional[CrossDashboardIntegration] = None

def get_integration() -> CrossDashboardIntegration:
    """Get global integration instance"""
    global _integration_instance
    if _integration_instance is None:
        project_root = Path(__file__).parent.parent.parent
        _integration_instance = CrossDashboardIntegration(project_root)
    return _integration_instance

def initialize_dashboard(dashboard_type: DashboardType, dashboard_id: str = None):
    """Initialize dashboard with cross-dashboard integration"""
    integration = get_integration()
    
    if dashboard_id is None:
        dashboard_id = f"{dashboard_type.value}_{int(time.time())}"
    
    integration.register_dashboard(dashboard_type, dashboard_id)
    
    # Add default handlers
    def handle_navigation(message: CrossDashboardMessage):
        if message.target == dashboard_type:
            st.info(f"Navigation received from {message.source.value}")
    
    def handle_system_alert(message: CrossDashboardMessage):
        severity = message.payload.get("severity", "medium")
        if severity == "critical":
            st.error(f"🚨 {message.payload.get('message')}")
        elif severity == "high":
            st.warning(f"⚠️ {message.payload.get('message')}")
        else:
            st.info(f"ℹ️ {message.payload.get('message')}")
    
    def handle_data_update(message: CrossDashboardMessage):
        # Broadcast data updates to UI
        if hasattr(st, 'session_state'):
            key = message.payload.get('key')
            value = message.payload.get('value')
            if key and value is not None:
                st.session_state[f"shared_{key}"] = value
    
    integration.register_handler(MessageType.NAVIGATION, handle_navigation)
    integration.register_handler(MessageType.SYSTEM_ALERT, handle_system_alert)
    integration.register_handler(MessageType.DATA_UPDATE, handle_data_update)
    
    return integration

def render_integration_widgets():
    """Render all integration widgets for current dashboard"""
    integration = get_integration()
    
    if integration.current_dashboard:
        integration.create_navigation_widget()
        integration.create_shared_status_widget()
        integration.create_activity_feed()
        integration.create_collaboration_widget()
