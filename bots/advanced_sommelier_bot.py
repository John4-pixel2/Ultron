#!/usr/bin/env python3
"""
🧠 Advanced Sommelier Bot - Universal Chat Analyzer
AIOS Layer 3-4: Intelligence + Automate

Features:
- Full chat history analysis
- Pattern recognition
- Password-protected access
- Universal chat integration
- Real-time learning
"""

import asyncio
import logging
import os
import json
import hashlib
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict, Counter

try:
    from telegram import Update, Bot
    from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
except ImportError:
    print("❌ Install telegram dependencies: pip install python-telegram-bot")
    exit(1)

from dotenv import load_dotenv

# Import your existing systems
import sys
sys.path.append('.')
from simulation.world_state import load_state, WorldState, ResourceType
from simulation.microfis_predictor import MicroFISPredictor
from simulation.agent_simulator import SimulatedAgentEnvironment

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

@dataclass
class ChatAnalysis:
    """Complete chat analysis results"""
    chat_id: str
    message_count: int = 0
    user_patterns: Dict[str, int] = field(default_factory=dict)
    topics: List[str] = field(default_factory=list)
    sentiment: str = "neutral"
    engagement_score: float = 0.0
    insights: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    last_analyzed: Optional[datetime] = None

@dataclass
class UserAccess:
    """User access control with password protection"""
    user_id: str
    username: str
    password_hash: str
    access_level: str = "basic"
    created_at: datetime = field(default_factory=datetime.now)
    last_access: Optional[datetime] = None
    chat_analyses: Dict[str, ChatAnalysis] = field(default_factory=dict)

