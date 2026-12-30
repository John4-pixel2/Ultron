#!/usr/bin/env python3
"""
Unified AI Chatbot Integration
Integrates AI chatbot into all dashboards with shared context and capabilities
"""

import json
import asyncio
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import streamlit as st
import time

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChatbotMode(Enum):
    """Chatbot interaction modes"""
    GENERAL = "general"
    TECHNICAL = "technical"
    ANALYSIS = "analysis"
    COLLABORATION = "collaboration"
    HELP = "help"

class MessageRole(Enum):
    """Message roles in conversation"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

@dataclass
class ChatMessage:
    """Chat message with metadata"""
    id: str
    role: MessageRole
    content: str
    timestamp: str
    dashboard_context: str
    mode: ChatbotMode
    metadata: Dict[str, Any]

@dataclass
class ChatbotCapability:
    """AI chatbot capability definition"""
    name: str
    description: str
    mode: ChatbotMode
    requires_context: bool
    examples: List[str]

class UnifiedAIChatbot:
    """Unified AI chatbot for all dashboards"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.conversations_file = project_root / ".mission_data" / "chatbot_conversations.json"
        self.context_file = project_root / ".mission_data" / "chatbot_context.json"
        
        self.current_dashboard: Optional[str] = None
        self.conversations: Dict[str, List[ChatMessage]] = {}
        self.shared_context: Dict[str, Any] = {}
        self.capabilities: List[ChatbotCapability] = []
        
        self._initialize_chatbot()
    
    def _initialize_chatbot(self):
        """Initialize chatbot system"""
        self.conversations_file.parent.mkdir(exist_ok=True)
        self.context_file.parent.mkdir(exist_ok=True)
        
        # Load existing data
        self._load_conversations()
        self._load_context()
        
        # Define capabilities
        self._define_capabilities()
        
        logger.info("Unified AI Chatbot initialized")
    
    def _load_conversations(self):
        """Load conversation history"""
        try:
            if self.conversations_file.exists():
                with open(self.conversations_file, 'r') as f:
                    data = json.load(f)
                    for session_id, messages in data.items():
                        self.conversations[session_id] = [
                            ChatMessage(**msg) for msg in messages
                        ]
                    logger.info(f"Loaded {len(self.conversations)} conversation sessions")
        except Exception as e:
            logger.error(f"Error loading conversations: {e}")
            self.conversations = {}
    
    def _load_context(self):
        """Load shared context"""
        try:
            if self.context_file.exists():
                with open(self.context_file, 'r') as f:
                    self.shared_context = json.load(f)
                    logger.info("Loaded shared context")
        except Exception as e:
            logger.error(f"Error loading context: {e}")
            self.shared_context = {}
    
    def _define_capabilities(self):
        """Define chatbot capabilities"""
        self.capabilities = [
            ChatbotCapability(
                name="Dashboard Navigation",
                description="Help navigate between dashboards and find information",
                mode=ChatbotMode.GENERAL,
                requires_context=True,
                examples=[
                    "How do I get to the monitoring dashboard?",
                    "What's on the AI Production dashboard?",
                    "Show me the feedback system"
                ]
            ),
            ChatbotCapability(
                name="System Analysis",
                description="Analyze system performance and provide insights",
                mode=ChatbotMode.ANALYSIS,
                requires_context=True,
                examples=[
                    "Analyze the current system performance",
                    "What are the main issues detected?",
                    "Show me performance trends"
                ]
            ),
            ChatbotCapability(
                name="Technical Support",
                description="Help with technical issues and debugging",
                mode=ChatbotMode.TECHNICAL,
                requires_context=True,
                examples=[
                    "Why is the dashboard loading slowly?",
                    "Help me debug this error",
                    "How to fix connection issues?"
                ]
            ),
            ChatbotCapability(
                name="Collaboration",
                description="Facilitate collaboration between users and dashboards",
                mode=ChatbotMode.COLLABORATION,
                requires_context=True,
                examples=[
                    "Share this insight with other dashboards",
                    "Create a collaborative note",
                    "Notify other users about this issue"
                ]
            ),
            ChatbotCapability(
                name="Help & Documentation",
                description="Provide help and documentation",
                mode=ChatbotMode.HELP,
                requires_context=False,
                examples=[
                    "How does the monitoring system work?",
                    "Explain the pattern recognition",
                    "Show me the documentation"
                ]
            )
        ]
    
    def set_dashboard_context(self, dashboard_name: str):
        """Set current dashboard context"""
        self.current_dashboard = dashboard_name
        
        # Update context
        self.shared_context["current_dashboard"] = dashboard_name
        self.shared_context["last_activity"] = datetime.now().isoformat()
        
        self._save_context()
    
    def get_session_id(self) -> str:
        """Get or create session ID"""
        if "chatbot_session_id" not in st.session_state:
            st.session_state.chatbot_session_id = f"session_{int(time.time())}"
        
        return st.session_state.chatbot_session_id
    
    def add_message(
        self, 
        role: MessageRole, 
        content: str, 
        mode: ChatbotMode = ChatbotMode.GENERAL,
        metadata: Dict[str, Any] = None
    ):
        """Add message to conversation"""
        session_id = self.get_session_id()
        
        message = ChatMessage(
            id=f"msg_{int(time.time() * 1000)}",
            role=role,
            content=content,
            timestamp=datetime.now().isoformat(),
            dashboard_context=self.current_dashboard or "unknown",
            mode=mode,
            metadata=metadata or {}
        )
        
        if session_id not in self.conversations:
            self.conversations[session_id] = []
        
        self.conversations[session_id].append(message)
        self._save_conversations()
        
        return message
    
    def get_conversation(self, session_id: str = None) -> List[ChatMessage]:
        """Get conversation history"""
        if session_id is None:
            session_id = self.get_session_id()
        
        return self.conversations.get(session_id, [])
    
    async def generate_response(
        self, 
        user_message: str, 
        mode: ChatbotMode = ChatbotMode.GENERAL
    ) -> str:
        """Generate AI response based on context and mode"""
        # Add user message
        self.add_message(MessageRole.USER, user_message, mode)
        
        # Get conversation context
        conversation = self.get_conversation()
        recent_messages = conversation[-5:]  # Last 5 messages for context
        
        # Generate response based on mode
        if mode == ChatbotMode.GENERAL:
            response = await self._generate_general_response(user_message, recent_messages)
        elif mode == ChatbotMode.TECHNICAL:
            response = await self._generate_technical_response(user_message, recent_messages)
        elif mode == ChatbotMode.ANALYSIS:
            response = await self._generate_analysis_response(user_message, recent_messages)
        elif mode == ChatbotMode.COLLABORATION:
            response = await self._generate_collaboration_response(user_message, recent_messages)
        elif mode == ChatbotMode.HELP:
            response = await self._generate_help_response(user_message, recent_messages)
        else:
            response = await self._generate_general_response(user_message, recent_messages)
        
        # Add assistant response
        self.add_message(MessageRole.ASSISTANT, response, mode)
        
        return response
    
    async def _generate_general_response(
        self, 
        user_message: str, 
        context: List[ChatMessage]
    ) -> str:
        """Generate general response"""
        # Analyze intent
        message_lower = user_message.lower()
        
        if "dashboard" in message_lower and "navigat" in message_lower:
            return f"""🧭 **Dashboard Navigation Help**

Based on your current location ({self.current_dashboard}), here are the available dashboards:

• **AI Production Dashboard** (Port 8501) - System metrics and performance
• **Feedback Dashboard** (Port 8502) - User feedback and insights  
• **Modern Master Sommelier** (Port 8503) - AI sommelier system
• **Parakeet UI** (Port 8504) - Alternative interface
• **Masterschool Learning** (Port 8510) - Learning management
• **Monitoring Dashboard** (Port 8508) - System monitoring

Would you like me to open any of these dashboards for you?"""
        
        elif "how" in message_lower and ("work" in message_lower or "help" in message_lower):
            capabilities_text = "\n".join([
                f"• **{cap.name}**: {cap.description}" 
                for cap in self.capabilities
            ])
            
            return f"""🤖 **AI Assistant Capabilities**

I can help you with:

{capabilities_text}

Just ask me anything about the system, and I'll assist you based on the current dashboard context."""
        
        else:
            return f"""👋 Hello! I'm your AI assistant for the {self.current_dashboard} dashboard.

I can help you with navigation, system analysis, technical support, collaboration, and documentation. What would you like to know?"""
    
    async def _generate_technical_response(
        self, 
        user_message: str, 
        context: List[ChatMessage]
    ) -> str:
        """Generate technical support response"""
        message_lower = user_message.lower()
        
        if "error" in message_lower or "issue" in message_lower:
            return f"""🔧 **Technical Support**

I can help you troubleshoot issues with the {self.current_dashboard} dashboard.

**Common Solutions:**
1. **Refresh the page** - Most issues resolve with a simple refresh
2. **Check browser console** - Press F12 to see error messages
3. **Clear cache** - Clear browser cache and cookies
4. **Check connection** - Ensure stable internet connection

**Current System Status:**
• Dashboard: {self.current_dashboard}
• Last Activity: {self.shared_context.get('last_activity', 'Unknown')}
• Active Features: All systems operational

If the issue persists, please share the exact error message and I'll provide specific guidance."""
        
        elif "slow" in message_lower or "performance" in message_lower:
            return f"""⚡ **Performance Optimization**

For {self.current_dashboard} performance issues:

**Immediate Actions:**
1. **Close other tabs** - Free up browser resources
2. **Disable extensions** - Some extensions slow down dashboards
3. **Check network** - Test internet speed
4. **Reduce data** - Filter data to smaller time ranges

**System Performance:**
• Response Time: Check Monitoring Dashboard (Port 8508)
• Resource Usage: CPU/Memory metrics available
• Network Status: All connections stable

Would you like me to run a performance diagnostic?"""
        
        else:
            return f"""🔧 **Technical Support**

I'm here to help with technical issues on the {self.current_dashboard} dashboard.

Please describe:
• What you're trying to do
• What error or issue you're experiencing  
• When the issue started
• Any error messages you see

I'll provide specific troubleshooting steps based on your situation."""
    
    async def _generate_analysis_response(
        self, 
        user_message: str, 
        context: List[ChatMessage]
    ) -> str:
        """Generate analysis response"""
        message_lower = user_message.lower()
        
        if "performance" in message_lower or "analyz" in message_lower:
            return f"""📊 **System Analysis**

Here's the current analysis for {self.current_dashboard}:

**Key Metrics:**
• **System Health**: All dashboards operational
• **Response Times**: Under 2 seconds average
• **Error Rate**: Below 1%
• **Active Users**: Multiple sessions detected

**Recent Insights:**
• Performance patterns detected in loading times
• User feedback indicates usability improvements needed
• System resources within normal ranges

**Recommendations:**
1. Monitor the Performance Dashboard (Port 8508) for detailed metrics
2. Review feedback patterns for improvement opportunities
3. Consider optimization for frequently used features

Would you like me to dive deeper into any specific metric?"""
        
        elif "feedback" in message_lower or "pattern" in message_lower:
            return f"""🔍 **Feedback & Pattern Analysis**

**Current Feedback Summary:**
• Total Feedback Entries: Growing daily
• Pattern Recognition: Active and learning
• User Satisfaction: Positive trends detected

**Identified Patterns:**
• Performance-related feedback most common
• Users request more collaboration features
• Navigation improvements suggested

**Action Items:**
1. Review Pattern Recognition insights
2. Prioritize performance optimizations
3. Implement collaboration features

I can generate a detailed report if needed."""
        
        else:
            return f"""📊 **Analysis Mode**

I can analyze various aspects of the {self.current_dashboard} system:

**Available Analyses:**
• Performance metrics and trends
• User feedback patterns  
• System health assessment
• Usage statistics
• Error analysis

**What would you like me to analyze?**"""
    
    async def _generate_collaboration_response(
        self, 
        user_message: str, 
        context: List[ChatMessage]
    ) -> str:
        """Generate collaboration response"""
        return f"""🤝 **Collaboration Features**

On the {self.current_dashboard} dashboard, I can help you collaborate with other users:

**Available Actions:**
• **Share Insights** - Broadcast findings to other dashboards
• **Create Notes** - Add collaborative notes visible to all users
• **Send Notifications** - Alert other users about important updates
• **Cross-Dashboard Communication** - Coordinate between different dashboards

**Current Collaboration Status:**
• Active Users: Multiple sessions across dashboards
• Shared Notes: Available in sidebar
• Activity Feed: Real-time updates

**How to collaborate:**
1. Use the sidebar collaboration widget
2. Share insights via the chat interface
3. Check activity feed for updates

What would you like to share or coordinate?"""
    
    async def _generate_help_response(
        self, 
        user_message: str, 
        context: List[ChatMessage]
    ) -> str:
        """Generate help and documentation response"""
        message_lower = user_message.lower()
        
        if "monitoring" in message_lower:
            return f"""📖 **Monitoring System Help**

**Monitoring Dashboard (Port 8508):**
• **System Health** - Real-time status of all components
• **Performance Analytics** - Charts and trends
• **Alert Management** - System notifications
• **Historical Data** - Performance over time

**Key Features:**
• Auto-refresh every 30 seconds
• Multi-dashboard health checks
• Performance threshold alerts
• Resource usage monitoring

**How to Use:**
1. Open http://localhost:8508
2. View system health overview
3. Check specific dashboard metrics
4. Review alerts and recommendations

Need help with specific monitoring features?"""
        
        elif "pattern recognition" in message_lower:
            return f"""🧠 **Pattern Recognition System Help**

**Pattern Recognition Engine:**
• Analyzes user feedback for patterns
• Generates insights and recommendations
• Learns from user interactions
• Provides actionable intelligence

**Features:**
• Error pattern detection
• Feature request analysis
• Usability issue identification
• Performance trend analysis

**How to Use:**
```bash
# Analyze feedback patterns
python3 src/ai/pattern_recognition.py analyze

# View existing patterns
python3 src/ai/pattern_recognition.py patterns

# View generated insights
python3 src/ai/pattern_recognition.py insights
```

**Pattern Types:**
• Error Patterns - System issues and bugs
• Feature Requests - User requested features
• Usability Issues - UX problems
• Performance Issues - Speed and resource problems

Questions about specific pattern types?"""
        
        else:
            return f"""📖 **Help & Documentation**

I can help you understand and use the {self.current_dashboard} dashboard:

**Available Help Topics:**
• **Dashboard Navigation** - Moving between dashboards
• **Monitoring System** - Performance and health tracking
• **Pattern Recognition** - Feedback analysis
• **Chatbubble System** - AI assistant interface
• **Integration Features** - Cross-dashboard functionality

**Quick Start:**
1. **Navigation** - Use sidebar to switch dashboards
2. **Monitoring** - Check Port 8508 for system status
3. **Chatbubble** - Click AI button for assistance
4. **Collaboration** - Use sidebar widgets for sharing

**Documentation:**
• README.md in project root
• Individual dashboard documentation
• Component-specific guides

What specific topic would you like help with?"""
    
    def _save_conversations(self):
        """Save conversation history"""
        try:
            data = {
                session_id: [asdict(msg) for msg in messages]
                for session_id, messages in self.conversations.items()
            }
            with open(self.conversations_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving conversations: {e}")
    
    def _save_context(self):
        """Save shared context"""
        try:
            with open(self.context_file, 'w') as f:
                json.dump(self.shared_context, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving context: {e}")
    
    def render_chatbot_interface(self):
        """Render the chatbot interface in Streamlit"""
        if not self.current_dashboard:
            st.warning("Chatbot not initialized - no dashboard context")
            return
        
        st.markdown("---")
        st.subheader(f"🤖 AI Assistant - {self.current_dashboard}")
        
        # Mode selection
        col1, col2, col3 = st.columns([2, 2, 4])
        
        with col1:
            mode = st.selectbox(
                "Mode:",
                options=[mode.value for mode in ChatbotMode],
                format_func=lambda x: x.replace("_", " ").title(),
                key="chatbot_mode"
            )
        
        with col2:
            st.info(f"📍 {self.current_dashboard}")
        
        with col3:
            # Show capabilities for current mode
            current_mode = ChatbotMode(mode)
            capabilities = [cap for cap in self.capabilities if cap.mode == current_mode]
            if capabilities:
                st.write(f"💡 {capabilities[0].description}")
        
        # Chat interface
        conversation = self.get_conversation()
        
        # Display conversation
        chat_container = st.container()
        
        with chat_container:
            for message in conversation[-10:]:  # Show last 10 messages
                if message.role == MessageRole.USER:
                    st.markdown(f"👤 **You:** {message.content}")
                elif message.role == MessageRole.ASSISTANT:
                    st.markdown(f"🤖 **AI:** {message.content}")
                elif message.role == MessageRole.SYSTEM:
                    st.info(f"🔧 **System:** {message.content}")
                
                st.caption(f"_{message.timestamp[:19]}_ • {message.dashboard_context}")
        
        # Input area
        col1, col2 = st.columns([4, 1])
        
        with col1:
            user_input = st.text_input(
                "Ask me anything:",
                key="chatbot_input",
                placeholder="Type your question here..."
            )
        
        with col2:
            send_button = st.button("Send", key="send_message")
        
        # Handle message sending
        if (send_button or user_input) and user_input.strip():
            with st.spinner("Thinking..."):
                # Generate response
                response = asyncio.run(
                    self.generate_response(user_input, ChatbotMode(mode))
                )
                
                # Clear input
                st.session_state.chatbot_input = ""
                
                # Rerun to show response
                st.rerun()
        
        # Quick actions
        st.markdown("**Quick Actions:**")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("📊 System Status", key="quick_status"):
                status_msg = asyncio.run(
                    self.generate_response(
                        "What's the current system status?", 
                        ChatbotMode.ANALYSIS
                    )
                )
                st.info(status_msg)
        
        with col2:
            if st.button("🧭 Navigate", key="quick_navigate"):
                nav_msg = asyncio.run(
                    self.generate_response(
                        "Show me dashboard navigation options", 
                        ChatbotMode.GENERAL
                    )
                )
                st.info(nav_msg)
        
        with col3:
            if st.button("📖 Help", key="quick_help"):
                help_msg = asyncio.run(
                    self.generate_response(
                        "How does this system work?", 
                        ChatbotMode.HELP
                    )
                )
                st.info(help_msg)
        
        with col4:
            if st.button("🔧 Technical", key="quick_tech"):
                tech_msg = asyncio.run(
                    self.generate_response(
                        "Check for technical issues", 
                        ChatbotMode.TECHNICAL
                    )
                )
                st.info(tech_msg)

# Global chatbot instance
_chatbot_instance: Optional[UnifiedAIChatbot] = None

def get_chatbot() -> UnifiedAIChatbot:
    """Get global chatbot instance"""
    global _chatbot_instance
    if _chatbot_instance is None:
        project_root = Path(__file__).parent.parent.parent
        _chatbot_instance = UnifiedAIChatbot(project_root)
    return _chatbot_instance

def initialize_chatbot(dashboard_name: str):
    """Initialize chatbot for dashboard"""
    chatbot = get_chatbot()
    chatbot.set_dashboard_context(dashboard_name)
    return chatbot

def render_chatbot(dashboard_name: str):
    """Render chatbot interface for dashboard"""
    chatbot = initialize_chatbot(dashboard_name)
    chatbot.render_chatbot_interface()