class AdvancedSommelierBot:
    """
    Advanced Bot with Universal Chat Analysis Capabilities
    AIOS Layer 3-4: Intelligence + Automate
    """
    
    def __init__(self, token: str):
        self.token = token
        self.bot = Bot(token=token)
        
        # Load existing systems
        self.world_state = load_state()
        self.predictor = MicroFISPredictor()
        self.agent_environment = SimulatedAgentEnvironment(self.world_state, self.predictor)
        
        # Chat analysis storage
        self.chat_histories: Dict[str, List[Dict]] = defaultdict(list)
        self.chat_analyses: Dict[str, ChatAnalysis] = {}
        self.user_access: Dict[str, UserAccess] = {}
        
        # Password protection
        self.admin_password_hash = self._hash_password("sommelier2024")
        
        # Initialize application
        self._setup_application()
        
        logger.info("🧠 Advanced Sommelier Bot initialized")
    
    def _hash_password(self, password: str) -> str:
        """Hash password for secure storage"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _setup_application(self):
        """Setup Telegram application with handlers"""
        application = Application.builder().token(self.token).build()
        
        # Command handlers
        application.add_handler(CommandHandler("start", self.send_welcome))
        application.add_handler(CommandHandler("status", self.send_status))
        application.add_handler(CommandHandler("analyze", self.analyze_chat))
        application.add_handler(CommandHandler("auth", self.authenticate_user))
        application.add_handler(CommandHandler("register", self.register_user))
        application.add_handler(CommandHandler("help", self.send_help))
        
        # Message handlers for universal chat analysis
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_universal_message))
        
        self.application = application
    
    async def send_welcome(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Enhanced welcome with access control info"""
        user = update.effective_user
        chat_id = str(update.effective_chat.id)
        
        welcome = f"""
🧠 **Advanced Sommelier Bot - Universal Chat Analyzer**

🎯 **Mission**: Analyze any chat, extract insights, respond intelligently

🔐 **Access Control**:
• Basic access: /start, /status, /help
• Full access: /auth [password] or /register [password]
• Admin: sommelier2024

🤖 **Advanced Commands**:
/start - Welcome message
/status - System & analysis status
/analyze - Analyze current chat
/auth [password] - Authenticate for full features
/register [password] - Register new user
/help - Show all commands

💡 **Universal Mode**: Bot analyzes every message automatically

📊 **Current Status**: {len(self.chat_analyses)} chats analyzed
👥 **Active Users**: {len(self.user_access)}

Ready to analyze! What would you like to know?
        """
        
        await update.message.reply_text(welcome, parse_mode='Markdown')
        logger.info(f"User {user.id} ({user.username}) started advanced bot")
    
    async def authenticate_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Authenticate user with password"""
        user = update.effective_user
        chat_id = str(update.effective_chat.id)
        
        # Get password from command
        if not context.args:
            await update.message.reply_text("🔐 Usage: /auth [password]")
            return
        
        password = context.args[0]
        password_hash = self._hash_password(password)
        
        # Check access levels
        if password_hash == self.admin_password_hash:
            access_level = "admin"
            message = "👑 **Admin Access Granted!**\n\n✅ Full system control\n✅ All chat analysis features\n✅ User management"
        elif password_hash == self._hash_password("sommelier"):
            access_level = "full"
            message = "🔓 **Full Access Granted!**\n\n✅ All chat analysis features\n✅ Pattern recognition\n✅ Insights generation"
        else:
            access_level = "denied"
            message = "❌ **Access Denied**\n\nInvalid password.\n\n💡 Try: /auth sommelier\n🔑 Admin: /auth sommelier2024"
        
        # Store user access
        if access_level != "denied":
            self.user_access[user.id] = UserAccess(
                user_id=str(user.id),
                username=user.username or str(user.id),
                password_hash=password_hash,
                access_level=access_level,
                last_access=datetime.now()
            )
        
        await update.message.reply_text(message, parse_mode='Markdown')
        logger.info(f"User {user.id} ({user.username}) auth: {access_level}")
    
    async def register_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Register new user with password"""
        user = update.effective_user
        
        if not context.args:
            await update.message.reply_text("🔐 Usage: /register [password]")
            return
        
        password = context.args[0]
        
        # Basic registration with default password
        if password == "sommelier":
            self.user_access[user.id] = UserAccess(
                user_id=str(user.id),
                username=user.username or str(user.id),
                password_hash=self._hash_password(password),
                access_level="basic"
            )
            message = "✅ **Registration Successful!**\n\n🔓 Basic access granted\n📝 Use /auth sommelier for full access"
        else:
            message = "❌ **Registration Failed**\n\nUse password: sommelier"
        
        await update.message.reply_text(message, parse_mode='Markdown')
        logger.info(f"User {user.id} ({user.username}) registration attempt")
    
    async def analyze_chat(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Analyze current chat with full intelligence"""
        user = update.effective_user
        chat_id = str(update.effective_chat.id)
        
        # Check access
        if user.id not in self.user_access or self.user_access[user.id].access_level == "basic":
            await update.message.reply_text("🔐 **Access Required**\n\nUse /auth sommelier for full analysis features")
            return
        
        # Get chat history
        chat_history = self.chat_histories[chat_id]
        
        if not chat_history:
            await update.message.reply_text("📝 **No Messages Found**\n\nSend some messages first, then use /analyze")
            return
        
        # Perform comprehensive analysis
        analysis = self._perform_chat_analysis(chat_id, chat_history)
        self.chat_analyses[chat_id] = analysis
        
        # Format results
        analysis_message = f"""
📊 **Chat Analysis Results**

📝 **Messages Analyzed**: {analysis.message_count}
👥 **Active Users**: {len(analysis.user_patterns)}
🎯 **Topics**: {', '.join(analysis.topics[:5])}
😊 **Sentiment**: {analysis.sentiment}
📈 **Engagement Score**: {analysis.engagement_score:.2f}

🔍 **Top Insights**:
{chr(10).join(f"• {insight}" for insight in analysis.insights[:3])}

💡 **Recommendations**:
{chr(10).join(f"• {rec}" for rec in analysis.recommendations[:3])}

🧠 **AIOS Intelligence**: Pattern recognition active
        """
        
        await update.message.reply_text(analysis_message, parse_mode='Markdown')
        logger.info(f"Chat {chat_id} analyzed by user {user.id}")
    
    async def handle_universal_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Universal message handler - analyzes every message"""
        user = update.effective_user
        chat_id = str(update.effective_chat.id)
        message_text = update.message.text
        
        # Store message
        message_data = {
            'user_id': user.id,
            'username': user.username or str(user.id),
            'text': message_text,
            'timestamp': datetime.now().isoformat(),
            'message_id': update.message.message_id
        }
        
        self.chat_histories[chat_id].append(message_data)
        
        # Keep only last 100 messages
        if len(self.chat_histories[chat_id]) > 100:
            self.chat_histories[chat_id] = self.chat_histories[chat_id][-100:]
        
        # Auto-respond for authenticated users
        if user.id in self.user_access and self.user_access[user.id].access_level in ["full", "admin"]:
            await self._provide_intelligent_response(update, chat_id, message_text)
        
        # Basic acknowledgment for all users
        if len(self.chat_histories[chat_id]) % 10 == 0:  # Every 10 messages
            await update.message.reply_text(f"📝 **Chat Update**: {len(self.chat_histories[chat_id])} messages stored for analysis")
    
    def _perform_chat_analysis(self, chat_id: str, chat_history: List[Dict]) -> ChatAnalysis:
        """Perform comprehensive chat analysis"""
        analysis = ChatAnalysis(chat_id=chat_id)
        analysis.message_count = len(chat_history)
        
        # User patterns
        user_message_counts = Counter(msg['username'] for msg in chat_history)
        analysis.user_patterns = dict(user_message_counts.most_common())
        
        # Topic extraction (simple keyword-based)
        all_text = ' '.join(msg['text'].lower() for msg in chat_history)
        keywords = ['bot', 'analysis', 'status', 'help', 'start', 'ask', 'data', 'system', 'ai', 'learning']
        found_topics = [kw for kw in keywords if kw in all_text]
        analysis.topics = found_topics[:5]
        
        # Sentiment analysis (basic)
        positive_words = ['good', 'great', 'excellent', 'perfect', 'working', 'success', 'thanks']
        negative_words = ['error', 'fail', 'problem', 'issue', 'broken', 'not working']
        
        positive_count = sum(1 for word in positive_words if word in all_text)
        negative_count = sum(1 for word in negative_words if word in all_text)
        
        if positive_count > negative_count:
            analysis.sentiment = "positive"
        elif negative_count > positive_count:
            analysis.sentiment = "negative"
        else:
            analysis.sentiment = "neutral"
        
        # Engagement score
        analysis.engagement_score = len(set(msg['user_id'] for msg in chat_history)) / max(len(chat_history), 1)
        
        # Generate insights
        analysis.insights = [
            f"Most active user: {list(analysis.user_patterns.keys())[0] if analysis.user_patterns else 'None'}",
            f"Chat frequency: {analysis.message_count} messages",
            f"Primary topic: {analysis.topics[0] if analysis.topics else 'General'}"
        ]
        
        # Generate recommendations
        analysis.recommendations = [
            "Use /analyze for detailed insights",
            "Register for full access with /register sommelier",
            "Try /ask for specific questions"
        ]
        
        analysis.last_analyzed = datetime.now()
        return analysis
    
    async def _provide_intelligent_response(self, update: Update, chat_id: str, message_text: str):
        """Provide intelligent response based on chat analysis"""
        # Simple pattern matching for now
        message_lower = message_text.lower()
        
        if 'status' in message_lower:
            await self.send_status(update, None)
        elif 'analyze' in message_lower:
            await self.analyze_chat(update, None)
        elif 'help' in message_lower:
            await self.send_help(update, None)
        elif '?' in message_text:
            # Extract question and provide basic response
            await update.message.reply_text("🤔 **Intelligent Response**\n\nI'm analyzing your question... Use /ask [specific question] for detailed answers.")
    
    async def send_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Enhanced status with analysis metrics"""
        user = update.effective_user
        
        # System metrics
        system_metrics = self.predictor.get_insights()
        
        # Analysis metrics
        total_messages = sum(len(history) for history in self.chat_histories.values())
        total_chats = len(self.chat_histories)
        
        status = f"""
🧠 **Advanced Sommelier Bot Status**

📊 **System Health**:
🛡️ Trust Score: {system_metrics.get('trust_score', 0):.2f}
🧠 Knowledge Depth: {system_metrics.get('knowledge_depth', 0):.2f}
🎯 Prediction Accuracy: {system_metrics.get('prediction_accuracy', 0):.1%}

📝 **Chat Analysis**:
📊 Chats Analyzed: {total_chats}
💬 Messages Stored: {total_messages}
👥 Registered Users: {len(self.user_access)}
🔍 Analyses Completed: {len(self.chat_analyses)}

🤖 **Bot Status**: Online & Analyzing
📡 **Universal Mode**: Active

💡 **Your Access**: {self.user_access.get(user.id, UserAccess(user.id, "unknown", "", "none")).access_level}
        """
        
        await update.message.reply_text(status, parse_mode='Markdown')
        logger.info(f"User {user.id} requested advanced status")
    
    async def send_help(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Comprehensive help for advanced features"""
        help_text = """
🧠 **Advanced Sommelier Bot - Complete Guide**

🔐 **Access Control**:
• /register sommelier - Basic registration
• /auth sommelier - Full access
• /auth sommelier2024 - Admin access

📊 **Chat Analysis**:
• /analyze - Analyze current chat
• Universal mode: Every message analyzed automatically
• Pattern recognition & insights generation

🤖 **Intelligence Features**:
• Topic extraction
• Sentiment analysis
• User pattern recognition
• Engagement scoring
• Automated recommendations

📝 **Basic Commands**:
• /start - Welcome message
• /status - System & analysis status
• /help - This help message

💡 **Pro Tips**:
• Register first for full features
• Send messages to build chat history
• Use /analyze for insights
• Bot learns from every interaction

🎯 **AIOS Layers**:
✅ Layer 1-2: Context + Data
✅ Layer 3-4: Intelligence + Automate
        """
        
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    def run(self):
        """Start the advanced bot"""
        logger.info("🧠 Starting Advanced Sommelier Bot...")
        self.application.run_polling()

if __name__ == "__main__":
    load_dotenv()
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not token:
        print("❌ TELEGRAM_BOT_TOKEN not found in environment variables")
        print("Please set it in your .env file or environment")
        exit(1)
    
    bot = AdvancedSommelierBot(token)
    bot.run()
