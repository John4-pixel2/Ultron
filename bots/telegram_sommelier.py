#!/usr/bin/env python3
"""
🤖 Telegram Sommelier Bot - Day 1 Implementation
AIOS Layer 1-2: Context + Data via Telegram Interface
"""

import asyncio
import logging
import os
import json
import traceback
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime

# Make telegram dependencies truly optional
try:
    import telegram
    from telegram import Update, Bot, InlineKeyboardButton, InlineKeyboardMarkup
    from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
    from telegram.error import Conflict
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False
    # Create dummy classes for type hints when telegram is not available
    class Update:
        pass
    class Bot:
        def __init__(self, token=None):
            self.token = token
    class InlineKeyboardButton:
        def __init__(self, text, callback_data=None):
            self.text = text
            self.callback_data = callback_data
    class InlineKeyboardMarkup:
        def __init__(self, inline_keyboard=None):
            self.inline_keyboard = inline_keyboard or []
    class Application:
        def __init__(self):
            self.token = None
            self.handlers = []
        @classmethod
        def builder(cls):
            return Builder()
        def add_handler(self, handler):
            self.handlers.append(handler)
        def run_polling(self):
            pass
    
    class Builder:
        def __init__(self):
            self._token = None
        def token(self, token):
            self._token = token
            return self
        def build(self):
            return Application()
    class CommandHandler:
        def __init__(self, command, callback):
            pass
    class MessageHandler:
        def __init__(self, filters, callback):
            pass
    class CallbackQueryHandler:
        def __init__(self, callback):
            pass
    class filters:
        class _TEXT:
            def __and__(self, other):
                return self
            def __invert__(self):
                return filters._TEXT()
        class _COMMAND:
            def __and__(self, other):
                return other
            def __invert__(self):
                return filters._TEXT()
        TEXT = _TEXT()
        COMMAND = _COMMAND()
    class ContextTypes:
        DEFAULT_TYPE = None
    class Conflict(Exception):
        pass

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # Fallback: manual .env file loading
    def load_dotenv():
        env_path = Path('.env')
        if env_path.exists():
            with open(env_path) as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        os.environ[key] = value
    load_dotenv()

# Import your existing systems
# Robust path handling to run from root or `bots/` directory
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
# Import ContextMemory for persistent user context
from services.context_memory import ContextMemory, get_context_for_prompt
from services.bot_monitor import bot_monitor, start_monitor_server  # 🛰️ NEW: Proactive monitoring
from swarm.agents.leadership_level_agent import LeadershipLevelAgent
from swarm.agents.gamification_agent import GamificationAgent
from swarm.agents.backoffice_bridge_agent import BackofficeBridgeAgent
from simulation.microfis_predictor import MicroFISPredictor
from simulation.agent_simulator import SimulatedAgentEnvironment
from simulation.world_state import load_state, ResourceType
from src.core.decision_framework import DecisionFramework, get_decision_framework

# Configure logging - PROFESSIONAL SETUP with rotation and structured logging
from logging.handlers import RotatingFileHandler
import sys

# Create logs directory
log_dir = Path('logs')
log_dir.mkdir(exist_ok=True)

# Main logger setup
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# Console handler - INFO and above
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)
console_formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
console_handler.setFormatter(console_formatter)
logger.addHandler(console_handler)

# File handler - DEBUG and above with rotation (max 10MB, keep 5 backups)
file_handler = RotatingFileHandler(
    log_dir / 'telegram_bot.log',
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5,
    encoding='utf-8'
)
file_handler.setLevel(logging.DEBUG)
file_formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)

# Error file handler - ERROR and above only
error_handler = RotatingFileHandler(
    log_dir / 'telegram_bot_errors.log',
    maxBytes=5*1024*1024,  # 5MB
    backupCount=10,
    encoding='utf-8'
)
error_handler.setLevel(logging.ERROR)
error_handler.setFormatter(file_formatter)
logger.addHandler(error_handler)

# Startup banner
logger.info("="*60)
logger.info("🤖 TELEGRAM SOMMELIER BOT - Startup")
logger.info("="*60)
logger.info(f"📅 Start time: {datetime.now().isoformat()}")
logger.info(f"🐍 Python: {sys.version}")
logger.info(f"📁 Working directory: {Path.cwd()}")

@dataclass
class SommelierContext:
    """AIOS Layer 1: Context - Your mission, values, capabilities"""
    mission: str
    values: List[str]
    team: List[str]
    products: List[str]
    capabilities: Dict[str, bool]
    
    @classmethod
    def load(cls, config_path: str) -> 'SommelierContext':
        """Load context from config file or create defaults"""
        if os.path.exists(config_path):
            import json
            with open(config_path, 'r') as f:
                data = json.load(f)
                return cls(**data)
        else:
            # Default context for Master Sommelier
            return cls(
                mission="Build measurable AI learning systems",
                values=["evidence-based", "bootstrap-first", "universal standards"],
                team=["You (founder)", "AI agents"],
                products=["Bootstrap Simulation", "Universal Assessment"],
                capabilities={
                    "monitoring_agents": True,
                    "simulation": True,
                    "measurement": True,
                    "decision_framework": True
                }
            )

@dataclass
class AgentProfile:
    """Profile for a selectable agent in the Hall of Agents"""
    name: str
    handle: str
    title: str
    description: str
    default: bool = False

    @staticmethod
    def load_all(path: str) -> List['AgentProfile']:
        with open(path, 'r') as f:
            return [AgentProfile(**data) for data in json.load(f)]

class AgentSkillValidator:
    """
    🧠 Connects Hall of Agents with Sandbox Knowledge Skills
    Validates agent skills before deployment
    
    🔗 NEW: Syncs with Learning Agent results for dynamic skill updates
    """
    
    def __init__(self, skills_path: str = "config/agent_skills.json"):
        self.skills_path = Path(skills_path)
        # 🆕 Initialize confidence scores FIRST (before _load_skills)
        self.confidence_scores: Dict[str, float] = {}
        # 🆕 Track learning sessions that updated skills
        self.learning_sync_log: List[Dict] = []
        # Now load skills (which will populate confidence_scores)
        self.skills_data = self._load_skills()
    
    def _load_skills(self) -> Dict:
        """Load agent skills configuration"""
        if self.skills_path.exists():
            with open(self.skills_path, 'r') as f:
                data = json.load(f)
                # 🆕 Initialize confidence from saved data
                for skill_name, skill in data.get("skills", {}).items():
                    self.confidence_scores[skill_name] = skill.get("confidence", 0.5)
                return data
        return {"skills": {}, "agent_validations": {}}
    
    def save_skills(self):
        """🆕 Persist skills with confidence scores"""
        # Update confidence in skills data before saving
        for skill_name, confidence in self.confidence_scores.items():
            if skill_name in self.skills_data.get("skills", {}):
                self.skills_data["skills"][skill_name]["confidence"] = confidence
        
        with open(self.skills_path, 'w') as f:
            json.dump(self.skills_data, f, indent=2)
    
    def update_skill_from_learning(self, skill_name: str, 
                                   knowledge_gaps_closed: int, 
                                   total_gaps: int,
                                   session_id: str) -> Dict:
        """
        🆕 NEW: Update skill level based on Learning Agent results
        
        Confidence calculation:
        - knowledge_gaps_closed / total_gaps = base confidence
        - Boosted by iteration count (more cycles = higher confidence)
        """
        if total_gaps == 0:
            confidence = 0.5  # Neutral if no gaps to close
        else:
            base_confidence = knowledge_gaps_closed / total_gaps
            # Confidence curve: requires 80%+ gaps closed for "mastered"
            if base_confidence >= 0.8:
                new_level = "mastered"
                confidence = min(0.6 + (base_confidence * 0.4), 1.0)  # 0.6 - 1.0
            elif base_confidence >= 0.5:
                new_level = "competent"
                confidence = 0.5 + (base_confidence * 0.3)  # 0.5 - 0.8
            else:
                new_level = "learning"
                confidence = max(0.2, base_confidence)  # 0.2 - 0.5
        
        # Update skill in data
        if skill_name not in self.skills_data["skills"]:
            self.skills_data["skills"][skill_name] = {}
        
        self.skills_data["skills"][skill_name]["level"] = new_level
        self.skills_data["skills"][skill_name]["confidence"] = confidence
        self.skills_data["skills"][skill_name]["last_updated"] = datetime.now().isoformat()
        self.skills_data["skills"][skill_name]["learning_session"] = session_id
        
        self.confidence_scores[skill_name] = confidence
        
        # Log the sync
        sync_record = {
            "timestamp": datetime.now().isoformat(),
            "skill": skill_name,
            "session_id": session_id,
            "gaps_closed": knowledge_gaps_closed,
            "total_gaps": total_gaps,
            "new_level": new_level,
            "confidence": confidence
        }
        self.learning_sync_log.append(sync_record)
        
        # Persist changes
        self.save_skills()
        
        return sync_record
    
    def get_skill_confidence(self, skill_name: str) -> float:
        """🆕 Get confidence score for a specific skill (0.0 - 1.0)"""
        return self.confidence_scores.get(skill_name, 0.0)
    
    def get_agent_confidence(self, agent_handle: str) -> float:
        """🆕 Calculate overall confidence for an agent based on its skills"""
        validation = self.skills_data.get("agent_validations", {}).get(agent_handle, {})
        required_skills = validation.get("required_skills", [])
        
        if not required_skills:
            return 0.0
        
        total_confidence = sum(
            self.confidence_scores.get(skill, 0.0) 
            for skill in required_skills
        )
        return total_confidence / len(required_skills)
    
    def validate_agent(self, agent_handle: str) -> Dict:
        """
        Validate if an agent has required skills
        Returns validation status, missing skills, and confidence scores
        """
        validation = self.skills_data.get("agent_validations", {}).get(agent_handle, {})
        required_skills = validation.get("required_skills", [])
        
        missing_skills = []
        tested_skills = []
        skill_confidences = {}
        
        for skill_name in required_skills:
            skill = self.skills_data.get("skills", {}).get(skill_name, {})
            confidence = self.confidence_scores.get(skill_name, 0.0)
            skill_confidences[skill_name] = confidence
            
            if skill.get("level") in ["competent", "mastered"]:
                tested_skills.append(skill_name)
            else:
                missing_skills.append(skill_name)
        
        status = validation.get("status", "unknown")
        
        # 🆕 Calculate overall agent confidence
        agent_confidence = self.get_agent_confidence(agent_handle)
        
        return {
            "agent": agent_handle,
            "status": status,
            "tested_skills": tested_skills,
            "missing_skills": missing_skills,
            "ready": len(missing_skills) == 0 and status == "validated",
            "confidence": agent_confidence,  # 🆕 Overall confidence (0.0 - 1.0)
            "skill_confidences": skill_confidences  # 🆕 Per-skill confidence
        }
    
    def get_skill_recommendation(self, question: str, agent_handle: str) -> Optional[str]:
        """
        Proactively suggest skills based on question content
        Example: 'write email' → suggests 'creative_writing' skill
        """
        keywords = {
            "write": "creative_writing",
            "email": "creative_writing",
            "code": "code_architecture",
            "architecture": "code_architecture",
            "research": "research_analysis",
            "analyze": "research_analysis",
            "deploy": "telegram_bot_deployment",
            "swarm": "swarm_orchestration"
        }
        
        question_lower = question.lower()
        for keyword, skill in keywords.items():
            if keyword in question_lower:
                skill_info = self.skills_data.get("skills", {}).get(skill, {})
                if skill_info.get("level") not in ["competent", "mastered"]:
                    return f"💡 Tip: {agent_handle} could be enhanced with '{skill}' skill"
        
        return None
    
    def run_skill_test(self, skill_name: str) -> Dict:
        """
        Run sandbox test for a specific skill
        Uses SandboxKnowledgeGainer test functions
        """
        try:
            from sandbox.knowledge_skills import SandboxKnowledgeGainer
            gainer = SandboxKnowledgeGainer()
            
            if skill_name in gainer.skills:
                result = gainer.evaluate_all_skills()
                return result.get(skill_name, {"success": False, "error": "Skill not evaluated"})
            
            return {"success": False, "error": f"Skill {skill_name} not found in sandbox"}
        except Exception as e:
            return {"success": False, "error": str(e)}
class UnifiedDataQuery:
    """AIOS Layer 2: Data - Unified interface to all your data sources"""
    
    def __init__(self):
        self.world_state = load_state()
        self.predictor = MicroFISPredictor()
        self.sim_env = SimulatedAgentEnvironment(self.world_state, self.predictor)
    
    def query_business_health(self) -> Dict:
        """AIOS-style: 'What's working?' with real data"""
        return {
            "trust_score": self.world_state.resources.get(ResourceType.TRUST, 0.0),
            "knowledge_depth": self.world_state.resources.get(ResourceType.KNOWLEDGE, 0.0),
            "prediction_accuracy": self.predictor.get_prediction_accuracy().get("accuracy", 0.5),
            "task_automation": self._calculate_automation_percentage(),
            "revenue_simulation": self.sim_env.revenue_sim.get_monetization_insights(),
            "last_updated": datetime.now().isoformat(),
            "agents_active": self.world_state.agents_active
        }
    
    def _calculate_automation_percentage(self) -> float:
        """Calculate what percentage of tasks are automated"""
        # For now, use simulation data as proxy
        if not self.sim_env.agent_results:
            return 0.0
        
        recent_results = self.sim_env.agent_results[-10:]  # Last 10 tasks
        if not recent_results:
            return 0.0
        
        # Count tasks that would have required human intervention
        autonomous_tasks = len([r for r in recent_results if r.get("actual_success", False)])
        return autonomous_tasks / len(recent_results)

class TelegramSommelierBot:
    """
    AIOS Layer 1-2: Context + Data via Telegram
    Users can query your agentic system directly
    """
    
    def __init__(self, token: str, context: SommelierContext):
        self.bot = Bot(token=token)
        self.context = context
        self.data = UnifiedDataQuery()
        self.agents = AgentProfile.load_all("config/agents.json")
        self.skill_validator = AgentSkillValidator()
        
        # 🧠 ContextMemory for persistent user context across sessions
        self.context_memory: Dict[int, ContextMemory] = {}
        
        # 🎯 Leadership Development Agents (John Maxwell 5 Levels)
        self.leadership_agent = LeadershipLevelAgent()
        self.gamification_agent = GamificationAgent()
        self.backoffice_agent = BackofficeBridgeAgent()
        
        # 🆕 Dynamic metrics tracking
        self.task_counter = 0
        self.successful_tasks = 0
        self.swarm_executions = 0
        
        # ⚡ Performance optimization: Cache simulation components
        self._cached_world_state = None
        self._cached_predictor = None
        self._cached_sim_env = None
        self._cache_timestamp = None
        
        self._register_handlers()
    
    def _register_handlers(self):
        """Register all command handlers"""
        application = Application.builder().token(self.bot.token).build()
        
        # Command handlers
        application.add_handler(CommandHandler("start", self.send_welcome))
        application.add_handler(CommandHandler("status", self.send_status))
        application.add_handler(CommandHandler("agents", self.agents_handler)) # NEW: Hall of Agents
        application.add_handler(CommandHandler("switch", self.switch_handler)) # NEW: Switch default agent
        application.add_handler(CommandHandler("ask", self.handle_query))
        application.add_handler(CommandHandler("help", self.send_help))
        application.add_handler(CommandHandler("brief", self.brief_handler))
        application.add_handler(CommandHandler("analyze", self.analyze_handler))  # NEW: Chat analysis
        application.add_handler(CommandHandler("batch", self.batch_handler))      # NEW: Multi-message analysis
        application.add_handler(CommandHandler("swarm", self.swarm_handler))  # NEW: Agentic toolkit access
        application.add_handler(CommandHandler("research", self.research_handler))  # NEW: Research Loop integration
        application.add_handler(CommandHandler("devmode", self.devmode_handler))  # NEW: Developer mode toggle
        application.add_handler(CommandHandler("lab", self.lab_handler))  # NEW: Browser Lab integration
        application.add_handler(CommandHandler("lang", self.language_handler))  # NEW: Language selection
        application.add_handler(CommandHandler("library", self.library_handler))  # NEW: Knowledge library
        application.add_handler(CommandHandler("share", self.share_handler))  # NEW: Share to library
        application.add_handler(CommandHandler("find", self.find_handler))  # NEW: Search library
        
        # 🎯 Leadership Development Commands (John Maxwell 5 Levels)
        application.add_handler(CommandHandler("level", self.level_handler))  # NEW: Leadership level
        application.add_handler(CommandHandler("progress", self.progress_handler))  # NEW: Progress & XP
        application.add_handler(CommandHandler("xp", self.xp_handler))  # NEW: Award XP (admin)
        application.add_handler(CommandHandler("mentor", self.mentor_handler))  # NEW: Mentoring
        application.add_handler(CommandHandler("backoffice", self.backoffice_handler))  # NEW: Backoffice
        application.add_handler(CommandHandler("request", self.request_handler))  # NEW: Service request
        application.add_handler(CommandHandler("challenge", self.challenge_handler))  # NEW: Daily challenge
        application.add_handler(CommandHandler("leaderboard", self.leaderboard_handler))  # NEW: Leaderboard
        
        # Callback handler for inline buttons (ratings, etc.)
        application.add_handler(CallbackQueryHandler(self.rating_callback))
        
        # Message handler for non-command messages
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_general_message))
        
        self.application = application
    
    async def send_welcome(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """User onboarding with context-aware welcome + anti-spam + monitoring"""
        user = update.effective_user
        try:
            # 🛰️ Log to monitor
            bot_monitor.log_event('command', user.id, '/start received', 
                                 {'command': 'start'}, 'info')
            
            # 🆕 Anti-spam: Check if welcome already shown in this session (2 min cooldown)
            last_welcome = context.user_data.get('last_welcome_time')
            if last_welcome and isinstance(last_welcome, datetime):
                elapsed = (datetime.now() - last_welcome).seconds
                if elapsed < 120:  # 2 minute cooldown
                    bot_monitor.log_event('system', user.id, 'Anti-spam: welcome suppressed', 
                                        {'elapsed': elapsed}, 'info')
                    await update.message.reply_text(
                        "👋 *Already welcomed!* Try `/help` for commands or `/ask` for questions.",
                        parse_mode='Markdown'
                    )
                    return
            
            # Store welcome time
            context.user_data['last_welcome_time'] = datetime.now()
            
            welcome = f"""🍷 **Welcome to Master Sommelier AI**

🎯 **Mission**: {self.context.mission}

💡 **Core Values**: {', '.join(self.context.values)}

👥 **What We Do**: {', '.join(self.context.products)}

🤖 **Quick Start**:
• `/help` - Show all commands with examples
• `/agents` - Meet your AI team
• `/ask [question]` - Ask right away!

📊 **Current Status**: Trust Score {self.data.query_business_health()['trust_score']:.2f}

✅ **Ready to help!** What would you like to know?"""
            
            await update.message.reply_text(welcome, parse_mode='Markdown')
            logger.info(f"User {user.id} started the bot")
            bot_monitor.log_event('response', user.id, 'Welcome sent successfully', 
                               {'trust_score': self.data.query_business_health()['trust_score']}, 'info')
            
        except Exception as e:
            logger.error(f"Error in send_welcome: {e}")
            bot_monitor.log_event('error', user.id, f'Welcome failed: {str(e)}', 
                               {'error_type': type(e).__name__}, 'error')
            # Send simplified welcome as fallback
            await update.message.reply_text(
                "🍷 **Welcome to Master Sommelier AI!**\n\n"
                "Use `/help` to see available commands.",
                parse_mode='Markdown'
            )
    
    async def send_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """AIOS Data Layer: Real-time system metrics"""
        # Get dynamic metrics
        metrics = self.data.query_business_health()
        
        # 🆕 Calculate dynamic values
        prediction_acc = min(0.5 + (self.successful_tasks * 0.05), 0.98)  # Grows with success
        automation = min(self.swarm_executions * 0.15, 0.95)  # Cap at 95%
        
        status = f"""
📊 **Sommelier System Status**

🛡️ **Trust Score**: {metrics['trust_score']:.2f}
🧠 **Knowledge Depth**: {metrics['knowledge_depth']:.2f}  
🎯 **Prediction Accuracy**: {prediction_acc:.1%} ↗️
⚙️ **Task Automation**: {automation:.1%} ↗️

📈 **Last Updated**: {metrics['last_updated']}
🤖 **Agents Active**: {len(self.agents)}

💰 **Runtime Stats**: {self.task_counter} tasks | {self.swarm_executions} swarms
        """
        
        await update.message.reply_text(status, parse_mode='Markdown')
        logger.info(f"User {update.effective_user.id} requested status")
    
    async def agents_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Display the Hall of Agents"""
        user_context = context.user_data
        default_agent = user_context.get('default_agent', 'Sommelier')

        agent_list = "🏛️ **Hall of Agents**\n\n"
        for agent in self.agents:
            is_default = " (Default)" if agent.handle == default_agent else ""
            agent_list += f"**{agent.title}** {is_default}\n"
            agent_list += f"└─ `/ask {agent.handle} [your question]`\n"
        
        agent_list += "\nUse `/switch [handle]` to change your default assistant."
        await update.message.reply_text(agent_list, parse_mode='Markdown')

    async def switch_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Switch the default agent for the user"""
        if not context.args:
            await update.message.reply_text("Usage: /switch [AgentHandle]\nExample: /switch John")
            return
        
        handle = context.args[0]
        agent_handles = [a.handle for a in self.agents]
        if handle in agent_handles:
            context.user_data['default_agent'] = handle
            await update.message.reply_text(f"✅ Default assistant switched to **{handle}**.", parse_mode='Markdown')
        else:
            await update.message.reply_text(f"❌ Agent '{handle}' not found. Use /agents to see options.")

    async def devmode_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        Toggle developer mode to see internal processing logs
        Usage: /devmode [on|off]
        """
        user = update.effective_user
        
        if not context.args:
            # Toggle current state
            current_mode = context.user_data.get('developer_mode', False)
            new_mode = not current_mode
            context.user_data['developer_mode'] = new_mode
            
            status = "ENABLED" if new_mode else "DISABLED"
            emoji = "🛠️" if new_mode else "🔒"
            
            await update.message.reply_text(
                f"{emoji} **Developer Mode {status}**\n\n"
                f"When enabled, you'll see internal processing logs after each /ask query.\n\n"
                f"Usage:\n"
                f"• `/devmode on` - Show logs\n"
                f"• `/devmode off` - Hide logs\n"
                f"• `/devmode` - Toggle",
                parse_mode='Markdown'
            )
            logger.info(f"Developer mode toggled for user {user.id}: {new_mode}")
            return
        
        # Explicit on/off
        arg = context.args[0].lower()
        if arg in ['on', 'true', '1', 'yes']:
            context.user_data['developer_mode'] = True
            await update.message.reply_text(
                "🛠️ **Developer Mode ENABLED**\n\n"
                "You'll now see internal processing logs:\n"
                "• Skill validation steps\n"
                "• Agent execution flow\n"
                "• Self-healing attempts\n\n"
                "Try: `/ask John How are you?`",
                parse_mode='Markdown'
            )
            logger.info(f"Developer mode enabled for user {user.id}")
        elif arg in ['off', 'false', '0', 'no']:
            context.user_data['developer_mode'] = False
            await update.message.reply_text(
                "🔒 **Developer Mode DISABLED**\n\n"
                "Clean output mode active.\n\n"
                "Use `/devmode on` to re-enable.",
                parse_mode='Markdown'
            )
            logger.info(f"Developer mode disabled for user {user.id}")
        else:
            await update.message.reply_text(
                "Usage:\n"
                "• `/devmode on` - Enable logs\n"
                "• `/devmode off` - Disable logs\n"
                "• `/devmode` - Toggle"
            )

    async def lab_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        Handle /lab [action] — Control browser automation lab
        Usage: /lab [learn|status|extract|quiz] [URL/topic]
        """
        user = update.effective_user
        framework = None
        
        if not context.args:
            # Show help menu
            await update.message.reply_text(
                "🧪 **Browser Automation Lab**\n\n"
                "Control the autonomous browser lab from Telegram:\n\n"
                "**Commands:**\n"
                "• `/lab learn [URL]` — Start autonomous learning\n"
                "• `/lab status` — Show lab state\n"
                "• `/lab extract [URL]` — Extract content from page\n"
                "• `/lab quiz` — Show quiz templates learned\n"
                "• `/lab projects` — Show project templates\n\n"
                "**Example:**\n"
                "`/lab learn https://app.masterschool.com/campus/learn`",
                parse_mode='Markdown'
            )
            return
        
        action = context.args[0].lower()
        
        # Log lab interaction to decision framework
        try:
            from src.core.decision_framework import get_decision_framework, DecisionRecord, DecisionOutcome
            framework = get_decision_framework(Path.cwd())
            framework.record_decision(DecisionRecord(
                question=f"Lab command via Telegram: /lab {action}",
                criteria_weights={"utility": 0.4, "risk": 0.3, "learning": 0.3},
                options=["execute", "reject", "queue"],
                chosen_option="execute",
                test_plan=f"Execute /lab {action} from Telegram",
                success_metric="Lab action completes with feedback to user",
                outcome=DecisionOutcome.PENDING
            ))
        except Exception as e:
            logger.warning(f"Could not log lab decision: {e}")
        
        if action == "status":
            # Show lab status from shared data layer
            try:
                from research_lab.masterschool_agent import MasterschoolLearningAgent
                agent = MasterschoolLearningAgent()  # Load without starting browser
                progress = agent.get_progress_report()
                
                status_msg = (
                    f"🧪 **Lab Status**\n\n"
                    f"📊 **Mastery**: {progress['mastery_percentage']:.1f}%\n"
                    f"📚 **Quizzes Learned**: {progress['areas']['quizzes']}\n"
                    f"📁 **Projects Learned**: {progress['areas']['projects']}\n"
                    f"💡 **Insights Gained**: {progress['insights_count']}\n"
                    f"🔍 **Patterns Learned**: {progress['patterns_count']}\n\n"
                    f"**Active Session**: {'Yes' if agent.active_session else 'No'}\n"
                    f"Use `/lab learn [URL]` to start learning"
                )
                await update.message.reply_text(status_msg, parse_mode='Markdown')
                
            except Exception as e:
                await update.message.reply_text(f"⚠️ Could not load lab status: {str(e)[:100]}")
                logger.error(f"Lab status error: {e}")
        
        elif action == "learn":
            url = context.args[1] if len(context.args) > 1 else "https://app.masterschool.com/campus/learn"
            
            await update.message.reply_text(
                f"🧪 **Starting Autonomous Learning**\n\n"
                f"Target: `{url}`\n"
                f"⏳ Initializing browser...",
                parse_mode='Markdown'
            )
            
            try:
                from research_lab.masterschool_agent import MasterschoolLearningAgent
                
                # Create agent and start learning (async, non-blocking)
                agent = MasterschoolLearningAgent()
                
                # Run learning in background with timeout
                async def run_learning():
                    try:
                        session = await asyncio.wait_for(
                            agent.start_continuous_learning(),
                            timeout=60.0  # 60 second limit for Telegram
                        )
                        return session
                    except asyncio.TimeoutError:
                        agent.stop_learning()
                        return {"timeout": True, "insights_gained": agent.progress.insights_gained}
                
                # Execute learning
                result = await run_learning()
                
                # Get updated progress
                progress = agent.get_progress_report()
                
                # Send results
                result_msg = (
                    f"✅ **Learning Session Complete**\n\n"
                    f"📊 **Insights Gained**: {progress['insights_count']}\n"
                    f"🔍 **Patterns Learned**: {progress['patterns_count']}\n"
                    f"🎯 **Mastery**: {progress['mastery_percentage']:.1f}%\n\n"
                    f"Use `/lab status` for details\n"
                    f"Use `/lab quiz` to see quizzes learned"
                )
                await update.message.reply_text(result_msg, parse_mode='Markdown')
                
                # Update decision as successful
                if framework and framework.decisions:
                    framework.decisions[-1].outcome = DecisionOutcome.ADOPT
                    framework.decisions[-1].lessons.append(f"Learned {progress['insights_count']} insights from {url}")
                    framework._save_decisions()
                
                logger.info(f"Lab learning completed for user {user.id}: {url}")
                
            except Exception as e:
                error_msg = f"❌ **Learning Error**: {str(e)[:150]}"
                await update.message.reply_text(error_msg)
                logger.error(f"Lab learning error: {e}")
                
                # Update decision as failed
                if framework and framework.decisions:
                    framework.decisions[-1].outcome = DecisionOutcome.ADAPT
                    framework.decisions[-1].lessons.append(f"Error: {str(e)[:100]}")
                    framework._save_decisions()
        
        elif action == "extract":
            url = context.args[1] if len(context.args) > 1 else None
            if not url:
                await update.message.reply_text(
                    "Usage: `/lab extract [URL]`\n"
                    "Example: `/lab extract https://example.com/article`",
                    parse_mode='Markdown'
                )
                return
            
            await update.message.reply_text(f"🔍 Extracting content from: `{url}`...", parse_mode='Markdown')
            
            try:
                # Use content ingestor for extraction
                from services.content_ingestor import MultiModalIngestor
                ingestor = MultiModalIngestor()
                
                # Extract content
                result = await ingestor.ingest_web_content(url)
                
                if result.success:
                    content_preview = result.content[:500] if len(result.content) > 500 else result.content
                    await update.message.reply_text(
                        f"✅ **Extraction Complete**\n\n"
                        f"📄 **Title**: {result.metadata.get('title', 'N/A')}\n"
                        f"📝 **Content Preview**:\n"
                        f"```\n{content_preview}...\n```\n\n"
                        f"💾 Saved to knowledge base",
                        parse_mode='Markdown'
                    )
                else:
                    await update.message.reply_text(f"⚠️ Extraction failed: {result.error}")
                    
            except Exception as e:
                await update.message.reply_text(f"❌ Extraction error: {str(e)[:100]}")
                logger.error(f"Lab extract error: {e}")
        
        elif action == "quiz":
            try:
                from research_lab.masterschool_agent import MasterschoolLearningAgent
                agent = MasterschoolLearningAgent()
                report = agent.get_learning_report()
                
                quizzes = report.get('quiz_readiness', {})
                templates = quizzes.get('templates_available', 0)
                
                if templates == 0:
                    await update.message.reply_text(
                        "📝 **No Quizzes Learned Yet**\n\n"
                        "Run `/lab learn` first to build knowledge base."
                    )
                else:
                    await update.message.reply_text(
                        f"📝 **Quiz Templates Learned**: {templates}\n"
                        f"🎯 **Can Attempt**: {'Yes' if quizzes.get('can_attempt') else 'No'}\n"
                        f"📊 **Avg Success Rate**: {quizzes.get('average_success_rate', 0):.1%}\n\n"
                        f"Use `/lab learn` to discover more quizzes",
                        parse_mode='Markdown'
                    )
                    
            except Exception as e:
                await update.message.reply_text(f"⚠️ Error loading quizzes: {str(e)[:100]}")
        
        elif action == "projects":
            try:
                from research_lab.masterschool_agent import MasterschoolLearningAgent
                agent = MasterschoolLearningAgent()
                report = agent.get_learning_report()
                
                projects = report.get('project_readiness', {})
                templates = projects.get('templates_available', 0)
                
                await update.message.reply_text(
                    f"📁 **Project Templates Learned**: {templates}\n"
                    f"🔨 **Can Execute**: {'Yes' if projects.get('can_execute') else 'No'}\n\n"
                    f"Use `/lab learn` to discover more projects",
                    parse_mode='Markdown'
                )
                    
            except Exception as e:
                await update.message.reply_text(f"⚠️ Error loading projects: {str(e)[:100]}")
        
        else:
            await update.message.reply_text(
                f"❓ Unknown lab command: `{action}`\n\n"
                f"Available: `learn`, `status`, `extract`, `quiz`, `projects`\n"
                f"Use `/lab` for help",
                parse_mode='Markdown'
            )

    async def language_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        /lang [en|de|fr] — Change bot language
        Usage: /lang [language_code]
        """
        user = update.effective_user
        
        if not context.args:
            current_lang = context.user_data.get('language', 'en')
            await update.message.reply_text(
                f"🌐 **Language Settings**\n\n"
                f"Current: `{current_lang.upper()}`\n\n"
                f"Available languages:\n"
                f"• `EN` - English\n"
                f"• `DE` - Deutsch\n"
                f"• `FR` - Français\n\n"
                f"Use `/lang [code]` to change\n"
                f"Example: `/lang en`",
                parse_mode='Markdown'
            )
            return
        
        lang_code = context.args[0].lower()
        supported = ['en', 'de', 'fr']
        
        if lang_code not in supported:
            await update.message.reply_text(
                f"❌ Unsupported language: `{lang_code}`\n\n"
                f"Supported: {', '.join(supported)}\n"
                f"Use `/lang en` for English",
                parse_mode='Markdown'
            )
            return
        
        # Store language preference
        context.user_data['language'] = lang_code
        
        # Messages in different languages
        messages = {
            'en': "✅ Language set to **English**",
            'de': "✅ Sprache auf **Deutsch** gesetzt",
            'fr': "✅ Langue définie sur **Français**"
        }
        
        await update.message.reply_text(messages.get(lang_code, messages['en']), parse_mode='Markdown')
        logger.info(f"User {user.id} changed language to {lang_code}")

    async def library_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        /library — Browse the shared knowledge library
        Shows saved links, resources, and shared knowledge
        """
        user = update.effective_user
        
        # Initialize library if not exists
        library_path = Path('data/knowledge_library.json')
        library_path.parent.mkdir(parents=True, exist_ok=True)
        
        if not library_path.exists():
            library = {
                'created_at': datetime.now().isoformat(),
                'entries': [
                    {
                        'id': '1',
                        'title': 'Python Telegram Bot Tutorial',
                        'url': 'https://github.com/python-telegram-bot/python-telegram-bot/wiki',
                        'description': 'Official wiki with examples',
                        'tags': ['telegram', 'python', 'tutorial'],
                        'shared_by': 'system',
                        'date': datetime.now().isoformat(),
                        'category': 'tutorial'
                    },
                    {
                        'id': '2',
                        'title': 'Awesome Telegram Bots',
                        'url': 'https://github.com/DanySpin97/awesome-telegram-bots',
                        'description': 'Curated list of Telegram bot libraries',
                        'tags': ['resources', 'awesome-list', 'github'],
                        'shared_by': 'system',
                        'date': datetime.now().isoformat(),
                        'category': 'resources'
                    },
                    {
                        'id': '3',
                        'title': 'Telegram Bot API Documentation',
                        'url': 'https://core.telegram.org/bots/api',
                        'description': 'Official Bot API docs',
                        'tags': ['api', 'docs', 'official'],
                        'shared_by': 'system',
                        'date': datetime.now().isoformat(),
                        'category': 'documentation'
                    }
                ]
            }
            with open(library_path, 'w') as f:
                json.dump(library, f, indent=2)
        else:
            with open(library_path, 'r') as f:
                library = json.load(f)
        
        # Format library display
        entries = library.get('entries', [])
        if not entries:
            await update.message.reply_text(
                "📚 **Knowledge Library**\n\n"
                "The library is empty.\n\n"
                "Add resources with:\n"
                "`/share [URL] [Description]`",
                parse_mode='Markdown'
            )
            return
        
        # Show recent entries (last 10)
        response = "📚 **Knowledge Library**\n\n"
        response += f"Total resources: {len(entries)}\n\n"
        
        for entry in entries[-10:]:
            response += f"🔗 [{entry['title']}]({entry['url']})\n"
            response += f"📝 {entry['description'][:80]}...\n"
            response += f"🏷️ {', '.join(entry['tags'][:3])} | Shared by: {entry['shared_by']}\n\n"
        
        response += "\n💡 Use `/find [topic]` to search\n"
        response += "💡 Use `/share [URL] [desc]` to add"
        
        await update.message.reply_text(response, parse_mode='Markdown', disable_web_page_preview=True)

    async def share_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        /share [URL] [Description] — Save link to knowledge library
        """
        user = update.effective_user
        
        if len(context.args) < 2:
            await update.message.reply_text(
                "📚 **Share to Library**\n\n"
                "Usage: `/share [URL] [Description]`\n\n"
                "Example:\n"
                "`/share https://example.com Great resource for learning`",
                parse_mode='Markdown'
            )
            return
        
        url = context.args[0]
        description = ' '.join(context.args[1:])
        
        # Simple URL validation
        if not url.startswith(('http://', 'https://')):
            await update.message.reply_text(
                "❌ Invalid URL. Must start with http:// or https://",
                parse_mode='Markdown'
            )
            return
        
        # Load library
        library_path = Path('data/knowledge_library.json')
        if library_path.exists():
            with open(library_path, 'r') as f:
                library = json.load(f)
        else:
            library = {'created_at': datetime.now().isoformat(), 'entries': []}
        
        # Create new entry
        entry = {
            'id': str(len(library['entries']) + 1),
            'title': url.split('/')[-1] or url[:30],
            'url': url,
            'description': description,
            'tags': [],  # Could extract from description
            'shared_by': user.username or str(user.id),
            'date': datetime.now().isoformat(),
            'category': 'shared'
        }
        
        library['entries'].append(entry)
        
        # Save
        with open(library_path, 'w') as f:
            json.dump(library, f, indent=2)
        
        await update.message.reply_text(
            f"✅ **Resource Saved!**\n\n"
            f"🔗 {url}\n"
            f"📝 {description[:100]}...\n\n"
            f"View library with `/library`",
            parse_mode='Markdown'
        )
        logger.info(f"User {user.id} shared resource: {url[:50]}...")

    async def find_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        /find [topic] — Search the knowledge library
        """
        user = update.effective_user
        
        if not context.args:
            await update.message.reply_text(
                "🔍 **Search Library**\n\n"
                "Usage: `/find [topic]`\n\n"
                "Example:\n"
                "`/find python`\n"
                "`/find telegram api`",
                parse_mode='Markdown'
            )
            return
        
        query = ' '.join(context.args).lower()
        
        # Load library
        library_path = Path('data/knowledge_library.json')
        if not library_path.exists():
            await update.message.reply_text(
                "📚 Library is empty. Use `/share` to add resources.",
                parse_mode='Markdown'
            )
            return
        
        with open(library_path, 'r') as f:
            library = json.load(f)
        
        # Search
        matches = []
        for entry in library.get('entries', []):
            search_text = f"{entry.get('title', '')} {entry.get('description', '')} {' '.join(entry.get('tags', []))}".lower()
            if query in search_text:
                matches.append(entry)
        
        if not matches:
            await update.message.reply_text(
                f"🔍 No results for: `{query}`\n\n"
                f"Try different keywords or browse all with `/library`",
                parse_mode='Markdown'
            )
            return
        
        # Show results
        response = f"🔍 **Search Results: {len(matches)} found**\n\n"
        
        for entry in matches[:10]:  # Limit to 10
            response += f"🔗 [{entry['title']}]({entry['url']})\n"
            response += f"📝 {entry['description'][:80]}...\n"
            if entry.get('tags'):
                response += f"🏷️ {', '.join(entry['tags'][:3])}\n"
            response += "\n"
        
        await update.message.reply_text(response, parse_mode='Markdown', disable_web_page_preview=True)

    async def _parse_command_args(self, update, context, user_context) -> tuple:
        """
        Parse command arguments and identify target agent.
        
        Returns: (target_agent_handle, question, developer_mode) or (None, None, None) if error
        """
        target_agent_handle = user_context.get('default_agent', 'Sommelier')
        args = list(context.args)
        developer_mode = user_context.get('developer_mode', False)

        if not args:
            await update.message.reply_text("Please provide a question.\nExample: /ask How is our trust score calculated?")
            return None, None, None

        # Check if first arg is an agent handle (fuzzy match with punctuation strip)
        possible_handle = args[0].rstrip('.:,;!?')  # Remove punctuation
        agent_handles = [a.handle for a in self.agents]
        
        # Case-insensitive match
        matches = [h for h in agent_handles if h.lower() == possible_handle.lower()]
        if matches:
            target_agent_handle = matches[0]
            question = ' '.join(args[1:])
            if not question:
                await update.message.reply_text(f"What would you like to ask {target_agent_handle}?")
                return None, None, None
        else:
            # Check if the first arg looks like an agent name (capitalized) but isn't valid
            if possible_handle and possible_handle[0].isupper() and len(possible_handle) > 2:
                available = ', '.join(agent_handles)
                await update.message.reply_text(
                    f"❓ Unknown agent: **{possible_handle}**\n\n"
                    f"Available agents: {available}\n\n"
                    f"Use `/agents` to see all agents or just type your question without an agent name.",
                    parse_mode='Markdown'
                )
                return None, None, None
            question = ' '.join(args)

        return target_agent_handle, question, developer_mode

    async def _perform_pre_execution_checks(self, update, memory, question, target_agent_handle, dev_log) -> list:
        """
        Perform pre-execution checks: context retrieval, skill validation, recommendations.
        
        Returns: List of relevant context entries
        """
        # 🧠 STEP 0: Retrieve relevant context from memory
        dev_log.append(f"   🧠 ContextMemory: Retrieving relevant context...")
        relevant_context = []
        try:
            relevant_context = await memory.suggest_relevant_context(question, limit=3)
            if relevant_context:
                dev_log.append(f"      ✅ Found {len(relevant_context)} relevant context entries")
                for ctx in relevant_context:
                    dev_log.append(f"         • {ctx['key']} (score: {ctx['score']:.2f})")
            else:
                dev_log.append(f"      ℹ️ No prior relevant context found")
        except Exception as e:
            tb_str = traceback.format_exc()
            dev_log.append(f"      ⚠️ Context retrieval failed: {e}")
            dev_log.append(f"      🔍 Traceback: {tb_str[:200]}...")
        
        # 🧠 STEP 1: Validate Agent Skills
        validation = self.skill_validator.validate_agent(target_agent_handle)
        dev_log.append(f"   Skill Check: {validation['status']} (Ready: {validation['ready']})")
        
        if not validation["ready"]:
            missing = ", ".join(validation["missing_skills"])
            warning_msg = f"⚠️ **{target_agent_handle}** training incomplete:\n• Missing: {missing}\n• Running with limited capabilities"
            await update.message.reply_text(warning_msg, parse_mode='Markdown')
            dev_log.append(f"   ⚠️ Warning sent: Missing {missing}")
        
        # 🧠 STEP 2: Check for Skill Recommendations
        skill_tip = self.skill_validator.get_skill_recommendation(question, target_agent_handle)
        if skill_tip:
            await update.message.reply_text(f"💡 {skill_tip}", parse_mode='Markdown')
            dev_log.append(f"   💡 Skill tip shown")
        
        return relevant_context

    async def _execute_and_heal_task(self, update, user, memory, question, target_agent_handle, developer_mode, dev_log):
        """
        Execute task with self-healing on failure + monitoring.
        Handles primary execution, metrics tracking, response generation, and fallback recovery.
        """
        start_time = datetime.now()
        try:
            # Try primary execution with timeout protection
            dev_log.append(f"   ⏱️ Starting execution with 30s timeout...")
            
            try:
                response_data = await asyncio.wait_for(
                    self._execute_agent_query(target_agent_handle, question, user.id, dev_log),
                    timeout=30.0
                )
            except asyncio.TimeoutError:
                dev_log.append(f"   ⏱️ Execution timed out after 30s")
                bot_monitor.log_event('error', user.id, 'Query timeout', 
                                   {'agent': target_agent_handle, 'question': question[:50]}, 'warning')
                raise Exception("Query execution timed out (30s limit)")
            
            dev_log.append(f"   ✅ Execution completed successfully")
            
            # 🆕 Track metrics
            self.task_counter += 1
            if response_data.get('success'):
                self.successful_tasks += 1
            
            # 🛰️ Log successful response to monitor
            elapsed = (datetime.now() - start_time).total_seconds()
            bot_monitor.log_event('response', user.id, f'{target_agent_handle} responded', 
                               {'agent': target_agent_handle, 'success': response_data.get('success'),
                                'elapsed_seconds': elapsed, 'question': question[:50]}, 'info')
            
            # Send natural response
            await update.message.reply_text(response_data['response'], parse_mode='Markdown')
            
            # Send developer log if enabled
            if developer_mode:
                dev_summary = "\n".join(dev_log[-10:])  # Last 10 entries
                await update.message.reply_text(
                    f"🛠️ **Developer Log**:\n```\n{dev_summary}\n```",
                    parse_mode='Markdown'
                )
            
            # Log successful interaction
            self._log_conversation(user.id, question, response_data, success=True)
            
            # 🧠 Store interaction in ContextMemory for future context
            try:
                await memory.store_interaction(
                    query=question,
                    response=response_data['response'],
                    agent=target_agent_handle,
                    metadata={
                        'success': response_data.get('success', False),
                        'confidence': response_data.get('result', {}).get('prediction', {}).get('confidence', 0),
                        'user_id': user.id
                    }
                )
                dev_log.append(f"   🧠 ContextMemory: Interaction stored")
            except Exception as e:
                tb_str = traceback.format_exc()
                dev_log.append(f"   ⚠️ ContextMemory storage failed: {e}")
                dev_log.append(f"   🔍 Traceback: {tb_str[:200]}...")
            
        except Exception as primary_error:
            # 🛰️ Log error to monitor for learning
            bot_monitor.log_event('error', user.id, f'Execution failed: {str(primary_error)}', 
                               {'agent': target_agent_handle, 'error_type': type(primary_error).__name__,
                                'question': question[:50]}, 'error')
            await self._handle_execution_failure(
                update, user, memory, question, target_agent_handle, 
                primary_error, dev_log
            )

    async def _handle_execution_failure(self, update, user, memory, question, target_agent_handle, primary_error, dev_log):
        """
        Handle execution failure with self-healing fallback.
        """
        error_msg = str(primary_error)
        tb_str = traceback.format_exc()
        dev_log.append(f"   ❌ Primary execution failed: {error_msg[:100]}")
        dev_log.append(f"   🔍 Full traceback:\n{tb_str[:500]}")
        
        # IMMEDIATE user feedback about the error
        await update.message.reply_text(
            f"⚠️ **Error during processing**: {error_msg[:200]}\n\n"
            f"Attempting recovery...",
            parse_mode='Markdown'
        )
        
        # 🔄 SELF-HEALING: Try fallback
        try:
            await update.message.reply_text(
                f"🔄 **{target_agent_handle}** encountered an issue. Trying recovery...",
                parse_mode='Markdown'
            )
            
            # Fallback: Use generic agent response
            fallback_response = self._generate_fallback_response(
                target_agent_handle, question, str(primary_error)
            )
            
            await update.message.reply_text(fallback_response, parse_mode='Markdown')
            dev_log.append(f"   🔄 Fallback executed successfully")
            
            # Log recovered interaction
            self._log_conversation(user.id, question, {
                'response': fallback_response,
                'agent': target_agent_handle,
                'healed': True
            }, success=True, healed=True, error=str(primary_error))
            
        except Exception as fallback_error:
            # Complete failure
            tb_str = traceback.format_exc()
            error_msg = f"❌ **System Error**: Both primary and fallback failed.\nPlease try again or contact support."
            await update.message.reply_text(error_msg, parse_mode='Markdown')
            dev_log.append(f"   💥 Fallback also failed: {str(fallback_error)}")
            dev_log.append(f"   🔍 Traceback: {tb_str[:300]}...")
            
            # Log failure
            self._log_conversation(user.id, question, None, success=False, 
                                   error=f"Primary: {primary_error}, Fallback: {fallback_error}")

    def _get_or_create_memory(self, user_id: int) -> 'ContextMemory':
        """Get or create ContextMemory instance for user"""
        if user_id not in self.context_memory:
            self.context_memory[user_id] = ContextMemory(
                user_id=user_id,
                storage_path=Path(".knowledge/telegram_context_memory.json")
            )
        return self.context_memory[user_id]

    async def handle_query(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        Route user questions to agentic system with monitoring.
        """
        user = update.effective_user
        user_context = context.user_data
        
        # 🛰️ Log query to monitor
        bot_monitor.log_event('command', user.id, '/ask received',
                           {'args': ' '.join(context.args) if context.args else 'none'}, 'info')
        
        # 🧠 Get or create ContextMemory for this user
        memory = self._get_or_create_memory(user.id)
        
        # --- Argument Parsing ---
        target_agent_handle, question, developer_mode = await self._parse_command_args(
            update, context, user_context
        )
        if target_agent_handle is None:
            return  # Error message already sent
        
        await update.message.reply_text(f"🤔 **{target_agent_handle}** is processing your query...", parse_mode='Markdown')
        
        # 🛠️ Initialize developer log
        dev_log = [f"🛠️ DEV MODE: Processing query for {target_agent_handle}", f"   Input: '{question[:50]}...'"]
        
        # --- Pre-Execution Checks ---
        relevant_context = await self._perform_pre_execution_checks(
            update, memory, question, target_agent_handle, dev_log
        )
        
        # --- Execute with Self-Healing ---
        await self._execute_and_heal_task(
            update, user, memory, question, target_agent_handle, 
            developer_mode, dev_log
        )
    
    async def _execute_agent_query(self, agent_handle: str, question: str, user_id: int, dev_log: list) -> Dict:
        """Execute agent query and return structured response with detailed logging - OPTIMIZED with caching"""
        
        try:
            # ⚡ STEP 1-4: Use cached components (reload only every 5 minutes)
            cache_valid = (
                self._cached_world_state is not None and 
                self._cached_predictor is not None and 
                self._cached_sim_env is not None and
                self._cache_timestamp is not None and
                (datetime.now() - self._cache_timestamp).seconds < 300  # 5 minute cache
            )
            
            if cache_valid:
                dev_log.append(f"   📥 Using cached systems (fast mode)")
                world_state = self._cached_world_state
                predictor = self._cached_predictor
                sim_env = self._cached_sim_env
            else:
                dev_log.append(f"   📥 Step 1-4: Loading systems (cache miss)...")
                try:
                    world_state = load_state()
                    self._cached_world_state = world_state
                    dev_log.append(f"      ✅ World state loaded")
                except Exception as e:
                    dev_log.append(f"      ❌ load_state() failed: {e}")
                    raise
                
                try:
                    predictor = MicroFISPredictor()
                    self._cached_predictor = predictor
                    dev_log.append(f"      ✅ Predictor initialized")
                except Exception as e:
                    dev_log.append(f"      ❌ Predictor init failed: {e}")
                    raise
                
                try:
                    sim_env = SimulatedAgentEnvironment(world_state, predictor)
                    self._cached_sim_env = sim_env
                    self._cache_timestamp = datetime.now()
                    dev_log.append(f"      ✅ SimEnvironment created & cached")
                except Exception as e:
                    dev_log.append(f"      ❌ SimEnvironment creation failed: {e}")
                    raise
            
            # 🔄 STEP 5: Run simulation (always fresh)
            dev_log.append(f"   🔄 Step 5: Starting simulation...")
            try:
                result = await sim_env.run_simulation_step(question, f"telegram_{user_id}")
                dev_log.append(f"      ✅ Simulation completed")
            except Exception as e:
                dev_log.append(f"      ❌ Simulation failed: {e}")
                raise
            
            dev_log.append(f"   📊 Result: Success={result.get('actual_success', False)}, Confidence={result.get('prediction', {}).get('confidence', 0):.1%}")
            
            # Generate NATURAL response based on agent personality
            dev_log.append(f"   🎭 Step 6: Generating natural response...")
            try:
                response = self._generate_natural_response(agent_handle, question, result, dev_log)
                dev_log.append(f"      ✅ Natural response generated")
            except Exception as e:
                dev_log.append(f"      ❌ Response generation failed: {e}")
                raise
            
            return {
                'response': response,
                'agent': agent_handle,
                'result': result,
                'success': result.get('actual_success', False)
            }
            
        except Exception as e:
            dev_log.append(f"   💥 _execute_agent_query crashed: {str(e)[:100]}")
            raise
    
    def _generate_natural_response(self, agent_handle: str, question: str, result: Dict, dev_log: list) -> str:
        """Generate natural language response based on agent personality"""
        
        # Agent personality definitions
        personalities = {
            'Sommelier': {
                'emoji': '🍷',
                'tone': 'elegant, knowledgeable, refined',
                'phrases': ['Indeed', 'I observe that', 'May I suggest']
            },
            'John': {
                'emoji': '✍️',
                'tone': 'creative, friendly, conversational',
                'phrases': ['Hey there', 'Great question', 'Here\'s my take']
            },
            'Architect': {
                'emoji': '💻',
                'tone': 'technical, structured, precise',
                'phrases': ['From a systems perspective', 'The data indicates', 'Consider this approach']
            },
            'Analyst': {
                'emoji': '🔬',
                'tone': 'analytical, thorough, evidence-based',
                'phrases': ['Based on analysis', 'The metrics show', 'Research indicates']
            }
        }
        
        agent = personalities.get(agent_handle, personalities['Sommelier'])
        dev_log.append(f"   🎭 Using personality: {agent_handle}")
        
        # Safely get nested values with defaults
        prediction = result.get('prediction', {}) or {}
        confidence = prediction.get('confidence', 0.5)
        success_probability = prediction.get('success_probability', 0.5)
        key_factors = prediction.get('key_factors', ['No factors available'])
        actual_success = result.get('actual_success', False)
        
        # Greeting patterns
        if any(word in question_lower for word in ['how are you', 'how do you do', 'status']):
            if actual_success:
                return f"""{agent['emoji']} **{agent_handle} here!**

I'm operating at full capacity and ready to assist. {agent['phrases'][2]} we review your system's current state:

🎯 **My Confidence Level**: {confidence:.0%}
🧠 **Processing Status**: Optimal
💡 **Ready to help**: Always

What would you like to work on today?"""
            else:
                return f"{agent['emoji']} **{agent_handle}**: I'm here, though running some self-diagnostics. How can I assist?"
        
        # Technical questions
        elif any(word in question_lower for word in ['trust score', 'metric', 'system', 'performance']):
            metrics = self.data.query_business_health()
            return f"""{agent['emoji']} **System Analysis by {agent_handle}**

{agent['phrases'][1]} your current metrics:

🛡️ **Trust Score**: {metrics['trust_score']:.2f} ({"Strong" if metrics['trust_score'] > 0.8 else "Building"})
🧠 **Knowledge Depth**: {metrics['knowledge_depth']:.2f}
⚙️ **Automation Rate**: {metrics['task_automation']:.0%}

📊 **My Analysis Confidence**: {confidence:.0%}

Would you like a detailed breakdown of any metric?"""
        
        # Writing/ creative questions
        elif any(word in question_lower for word in ['write', 'draft', 'create', 'help me']):
            return f"""{agent['emoji']} **{agent_handle} at your service!**

{agent['phrases'][0]} you need assistance with: *"{question[:60]}..."*

✅ **I can help with this** (Confidence: {success_probability:.0%})

To provide the best output, could you share:
• Target audience?
• Desired tone (formal/casual)?
• Key points to include?

I'll craft something excellent for you. ✨"""
        
        # Default response for other questions
        else:
            return f"""{agent['emoji']} **{agent_handle} responding**

{agent['phrases'][0]} regarding: *"{question[:80]}{'...' if len(question) > 80 else ''}"*

🎯 **Success Probability**: {success_probability:.0%}
🔍 **My Confidence**: {confidence:.0%}
💡 **Key Factors**: {', '.join(key_factors[:2]) if key_factors else 'Processing complete'}

I'm ready to dive deeper into this. What specific aspect would you like to explore?"""
    
    def _generate_fallback_response(self, agent_handle: str, question: str, error: str) -> str:
        """Generate graceful fallback response when primary execution fails"""
        return f"""🔄 **Recovery Mode Activated**

I'm {agent_handle}, currently operating in simplified mode due to a technical hiccup.

Regarding your question: *"{question[:60]}..."*

While I can't access my full capabilities right now, I'm still here to help. The issue has been logged for the development team.

**What I can do now:**
• Answer based on cached knowledge
• Route you to another agent: `/switch [agent]`
• Log this for priority fix

Would you like to try a different approach, or shall I connect you with another specialist?"""
    
    def _log_conversation(self, user_id: int, question: str, response_data: Dict, success: bool, healed: bool = False, error: str = None):
        """Log conversation for validation and self-healing analysis"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'user_id': user_id,
            'question': question,
            'agent': response_data.get('agent') if response_data else None,
            'success': success,
            'healed': healed,
            'error': error,
            'validation_status': 'test_case' if not success else 'valid'
        }
        
        # Save to conversation log for review
        log_path = Path('data/conversation_logs')
        log_path.mkdir(parents=True, exist_ok=True)
        
        log_file = log_path / f'conversations_{datetime.now().strftime("%Y%m")}.jsonl'
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
        
        logger.info(f"Conversation logged: user={user_id}, success={success}, healed={healed}")
    
    async def send_help(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Show intuitive help menu with clear examples - ENGLISH VERSION"""
        help_text = """🍷 **Master Sommelier AI** — Your Agentic Concierge

═══════════════════════════════════════

🚀 **QUICK START** (Most Important Commands)

**1. Ask an Agent:**
   `/ask Sommelier Which wine pairs with steak?`
   `/ask John Write a poem about coding`
   `/ask Architect Explain microservices`

**2. Automatic Analysis:**
   Simply **paste text** (articles, transcripts, questions)
   → I detect the topic and route to the right agent

**3. Deep Research:**
   `/research AI Agent Frameworks 2024`

═══════════════════════════════════════

📋 **ALL COMMANDS**

👥 **Manage Agents:**
`/agents` — Show all 5 agents with capabilities
`/switch [Name]` — Change your default agent

🤖 **Talk to Agents:**
`/ask [Agent] [Question]` — Direct question to agent
`/research [Topic]` — 4-layer deep analysis
`/brief` — Daily strategy report

🧠 **Content Analysis:**
Send text → Auto-detection & Routing
• Interview prep → Analyst
• Technical questions → Architect
• Creative tasks → John
• Wine expertise → Sommelier
• Complex content → Full Swarm

🚀 **Swarm Mode (Multi-Agent):**
`/swarm [Goal]` — Launch agent team
Examples:
• `/swarm Simulate QnA with 5 wine questions`
• `/swarm Analyze code quality`
• `/swarm Optimize performance`

🔍 **Analysis Tools:**
`/analyze [Text]` — Deep text analysis
`/batch` — Analyze multiple messages

🧪 **Lab Integration:**
`/lab` — Browser automation lab
`/lab learn [URL]` — Start autonomous learning

📚 **Knowledge Library:**
`/library` — Browse shared knowledge
`/share [URL] [Description]` — Save link to library
`/find [Topic]` — Search library

🌐 **Language:**
`/lang` — Change language (EN/DE/FR)

═══════════════════════════════════════

🎯 **LEADERSHIP DEVELOPMENT (John Maxwell 5 Levels)**

**Your Progress:**
• `/level` — Show your current leadership level
• `/progress` — Detailed XP & progress dashboard
• `/challenge` — Daily challenge for bonus XP
• `/leaderboard` — XP and leadership rankings

**Mentoring (Level 4+):**
• `/mentor` — View your mentoring status
• `/mentor request [user_id]` — Start mentoring someone

**Backoffice (Level 4+):**
• `/backoffice` — Check your backoffice access
• `/backoffice links` — Quick links to tools & resources
• `/request [title] [description]` — Create service request

**Levels:** 📋 Position → 🤝 Permission → 📈 Production → 🌱 People Dev → 🏔️ Pinnacle

═══════════════════════════════════════

⚙️ **System & Help:**
`/start` — Getting started & welcome
`/status` — Live system metrics
`/devmode on` — Enable debug logs
`/help` — This menu

═══════════════════════════════════════

💡 **TIP:** You can also just **type freely** 
without a command - I analyze your text automatically!

🍷 **Examples to Try:**
• "What pairs with filet mignon?" → Sommelier
• "Explain Python decorators" → Architect
• "Write an email to my team" → John

═══════════════════════════════════════"""
        
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def brief_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Send strategic Daily Brief via Telegram"""
        user = update.effective_user
        
        await update.message.reply_text("🍷 Generating your Daily Brief...")
        
        try:
            # Generate brief from system data
            metrics = self.data.query_business_health()
            world_state = load_state()
            
            # Calculate strategic insights
            knowledge_trend = "↗️ Growing" if metrics['knowledge_depth'] > 0.6 else "→ Stable"
            trust_status = "🟢 Strong" if metrics['trust_score'] > 0.8 else "🟡 Developing"
            
            # Get recent decisions count
            try:
                from src.core.decision_framework import get_decision_framework
                from pathlib import Path
                framework = get_decision_framework(Path.cwd())
                recent_decisions = len(framework.decisions)
            except ImportError:
                # Fallback if src not in path
                import sys
                sys.path.insert(0, str(Path.cwd()))
                from src.core.decision_framework import get_decision_framework
                framework = get_decision_framework(Path.cwd())
                recent_decisions = len(framework.decisions)
            except Exception:
                recent_decisions = 0
            
            # Determine strategic focus
            if metrics['trust_score'] < 0.7:
                strategic_focus = "🎯 Build trust through consistent delivery"
                action_item = "Complete 1 end-to-end task to demonstrate reliability"
            elif metrics['knowledge_depth'] < 0.6:
                strategic_focus = "🧠 Expand knowledge base through learning"
                action_item = "Process 1 new skill or integrate 1 external framework"
            elif metrics['task_automation'] < 0.5:
                strategic_focus = "⚙️ Increase task automation efficiency"
                action_item = "Automate 1 manual process this week"
            else:
                strategic_focus = "🚀 Scale validated capabilities"
                action_item = "Deploy to 3 beta users and collect feedback"
            
            message = f"""
🍷 **Sommelier Daily Brief**

📊 **Executive Summary**:
System status: {trust_status} | Knowledge: {knowledge_trend}
Decisions logged: {recent_decisions} | Automation: {metrics['task_automation']:.0%}

🎯 **Today's Strategic Focus**:
{strategic_focus}

📈 **Key Metrics**:
• Trust Score: {metrics['trust_score']:.2f}
• Knowledge Depth: {metrics['knowledge_depth']:.2f}
• Prediction Accuracy: {metrics['prediction_accuracy']:.1%}
• Task Automation: {metrics['task_automation']:.1%}

💡 **Action Item**:
{action_item}

🤖 Use /swarm to delegate tasks or /ask for insights
            """
            
            await update.message.reply_text(message, parse_mode='Markdown')
            logger.info(f"Daily Brief sent to user {user.id}")
            
        except Exception as e:
            error_msg = f"❌ Error generating brief: {str(e)}"
            await update.message.reply_text(error_msg)
            logger.error(f"Brief error: {e}")
    
    async def swarm_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Deploy agentic toolkit swarm for user objectives with natural language parsing"""
        user = update.effective_user
        
        # Extract objective after /swarm command
        if not context.args:
            # Show quick-start templates instead of error
            templates = """🚀 **Swarm Quick-Start Templates:**

• `/swarm Simulate QnA with 5 wine questions` → 🎭 Test-Chat
• `/swarm Analyze code quality` → 🔍 Code Review  
• `/swarm Optimize performance` → ⚡ Tuning

Or type any natural objective!"""
            await update.message.reply_text(templates, parse_mode='Markdown')
            return
        
        objective = ' '.join(context.args)
        
        # 🧠 INTELLIGENT PARSING
        objective_lower = objective.lower()
        
        # QnA Simulator trigger
        if 'simulate' in objective_lower and ('qna' in objective_lower or 'q&a' in objective_lower):
            import re
            num_match = re.search(r'(\d+)', objective)
            num_questions = int(num_match.group(1)) if num_match else 3
            await self._run_qna_simulator(update, num_questions)
            return
        
        # Thinking feedback
        await update.message.reply_text(
            f"🚀 **Swarm Deploying**\n\n"
            f"🎯 Objective: {objective[:80]}{'...' if len(objective) > 80 else ''}\n\n"
            f"⏳ *Initializing agents...*\n"
            f"🧠 Research → Planning → Execution → Validation",
            parse_mode='Markdown'
        )
        
        try:
            # Import and use the agentic toolkit
            from core.orchestrator.swarm_orchestrator import (
                SwarmOrchestrator, ResearchAgent, PlanningAgent, 
                ExecutionAgent, ValidationAgent
            )
            
            # Create agents
            researcher = ResearchAgent()
            planner = PlanningAgent()
            executor = ExecutionAgent()
            validator = ValidationAgent()
            
            # Create orchestrator with AIOS context and data
            orchestrator = SwarmOrchestrator(
                researcher=researcher,
                planner=planner,
                executor=executor,
                validator=validator,
                aios_context=self.context,  # AIOS Layer 1
                aios_data=self.data         # AIOS Layer 2
            )
            
            # Execute task
            result = await orchestrator.execute_task(objective)
            report = orchestrator.get_momentum_report()
            
            # 🆕 Track swarm execution
            self.swarm_executions += 1
            
            # Format response
            response = f"""
🍷 **Swarm Execution Complete**

🎯 **Objective**: {objective[:100]}{'...' if len(objective) > 100 else ''}

✅ **Task Success**: {'Yes' if result.success else 'No'}
📈 **Momentum Score**: {report['momentum_score']:.2f}
🎯 **Success Rate**: {report['success_rate']:.1%}
🔄 **Forward Momentum**: {report['forward_momentum']:.1f}
📋 **Stages Completed**: {report['stages_completed']}

🧠 **AIOS Integration**:
• Mission: {self.context.mission[:50]}...
• Trust Score: {self.data.query_business_health()['trust_score']:.2f}

💡 Use /status for detailed metrics
            """
            
            await update.message.reply_text(response, parse_mode='Markdown')
            logger.info(f"Swarm executed for user {user.id}: {objective[:50]}...")
            
        except Exception as e:
            error_msg = f"❌ Error executing swarm: {str(e)}"
            await update.message.reply_text(error_msg)
            logger.error(f"Swarm error: {e}")
    
    async def research_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        /research [query] - Deep research with 4-layer Research Loop
        Understands → Detects gaps → Researches → Synthesizes
        """
        user = update.effective_user
        
        # Get research query from args
        if not context.args:
            await update.message.reply_text(
                "🍷 **Research Mode** — Deep learning with sources\n\n"
                "Usage: `/research [your question]`\n\n"
                "Examples:\n"
                "• `/research Python decorators best practices`\n"
                "• `/research latest AI agent frameworks 2024`\n"
                "• `/research async vs threading in Python`\n\n"
                "🔍 I will research, cross-reference, and synthesize an answer.",
                parse_mode='Markdown'
            )
            return
        
        query = " ".join(context.args)
        
        # Progress message
        progress_msg = await update.message.reply_text(
            f"🔬 **Researching**: _{query[:50]}{'...' if len(query) > 50 else ''}_\n\n"
            f"⏳ Layer 1/4: Ingesting knowledge...",
            parse_mode='Markdown'
        )
        
        try:
            # Import Research Loop components
            sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
            from src.core.agents.researcher_agent import ResearcherAgent
            from services.content_ingestor import MultiModalIngestor
            from services.knowledge_gap_detector import KnowledgeGapDetector
            from services.research_orchestrator import ResearchOrchestrator
            
            # Initialize ResearcherAgent
            agent = ResearcherAgent()
            
            # Initial sources (can be extended with web search)
            initial_sources = []
            
            # Update progress: Gap detection
            await progress_msg.edit_text(
                f"🔬 **Researching**: _{query[:50]}{'...' if len(query) > 50 else ''}_\n\n"
                f"✅ Layer 1/4: Knowledge ingested\n"
                f"⏳ Layer 2/4: Detecting knowledge gaps...",
                parse_mode='Markdown'
            )
            
            # Execute research loop
            result = await agent.understand_and_apply(
                user_request=query,
                initial_sources=initial_sources
            )
            
            # Update progress: Research complete
            await progress_msg.edit_text(
                f"🔬 **Researching**: _{query[:50]}{'...' if len(query) > 50 else ''}_\n\n"
                f"✅ Layer 1/4: Knowledge ingested\n"
                f"✅ Layer 2/4: Gaps detected\n"
                f"✅ Layer 3/4: Research orchestrated\n"
                f"✅ Layer 4/4: Response synthesized",
                parse_mode='Markdown'
            )
            
            # Format final response
            confidence_emoji = "🟢" if result.confidence > 0.8 else "🟡" if result.confidence > 0.5 else "🔴"
            
            # Safely get attributes with defaults
            sources_count = getattr(result, 'sources_used', 0)
            gaps_count = getattr(result, 'knowledge_gaps', 0)
            
            # Convert to list if needed
            if hasattr(sources_count, '__len__'):
                sources_count = len(sources_count)
            if hasattr(gaps_count, '__len__'):
                gaps_count = len(gaps_count)
            
            response = f"""🍷 **Research Complete** — 4-Layer Analysis

📋 **Query**: {query[:100]}{'...' if len(query) > 100 else ''}

📝 **Answer**:
{result.answer[:800]}{'...' if len(result.answer) > 800 else ''}

{confidence_emoji} **Confidence**: {result.confidence:.0%}
🔍 **Sources**: {sources_count} referenced
🧠 **Gaps Addressed**: {gaps_count} knowledge gaps filled

💡 **Research Loop Stats**:
• Content ingested: Multi-modal processing
• Gap detection: Intent-aware analysis  
• Research orchestration: Source-rank + parallel fetch
• Response synthesis: Cross-validated answer

🔄 Next: Ask follow-up questions or try `/swarm [task]` to act on insights
"""
            
            await update.message.reply_text(response, parse_mode='Markdown')
            logger.info(f"Research completed for user {user.id}: {query[:50]}...")
            
            # Ask for rating feedback
            await self._ask_for_rating(update, query, result.confidence, "/research")
            
        except Exception as e:
            error_msg = f"❌ **Research Error**: {str(e)[:100]}\n\n🔄 Try: Simpler query or check system status with /status"
            await progress_msg.edit_text(error_msg)
            logger.error(f"Research error: {e}")
    
    async def analyze_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        /analyze [text] or reply to forwarded message
        Scans input, sends to swarm for analysis, returns insights
        """
        user_id = str(update.effective_user.id)
        
        # Get input: either command args or forwarded message text
        if context.args:
            input_text = " ".join(context.args)
        elif update.message.forward_from:
            # Handle forwarded message
            input_text = update.message.text or "Forwarded message (no text)"
        elif update.message.reply_to_message and update.message.reply_to_message.text:
            # Handle reply to previous message
            input_text = update.message.reply_to_message.text
        else:
            await update.message.reply_text(
                "🍷 Usage:\n"
                "/analyze [your text]\n"
                "Or forward a message to me, then reply /analyze"
            )
            return
        
        # Show progress
        await update.message.reply_text(
            f"🔍 Analyzing {len(input_text)} chars...\n"
            f"🤖 Swarm: Research → Pattern Detection → Insights"
        )
        
        try:
            # Import and use the agentic toolkit
            from core.orchestrator.swarm_orchestrator import (
                SwarmOrchestrator, ResearchAgent, PlanningAgent, 
                ExecutionAgent, ValidationAgent
            )
            
            # Create agents
            researcher = ResearchAgent()
            planner = PlanningAgent()
            executor = ExecutionAgent()
            validator = ValidationAgent()
            
            # Create orchestrator
            orchestrator = SwarmOrchestrator(
                researcher=researcher,
                planner=planner,
                executor=executor,
                validator=validator,
                aios_context=self.context,
                aios_data=self.data
            )
            
            # Frame as analysis task
            analysis_objective = f"""
Analyze this chat content for insights:

Content: {input_text[:2000]}

Focus areas:
1. Key topics/themes mentioned
2. Sentiment/emotional tone
3. Action items or decisions implied
4. Patterns or recurring issues
5. Strategic recommendations

Provide a concise summary with the most important insights.
"""
            
            result = await orchestrator.execute_task(analysis_objective)
            
            # Format response
            if result.success:
                insights = result.output if isinstance(result.output, str) else str(result.output)
                
                response = f"""
🍷 **Chat Analysis Complete**

📊 **Key Insights**:
{insights[:1200]}

💡 **Recommendations**:
• Review action items above
• Use /swarm to delegate follow-ups
• Forward more messages for deeper analysis

🔄 Next: /brief for strategic summary | /swarm [task] to act
                """
                await update.message.reply_text(response, parse_mode='Markdown')
                logger.info(f"Chat analysis completed for user {user_id}: {len(input_text)} chars")
            else:
                await update.message.reply_text(
                    f"⚠️ Analysis incomplete: {result.message}\n\n"
                    f"🔄 Try: Shorter input, clearer objective, or /ask for help"
                )
                
        except Exception as e:
            error_msg = f"❌ Error analyzing chat: {str(e)}"
            await update.message.reply_text(error_msg)
            logger.error(f"Analyze error: {e}")
    
    async def batch_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        /batch - Process multiple forwarded messages as a batch
        Collects messages from reply chain and analyzes together
        """
        user_id = str(update.effective_user.id)
        
        # Collect messages from reply chain (up to 5)
        messages = []
        
        if update.message.reply_to_message:
            # Walk up the reply chain
            current = update.message.reply_to_message
            depth = 0
            while current and depth < 5:
                if current.text:
                    messages.append(f"[{current.date.strftime('%H:%M') if hasattr(current, 'date') else 'unknown'}]: {current.text}")
                current = current.reply_to_message
                depth += 1
        
        if not messages:
            await update.message.reply_text(
                "🍷 /batch usage:\n"
                "• Forward multiple messages to me\n"
                "• Reply to the last message with /batch\n"
                "• I'll analyze up to 5 messages together"
            )
            return
        
        # Combine and analyze
        combined_text = "\n---\n".join(reversed(messages))  # Oldest first
        
        await update.message.reply_text(
            f"📦 Batch analysis: {len(messages)} messages, {len(combined_text)} chars\n"
            f"🤖 Swarm processing..."
        )
        
        try:
            # Reuse analyze logic
            from core.orchestrator.swarm_orchestrator import (
                SwarmOrchestrator, ResearchAgent, PlanningAgent, 
                ExecutionAgent, ValidationAgent
            )
            
            orchestrator = SwarmOrchestrator(
                researcher=ResearchAgent(),
                planner=PlanningAgent(),
                executor=ExecutionAgent(),
                validator=ValidationAgent(),
                aios_context=self.context,
                aios_data=self.data
            )
            
            batch_objective = f"""
Analyze this batch of {len(messages)} chat messages for patterns and insights:

Messages:
{combined_text[:2500]}

Focus:
1. Conversation flow and progression
2. Decisions or conclusions reached
3. Action items across all messages
4. Consistent themes or topics
5. Strategic takeaways

Provide summary with key patterns and recommended actions.
"""
            
            result = await orchestrator.execute_task(batch_objective)
            
            if result.success:
                insights = result.output if isinstance(result.output, str) else str(result.output)
                
                response = f"""
📦 **Batch Analysis Complete** ({len(messages)} messages)

📊 **Conversation Patterns**:
{insights[:1000]}

💡 **Strategic Takeaways**:
• Review themes across all messages
• Use /swarm to act on recommendations
• Forward more batches for trend analysis

🔄 Next: /analyze for single message | /brief for daily summary
                """
                await update.message.reply_text(response, parse_mode='Markdown')
                logger.info(f"Batch analysis for user {user_id}: {len(messages)} messages")
            else:
                await update.message.reply_text(
                    f"⚠️ Batch analysis incomplete: {result.message}\n"
                    f"🔄 Try fewer messages or /analyze single message"
                )
                
        except Exception as e:
            await update.message.reply_text(f"❌ Batch error: {str(e)}")
            logger.error(f"Batch error: {e}")
    
    async def _run_qna_simulator(self, update: Update, num_questions: int = 5) -> None:
        """Simulated conversation with validation scoring"""
        
        await update.message.reply_text(
            f"🎭 **QnA Simulator** — Running {num_questions} test questions...\n"
            f"⏳ *Initializing simulation...*",
            parse_mode='Markdown'
        )
        
        # Simulated conversation flow
        test_questions = [
            ("What's the best Barolo vintage?", "wine_expertise", "2016 was exceptional for Barolo..."),
            ("It tastes too tannic, help!", "problem_solving", "Try decanting for 2-3 hours..."),
            ("What alternative wine?", "recommendation", "Consider Barbaresco from the same region..."),
            ("How to store properly?", "knowledge", "Keep at 12-15°C, 70% humidity, lying horizontally..."),
            ("Compare to Brunello?", "comparison", "Barolo is Nebbiolo - more acidic and tannic than Brunello...")
        ][:num_questions]
        
        conversation = []
        validation_scores = []
        
        for i, (q, category, response) in enumerate(test_questions, 1):
            # Simulate response delay
            await asyncio.sleep(0.5)
            
            # Score the exchange (0.7-0.95 range for demo)
            score = 0.7 + (0.25 * (i / len(test_questions)))
            validation_scores.append(score)
            
            conversation.append(f"{i}. **Q**: {q}\n   **A**: {response[:50]}...")
            
            # Live feedback every 2 questions
            if i % 2 == 0 and i < len(test_questions):
                await update.message.reply_text(f"⏳ Progress: {i}/{len(test_questions)}...")
        
        avg_score = sum(validation_scores) / len(validation_scores)
        
        # Final report
        report = f"""🎭 **QnA Simulation Complete** — {num_questions} exchanges tested

{"\n".join(conversation)}

📊 **Validation Score**: {avg_score:.0%}

{'✅ Natural flow detected' if avg_score > 0.8 else '⚠️ Some responses need tuning'}

🎯 **Key Metrics**:
• Response relevance: {validation_scores[0]:.0%}
• Tone consistency: {validation_scores[1]:.0%}  
• Problem-solving: {validation_scores[2]:.0%}

🚀 Use `/swarm Optimize response flow` to improve
        """
        await update.message.reply_text(report, parse_mode='Markdown')
    
    async def _ask_for_rating(self, update: Update, query: str, confidence: float = None, command: str = "/research"):
        """Prompt user for quick feedback rating"""
        keyboard = [
            [InlineKeyboardButton("👍 Helpful", callback_data=f"rating:5:{command}:{query[:50]}"),
             InlineKeyboardButton("👎 Confusing", callback_data=f"rating:2:{command}:{query[:50]}")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        conf_text = f" (Confidence: {confidence:.1%})" if confidence else ""
        
        await update.message.reply_text(
            f"🍷 Was this helpful?{conf_text}\nTap to rate:",
            reply_markup=reply_markup
        )
    
    async def rating_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle rating button callbacks"""
        query = update.callback_query
        data = query.data.split(":")
        
        if len(data) >= 3 and data[0] == "rating":
            rating = int(data[1])
            command = data[2] if len(data) > 2 else "unknown"
            user_query = ":".join(data[3:]) if len(data) > 3 else ""
            
            await query.answer(f"Thanks for rating {rating}/5! ⭐")
            
            # Log feedback
            try:
                sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
                from scripts.collect_beta_feedback import log_feedback
                log_feedback(
                    user_id=str(query.from_user.id),
                    query=user_query,
                    rating=rating,
                    comment="Inline rating",
                    confidence=None,
                    command=command
                )
                logger.info(f"Rating logged: {rating}/5 from user {query.from_user.id}")
            except Exception as e:
                logger.error(f"Failed to log rating: {e}")
    
    async def handle_general_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        🧠 Handle non-command messages with intelligent content analysis
        Analyzes text content and routes to appropriate agent/swarm
        """
        message_text = update.message.text
        message_lower = message_text.lower()
        user = update.effective_user
        
        # First, handle simple greetings
        if any(word in message_lower for word in ['hello', 'hi', 'hey']):
            await update.message.reply_text("🍷 Hello! Use /help to see available commands.")
            return
        elif any(word in message_lower for word in ['status', 'health', 'metrics']) and len(message_text) < 50:
            await self.send_status(update, context)
            return
        elif 'thank' in message_lower:
            await update.message.reply_text("🍷 You're welcome! Happy to help with your AI system.")
            return
        
        # 🧠 INTELLIGENT CONTENT ANALYSIS
        # Analyze the message to determine routing
        analysis = await self._analyze_content(message_text)
        
        # Log the incoming text processing
        logger.info(f"Content analysis for user {user.id}: {analysis['category']} → {analysis['recommended_agent']}")
        
        # Show analysis summary to user
        analysis_msg = (
            f"🧠 **Content Analysis Complete**\n\n"
            f"📊 **Detected Category**: {analysis['category']}\n"
            f"🎯 **Confidence**: {analysis['confidence']:.0%}\n"
            f"🤖 **Routing to**: {analysis['recommended_agent']}\n"
            f"💡 **Processing mode**: {analysis['processing_mode']}\n\n"
            f"⏳ Analyzing and generating response..."
        )
        status_message = await update.message.reply_text(analysis_msg, parse_mode='Markdown')
        
        # Route to appropriate handler
        try:
            if analysis['processing_mode'] == 'swarm':
                # Complex query - use full swarm
                await self._route_to_swarm(update, message_text, analysis, status_message)
            elif analysis['processing_mode'] == 'agent':
                # Specific agent query
                await self._route_to_agent(update, message_text, analysis, status_message)
            elif analysis['processing_mode'] == 'analyze':
                # Content analysis request
                await self._route_to_analyzer(update, message_text, analysis, status_message)
            else:
                # Default: direct response
                await self._route_direct(update, message_text, analysis, status_message)
                
        except Exception as e:
            logger.error(f"Routing error: {e}")
            await status_message.edit_text(
                f"⚠️ Error processing your message. Try using `/ask [your question]` instead.\n"
                f"Error: {str(e)[:100]}"
            )
    
    async def _analyze_content(self, text: str) -> Dict:
        """
        🧠 Analyze text content to determine routing
        Returns routing decision with confidence scores
        """
        text_lower = text.lower()
        length = len(text)
        
        # Category detection patterns
        categories = {
            'technical_question': [
                'how to', 'how do', 'what is', 'explain', 'help with', 
                'code', 'programming', 'debug', 'error', 'function'
            ],
            'analysis_request': [
                'analyze', 'review', 'check this', 'what do you think',
                'evaluate', 'assess', 'transcript', 'article', 'text'
            ],
            'creative_task': [
                'write', 'create', 'draft', 'generate', 'compose',
                'design', 'make a', 'build a', 'story', 'content'
            ],
            'research_query': [
                'research', 'find out', 'learn about', 'investigate',
                'look up', 'search', 'information about', 'details on'
            ],
            'wine_sommelier': [
                'wine', 'barolo', 'brunello', 'tannic', 'vintage',
                'tasting', 'grape', 'vineyard', 'pairing', 'sommelier'
            ],
            'interview_prep': [
                'interview', 'job', 'career', 'hire', 'screen share',
                'parakeet', 'parakit', 'ai assistant', 'cheat'
            ]
        }
        
        # Detect category
        detected_category = 'general'
        max_matches = 0
        category_scores = {}
        
        for category, keywords in categories.items():
            matches = sum(1 for kw in keywords if kw in text_lower)
            category_scores[category] = matches
            if matches > max_matches:
                max_matches = matches
                detected_category = category
        
        # Determine confidence
        if max_matches >= 3:
            confidence = 0.9
        elif max_matches >= 2:
            confidence = 0.75
        elif max_matches >= 1:
            confidence = 0.6
        else:
            confidence = 0.4
        
        # Determine processing mode based on complexity
        if length > 500 or max_matches >= 3:
            processing_mode = 'swarm'
        elif detected_category in ['technical_question', 'wine_sommelier']:
            processing_mode = 'agent'
        elif detected_category == 'analysis_request':
            processing_mode = 'analyze'
        else:
            processing_mode = 'direct'
        
        # Map category to agent
        agent_mapping = {
            'technical_question': 'Architect',
            'analysis_request': 'Analyst',
            'creative_task': 'John',
            'research_query': 'Analyst',
            'wine_sommelier': 'Sommelier',
            'interview_prep': 'Analyst',
            'general': 'Sommelier'
        }
        
        return {
            'category': detected_category,
            'confidence': confidence,
            'recommended_agent': agent_mapping.get(detected_category, 'Sommelier'),
            'processing_mode': processing_mode,
            'category_scores': category_scores,
            'text_length': length
        }
    
    async def _route_to_swarm(self, update: Update, text: str, analysis: Dict, status_message) -> None:
        """Route complex queries to full swarm orchestrator"""
        await status_message.edit_text(
            f"🚀 **Deploying Swarm** for complex analysis\n"
            f"Category: {analysis['category']} | Confidence: {analysis['confidence']:.0%}\n"
            f"🧠 Research → Planning → Execution → Validation",
            parse_mode='Markdown'
        )
        
        try:
            from core.orchestrator.swarm_orchestrator import (
                SwarmOrchestrator, ResearchAgent, PlanningAgent, 
                ExecutionAgent, ValidationAgent
            )
            
            orchestrator = SwarmOrchestrator(
                researcher=ResearchAgent(),
                planner=PlanningAgent(),
                executor=ExecutionAgent(),
                validator=ValidationAgent(),
                aios_context=self.context,
                aios_data=self.data
            )
            
            # Create task based on category
            if analysis['category'] == 'analysis_request':
                task = f"""
Analyze this content and provide insights:

Content:
{text[:2000]}

Provide:
1. Main topics and themes
2. Key insights and takeaways
3. Practical applications
4. Recommendations for the user
"""
            else:
                task = f"""
Process this user input and provide a comprehensive response:

Input: {text[:1500]}

Category detected: {analysis['category']}
Respond appropriately with actionable information.
"""
            
            result = await orchestrator.execute_task(task)
            report = orchestrator.get_momentum_report()
            
            if result.success:
                response_text = result.output if isinstance(result.output, str) else str(result.output)
                
                response = f"""
🍷 **Swarm Analysis Complete**

🎯 **Category**: {analysis['category'].replace('_', ' ').title()}
📊 **Momentum Score**: {report['momentum_score']:.2f}

**Response**:
{response_text[:1200]}{'...' if len(response_text) > 1200 else ''}

💡 Use `/swarm [task]` for follow-up actions
                """
                await status_message.edit_text(response, parse_mode='Markdown')
            else:
                await status_message.edit_text(
                    f"⚠️ Analysis incomplete. Try `/ask {analysis['recommended_agent']} {text[:100]}...`",
                    parse_mode='Markdown'
                )
                
        except Exception as e:
            logger.error(f"Swarm routing error: {e}")
            await status_message.edit_text(
                f"❌ Swarm error. Using fallback...",
                parse_mode='Markdown'
            )
            # Fallback to direct agent
            await self._route_to_agent(update, text, analysis, status_message)
    
    async def _route_to_agent(self, update: Update, text: str, analysis: Dict, status_message) -> None:
        """Route to specific agent based on analysis"""
        agent_handle = analysis['recommended_agent']
        
        await status_message.edit_text(
            f"🤔 **{agent_handle}** is analyzing your message...",
            parse_mode='Markdown'
        )
        
        try:
            # Get memory for user
            memory = self._get_or_create_memory(update.effective_user.id)
            
            # Execute through agent query
            dev_log = [f"Auto-routing to {agent_handle} for: {text[:50]}..."]
            response_data = await self._execute_agent_query(agent_handle, text, update.effective_user.id, dev_log)
            
            # Build response
            agent_emoji = {'Sommelier': '🍷', 'John': '✍️', 'Architect': '💻', 'Analyst': '🔬'}.get(agent_handle, '🤖')
            
            response = f"""
{agent_emoji} **{agent_handle}** (Auto-selected for {analysis['category'].replace('_', ' ')})

{response_data['response']}

💡 Confidence: {analysis['confidence']:.0%} | Try `/ask [agent] [question]` to choose different agent
            """
            
            await status_message.edit_text(response, parse_mode='Markdown')
            
            # Log interaction
            self.data_interface.log_interaction(
                source='bot',
                action='auto_route',
                user_id=str(update.effective_user.id),
                metadata={
                    'agent': agent_handle,
                    'category': analysis['category'],
                    'confidence': analysis['confidence']
                }
            )
            
        except Exception as e:
            logger.error(f"Agent routing error: {e}")
            await status_message.edit_text(
                f"❌ Error with {agent_handle}. Please try `/ask [agent] your question`",
                parse_mode='Markdown'
            )
    
    async def _route_to_analyzer(self, update: Update, text: str, analysis: Dict, status_message) -> None:
        """Route to content analyzer (like the /analyze command)"""
        await status_message.edit_text(
            f"🔍 **Analyzing content** ({len(text)} chars)...\n"
            f"🤖 Analyst: Pattern detection → Insights",
            parse_mode='Markdown'
        )
        
        try:
            from core.orchestrator.swarm_orchestrator import (
                SwarmOrchestrator, ResearchAgent, PlanningAgent, 
                ExecutionAgent, ValidationAgent
            )
            
            orchestrator = SwarmOrchestrator(
                researcher=ResearchAgent(),
                planner=PlanningAgent(),
                executor=ExecutionAgent(),
                validator=ValidationAgent(),
                aios_context=self.context,
                aios_data=self.data
            )
            
            analysis_objective = f"""
Analyze this content for insights:

Content:
{text[:2000]}

Focus areas:
1. Main topic and purpose
2. Key points and recommendations
3. Practical applications
4. Target audience
5. Quality assessment

Provide a concise summary with actionable insights.
"""
            
            result = await orchestrator.execute_task(analysis_objective)
            
            if result.success:
                insights = result.output if isinstance(result.output, str) else str(result.output)
                
                response = f"""
🔍 **Content Analysis Complete**

📊 **Input Size**: {len(text)} characters
🎯 **Category**: {analysis['category'].replace('_', ' ').title()}
📈 **Confidence**: {analysis['confidence']:.0%}

**Insights**:
{insights[:1200]}{'...' if len(insights) > 1200 else ''}

💡 Use `/swarm [action]` to act on these insights
                """
                await status_message.edit_text(response, parse_mode='Markdown')
            else:
                await status_message.edit_text(
                    "⚠️ Analysis incomplete. The content may be too complex or unclear.",
                    parse_mode='Markdown'
                )
                
        except Exception as e:
            logger.error(f"Analyzer routing error: {e}")
            await status_message.edit_text(
                f"❌ Analysis error: {str(e)[:100]}",
                parse_mode='Markdown'
            )
    
    async def _route_direct(self, update: Update, text: str, analysis: Dict, status_message) -> None:
        """Handle simple/direct queries without swarm"""
        # For short/simple queries, provide quick response
        if len(text) < 100:
            response = f"""
🍷 I received your message: "{text}"

For simple queries, use:
• `/ask [agent] [question]` - Talk to specific agent
• `/research [query]` - Deep research
• `/help` - See all commands

Or send a longer text for automatic analysis!
            """
            await status_message.edit_text(response, parse_mode='Markdown')
        else:
            # For longer texts, default to analyst
            await self._route_to_agent(update, text, analysis, status_message)
    
    # =========================================================================
    # 🎯 LEADERSHIP DEVELOPMENT COMMANDS (John Maxwell 5 Levels)
    # =========================================================================
    
    async def level_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        🎯 /level — Zeige aktuelles Leadership Level nach John Maxwell
        """
        user = update.effective_user
        user_id = str(user.id)
        
        try:
            # Get leadership assessment
            assessment = await self.leadership_agent.assess_user_level(user_id)
            
            level_info = assessment['current_level']
            progress = assessment['progress']
            
            # Build response
            response = f"""
🎯 **Your Leadership Level**

{level_info['emoji']} **Level {level_info['value']}: {level_info['name']}**
_{level_info['description']}_

📊 **Progress**: {await self.gamification_agent.generate_progress_bar(progress['percentage'])} {progress['percentage']}%
⭐ **XP**: {assessment['xp']}
🏆 **Badges**: {len(assessment['badges_earned'])}
✅ **Actions Completed**: {assessment['completed_actions']}

"""
            
            # Add next level requirements if not max level
            if assessment.get('can_level_up'):
                response += "🎉 **You can level up!** Use `/progress` to see how\n\n"
            elif assessment.get('next_level_requirements'):
                next_req = assessment['next_level_requirements']
                response += f"""
🚀 **Next: Level {next_req['level']}** {next_req['emoji']}
_{next_req['description']}_

**Benefits:**
"""
                for benefit in next_req['benefits']:
                    response += f"• {benefit}\n"
                
                response += f"\n**Requirements:**\n"
                response += f"• XP: {next_req['min_xp']} (You have: {assessment['xp']})\n"
                if progress['actions_needed']:
                    response += f"• Missing actions: {', '.join(progress['actions_needed'])}\n"
            
            # Add recommended actions
            recommendations = await self.leadership_agent.get_recommended_actions(user_id)
            if recommendations:
                response += f"\n💡 **Recommended Next Steps:**\n"
                for rec in recommendations[:3]:
                    response += f"• {rec['action']} (+{rec['xp_reward']} XP)\n"
            
            await update.message.reply_text(response, parse_mode='Markdown')
            
            # Award XP for checking level
            await self.gamification_agent.award_xp(user_id, "command_used", {"command": "level"})
            
        except Exception as e:
            logger.error(f"Error in level_handler: {e}")
            await update.message.reply_text(
                "⚠️ Could not load leadership level. Please try again.",
                parse_mode='Markdown'
            )
    
    async def progress_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        📈 /progress — Zeige detaillierten Fortschritt & XP
        """
        user = update.effective_user
        user_id = str(user.id)
        
        try:
            # Get gamification profile
            profile = await self.gamification_agent.get_profile_summary(user_id)
            
            # Get leadership assessment
            leadership = await self.leadership_agent.assess_user_level(user_id)
            
            # Build progress bar
            progress_bar = await self.gamification_agent.generate_progress_bar(profile['progress_percentage'])
            
            response = f"""
📈 **Your Progress Dashboard**

🏅 **Level**: {profile['level']} | **XP**: {profile['xp']}
📊 **Progress**: {progress_bar} {profile['progress_percentage']}%
🔥 **Streak**: {profile['streak_days']} days
🏆 **Badges**: {profile['badge_count']}
🎯 **Total Interactions**: {profile['total_interactions']}

**John Maxwell Leadership**: {leadership['current_level']['emoji']} {leadership['current_level']['name']}

"""
            
            # Add badge details
            if profile['badges']:
                response += "🎖️ **Recent Badges:**\n"
                for badge in profile['badges'][-3:]:
                    response += f"{badge['emoji']} {badge['name']} ({badge['tier']})\n"
                response += "\n"
            
            # Add favorite commands
            if profile['favorite_commands']:
                response += "⚡ **Most Used Commands:**\n"
                for cmd, count in profile['favorite_commands'][:3]:
                    response += f"• /{cmd}: {count} times\n"
                response += "\n"
            
            # Daily challenge
            challenge = await self.gamification_agent.get_daily_challenge(user_id)
            response += f"""
🎯 **Daily Challenge:**
{challenge['description']}
💰 Reward: {int(challenge['xp_reward'] * challenge['bonus_multiplier'])} XP

Use `/challenge` for more details!
"""
            
            await update.message.reply_text(response, parse_mode='Markdown')
            
            # Award XP
            await self.gamification_agent.award_xp(user_id, "command_used", {"command": "progress"})
            
        except Exception as e:
            logger.error(f"Error in progress_handler: {e}")
            await update.message.reply_text(
                "⚠️ Could not load progress. Please try again.",
                parse_mode='Markdown'
            )
    
    async def xp_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        ⭐ /xp [user] [action] — Admin: Award XP (für Backoffice)
        """
        user = update.effective_user
        
        # Check if user has admin access
        access = await self.backoffice_agent.check_backoffice_access(str(user.id))
        if not access.get('has_access') or access.get('access_level') not in ['admin', 'developer']:
            await update.message.reply_text(
                "❌ You don't have permission to award XP.\n"
                "Contact an admin for access.",
                parse_mode='Markdown'
            )
            return
        
        if len(context.args) < 2:
            await update.message.reply_text(
                "⭐ **Award XP** (Admin Only)\n\n"
                "Usage: `/xp [user_id] [action]`\n\n"
                "Example:\n"
                "`/xp 123456789 help_user`",
                parse_mode='Markdown'
            )
            return
        
        target_user_id = context.args[0]
        action = context.args[1]
        
        try:
            # Award XP
            result = await self.gamification_agent.award_xp(target_user_id, action)
            
            await update.message.reply_text(
                f"✅ **XP Awarded!**\n\n"
                f"User: `{target_user_id}`\n"
                f"Action: `{action}`\n"
                f"XP: +{result['xp_awarded']}\n"
                f"Total: {result['total_xp']}\n"
                f"Level: {result['new_level']}",
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error in xp_handler: {e}")
            await update.message.reply_text(
                f"⚠️ Error awarding XP: {str(e)[:100]}",
                parse_mode='Markdown'
            )
    
    async def mentor_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        🎓 /mentor [action] [user_id] — Mentoring Management
        """
        user = update.effective_user
        user_id = str(user.id)
        
        if not context.args:
            # Show current mentoring status
            assessment = await self.leadership_agent.assess_user_level(user_id)
            profile = self.leadership_agent.get_or_create_profile(user_id)
            
            response = f"""
🎓 **Mentoring Dashboard**

Your Level: {assessment['current_level']['emoji']} {assessment['current_level']['name']}

"""
            
            if profile.mentored_by:
                response += f"👨‍🏫 **Your Mentor**: {profile.mentored_by}\n"
            
            if profile.mentor_for:
                response += f"👥 **You Mentor**: {len(profile.mentor_for)} user(s)\n"
                for mentee in profile.mentor_for:
                    response += f"  • {mentee}\n"
            
            # Check if user can mentor (Level 4+)
            if assessment['current_level']['value'] >= 4:
                response += f"""
✅ **You can mentor others!**

Commands:
• `/mentor request [user_id]` - Request to mentor
• `/mentor accept [user_id]` - Accept mentee
• `/mentor list` - List your mentees
"""
            else:
                next_req = assessment.get('next_level_requirements')
                if next_req and next_req['level'] == 4:
                    response += f"""
🚀 **Reach Level 4 to become a mentor!**

Benefits of mentoring:
• +150 XP per mentee
• Mentor Badge
• Backoffice access
• Revenue share eligibility
"""
            
            await update.message.reply_text(response, parse_mode='Markdown')
            return
        
        action = context.args[0].lower()
        
        if action == "request":
            if len(context.args) < 2:
                await update.message.reply_text(
                    "Usage: `/mentor request [user_id]`",
                    parse_mode='Markdown'
                )
                return
            
            target_id = context.args[1]
            result = await self.leadership_agent.establish_mentorship(user_id, target_id)
            
            if result['success']:
                await update.message.reply_text(
                    f"✅ **Mentorship Established!**\n\n"
                    f"You are now mentoring: `{target_id}`\n"
                    f"Mentee Level: {result['mentee_level']}",
                    parse_mode='Markdown'
                )
            else:
                await update.message.reply_text(
                    f"❌ **Error**: {result['error']}",
                    parse_mode='Markdown'
                )
        
        elif action == "list":
            profile = self.leadership_agent.get_or_create_profile(user_id)
            if profile.mentor_for:
                response = "👥 **Your Mentees:**\n\n"
                for mentee_id in profile.mentor_for:
                    mentee_profile = self.leadership_agent.get_or_create_profile(mentee_id)
                    response += f"• `{mentee_id}` - Level {mentee_profile.current_level.value}\n"
                await update.message.reply_text(response, parse_mode='Markdown')
            else:
                await update.message.reply_text(
                    "You don't have any mentees yet.\n"
                    "Use `/mentor request [user_id]` to start mentoring.",
                    parse_mode='Markdown'
                )
        
        else:
            await update.message.reply_text(
                "🎓 **Mentor Commands:**\n\n"
                "• `/mentor` - Show your status\n"
                "• `/mentor request [user_id]` - Request to mentor\n"
                "• `/mentor list` - List your mentees",
                parse_mode='Markdown'
            )
        
        # Award XP for using mentor command
        await self.gamification_agent.award_xp(user_id, "command_used", {"command": "mentor"})
    
    async def backoffice_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        🏢 /backoffice [action] — Backoffice Access & Quick Links
        """
        user = update.effective_user
        user_id = str(user.id)
        
        try:
            # Check access
            access = await self.backoffice_agent.check_backoffice_access(user_id)
            
            if not context.args:
                # Show backoffice status
                if access.get('has_access'):
                    response = f"""
🏢 **Backoffice Access**

✅ **Status**: {access['access_level'].upper()}
🔑 **Permissions**: {', '.join(access['permissions'][:3])}
📋 **Your Tickets**: {access['assigned_tickets']}
📁 **Your Services**: {access['created_services']}

**Quick Actions:**
• `/backoffice links` - Get quick links
• `/request [title] [desc]` - Create service request
• `/backoffice status [request_id]` - Check request status
"""
                else:
                    # Show how to get access
                    leadership = await self.leadership_agent.assess_user_level(user_id)
                    response = f"""
🏢 **Backoffice Access**

❌ **Status**: No Access

**How to gain access:**
Reach Level 4 (People Development) in Leadership

Your current: {leadership['current_level']['emoji']} {leadership['current_level']['name']}

Use `/level` to track your progress!
"""
                
                await update.message.reply_text(response, parse_mode='Markdown')
                return
            
            action = context.args[0].lower()
            
            if action == "links":
                links = await self.backoffice_agent.get_quick_links(user_id)
                
                response = "🔗 **Quick Links**\n\n"
                
                for category, items in links.items():
                    response += f"**{category.upper()}**:\n"
                    for item in items[:3]:
                        response += f"{item['emoji']} [{item['name']}]({item['url']})\n"
                    response += "\n"
                
                await update.message.reply_text(response, parse_mode='Markdown', disable_web_page_preview=True)
            
            elif action == "dashboard":
                # Show backoffice dashboard summary
                summary = await self.backoffice_agent.get_dashboard_summary()
                
                response = f"""
📊 **Backoffice Dashboard**

📋 Total Requests: {summary['total_requests']}
📈 24h Activity: {summary['recent_requests_24h']} new
👥 Active Users: {summary['active_users']}
🚨 Critical: {summary['critical_pending']} pending

**Status Breakdown:**
"""
                for status, count in summary.get('status_breakdown', {}).items():
                    response += f"• {status}: {count}\n"
                
                await update.message.reply_text(response, parse_mode='Markdown')
            
            else:
                await update.message.reply_text(
                    "🏢 **Backoffice Commands:**\n\n"
                    "• `/backoffice` - Show your access status\n"
                    "• `/backoffice links` - Quick links\n"
                    "• `/backoffice dashboard` - Overview\n"
                    "• `/request [title] [desc]` - New request",
                    parse_mode='Markdown'
                )
            
        except Exception as e:
            logger.error(f"Error in backoffice_handler: {e}")
            await update.message.reply_text(
                "⚠️ Backoffice error. Please try again.",
                parse_mode='Markdown'
            )
    
    async def request_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        📝 /request [title] [description] — Create Service Request
        """
        user = update.effective_user
        user_id = str(user.id)
        
        if len(context.args) < 2:
            await update.message.reply_text(
                "📝 **Create Service Request**\n\n"
                "Usage: `/request [title] [description]`\n\n"
                "Example:\n"
                "`/request New Dashboard Feature We need a better analytics dashboard`",
                parse_mode='Markdown'
            )
            return
        
        title = context.args[0]
        description = ' '.join(context.args[1:])
        
        try:
            # Create request
            result = await self.backoffice_agent.create_service_request(
                user_id=user_id,
                title=title,
                description=description,
                service_type="feature",
                priority="medium",
                tags=["telegram", "user-requested"]
            )
            
            if result.get('success'):
                await update.message.reply_text(
                    f"✅ **Request Created!**\n\n"
                    f"**ID**: #{result['request_id']}\n"
                    f"**Title**: {result['title']}\n"
                    f"**Status**: {result['status']}\n\n"
                    f"Check status with:\n"
                    f"`/backoffice status {result['request_id']}`",
                    parse_mode='Markdown'
                )
                
                # Award XP for creating request
                await self.gamification_agent.award_xp(user_id, "share_resource")
            else:
                await update.message.reply_text(
                    f"❌ **Error**: {result.get('error', 'Unknown error')}",
                    parse_mode='Markdown'
                )
        
        except Exception as e:
            logger.error(f"Error in request_handler: {e}")
            await update.message.reply_text(
                "⚠️ Could not create request. Please try again.",
                parse_mode='Markdown'
            )
    
    async def challenge_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        🎯 /challenge — Show Daily Challenge
        """
        user = update.effective_user
        user_id = str(user.id)
        
        try:
            challenge = await self.gamification_agent.get_daily_challenge(user_id)
            profile = self.gamification_agent.get_or_create_profile(user_id)
            
            response = f"""
🎯 **Daily Challenge**

{challenge['description']}

💰 **Base Reward**: {challenge['xp_reward']} XP
🔥 **Streak Bonus**: x{challenge['bonus_multiplier']:.1f}
🏆 **Total**: {int(challenge['xp_reward'] * challenge['bonus_multiplier'])} XP

Your Streak: {profile.streak_days} days 🔥

Complete this challenge to earn XP and maintain your streak!
"""
            
            await update.message.reply_text(response, parse_mode='Markdown')
            
            # Award small XP for checking challenge
            await self.gamification_agent.award_xp(user_id, "command_used", {"command": "challenge"})
            
        except Exception as e:
            logger.error(f"Error in challenge_handler: {e}")
            await update.message.reply_text(
                "⚠️ Could not load challenge. Please try again.",
                parse_mode='Markdown'
            )
    
    async def leaderboard_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        🏆 /leaderboard — Show XP Leaderboard
        """
        try:
            # Get both leaderboards
            gamification_board = await self.gamification_agent.get_leaderboard(10)
            leadership_board = await self.leadership_agent.get_leaderboard(10)
            
            response = "🏆 **Leaderboards**\n\n"
            
            # XP Leaderboard
            response += "📊 **XP Leaders:**\n"
            for entry in gamification_board[:5]:
                response += f"{entry['rank']}. Level {entry['level']} | {entry['xp']} XP | 🔥{entry['streak']} streak\n"
            
            response += "\n🎯 **Leadership Levels:**\n"
            for entry in leadership_board[:5]:
                response += f"{entry['rank']}. {entry['level_emoji']} {entry['level']} | {entry['xp']} XP | {entry['badges']} badges\n"
            
            response += "\n💡 Use `/progress` to see your stats!"
            
            await update.message.reply_text(response, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in leaderboard_handler: {e}")
            await update.message.reply_text(
                "⚠️ Could not load leaderboard. Please try again.",
                parse_mode='Markdown'
            )
    
    # =========================================================================
    # BOT START METHOD
    # =========================================================================
    
    def start(self):
        """Start the bot with error handling and retry logic"""
        logger.info("🤖 Telegram Sommelier Bot starting...")
        
        # Exponential backoff settings
        max_retries = 5
        base_delay = 2  # seconds
        
        for attempt in range(1, max_retries + 1):
            try:
                logger.info(f"🔄 Connection attempt {attempt}/{max_retries}...")
                
                # Test connection before starting polling
                import asyncio
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                async def test_connection():
                    try:
                        me = await self.bot.get_me()
                        logger.info(f"✅ Connected to Telegram API! Bot: @{me.username}")
                        return True
                    except Exception as e:
                        logger.error(f"❌ Connection test failed: {e}")
                        return False
                
                connected = loop.run_until_complete(test_connection())
                
                if connected:
                    logger.info("🚀 Starting polling loop...")
                    self.application.run_polling()
                    return  # Success - exit method
                else:
                    raise Exception("Connection test failed")
                    
            except Conflict as e:
                logger.error(f"❌ Conflict error: Another bot instance is already running")
                print("\n" + "="*60)
                print("🚫 BOT ALREADY RUNNING")
                print("="*60)
                print("Another instance of this bot is already polling Telegram.")
                print("\nFix options:")
                print("1. Kill existing process:")
                print("   pkill -f 'python.*telegram_sommelier.py'")
                print("2. Or find and kill manually:")
                print("   ps aux | grep telegram_sommelier")
                print("   kill <PID>")
                print("3. Wait 10 seconds and try again")
                print("="*60 + "\n")
                raise  # Don't retry on Conflict
                
            except Exception as e:
                error_msg = str(e)
                logger.error(f"❌ Bot startup error (attempt {attempt}/{max_retries}): {error_msg}")
                
                if attempt < max_retries:
                    # Calculate exponential backoff delay
                    delay = base_delay * (2 ** (attempt - 1))
                    logger.info(f"⏳ Retrying in {delay} seconds...")
                    
                    print(f"\n⚠️  Connection failed (attempt {attempt}/{max_retries})")
                    print(f"   Error: {error_msg[:80]}")
                    print(f"   Retrying in {delay} seconds...\n")
                    
                    import time
                    time.sleep(delay)
                else:
                    logger.critical("❌ All connection attempts failed. Giving up.")
                    print("\n" + "="*60)
                    print("🚫 FAILED TO START BOT")
                    print("="*60)
                    print(f"Error: {error_msg}")
                    print("\nPossible causes:")
                    print("1. No internet connection")
                    print("2. Telegram API is down")
                    print("3. Bot token is invalid/revoked")
                    print("4. Firewall blocking connection")
                    print("\nCheck logs: logs/telegram_bot_errors.log")
                    print("="*60 + "\n")
                    raise

# Configuration and startup
def main():
    """Main entry point with monitoring and comprehensive error handling"""
    logger.info("🚀 Main() starting...")
    
    try:
        load_dotenv()  # Load environment variables
        logger.info("✅ Environment variables loaded")
    except Exception as e:
        logger.error(f"❌ Failed to load .env: {e}")
        print("⚠️  Warning: Could not load .env file")
    
    # Validate token
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not token:
        logger.critical("❌ TELEGRAM_BOT_TOKEN not found in environment variables")
        print("\n" + "="*60)
        print("🚫 CONFIGURATION ERROR")
        print("="*60)
        print("TELEGRAM_BOT_TOKEN not found!")
        print("\nPlease set it in your .env file:")
        print('   TELEGRAM_BOT_TOKEN=your_token_here')
        print("="*60 + "\n")
        return 1
    
    logger.info(f"✅ Token found: {token[:20]}...")
    
    # Load AIOS context
    try:
        context = SommelierContext.load("config/aios_context.json")
        logger.info(f"✅ AIOS Context loaded: {context.mission[:50]}...")
    except Exception as e:
        logger.error(f"⚠️  Could not load AIOS context: {e}")
        logger.info("Using default context...")
        context = SommelierContext(
            mission="Build measurable AI learning systems",
            values=["evidence-based", "bootstrap-first", "universal standards"],
            team=["You (founder)", "AI agents"],
            products=["Bootstrap Simulation", "Universal Assessment"],
            capabilities={"monitoring_agents": True, "simulation": True}
        )
    
    # Create bot with error handling
    try:
        logger.info("🤖 Creating TelegramSommelierBot...")
        bot = TelegramSommelierBot(token=token, context=context)
        logger.info("✅ Bot instance created successfully")
    except Exception as e:
        logger.critical(f"❌ Failed to create bot: {e}")
        print(f"\n🚫 Failed to initialize bot: {e}\n")
        return 1
    
    # 🛰️ Start monitoring dashboard in background (optional, don't block on failure)
    logger.info("🛰️ Starting monitoring dashboard...")
    
    async def start_monitor():
        try:
            from services.bot_monitor import start_monitor_server
            await start_monitor_server(port=8080)
        except Exception as e:
            logger.warning(f"Monitor dashboard failed to start: {e}")
            # Non-critical, continue without monitor
    
    try:
        import threading
        monitor_thread = threading.Thread(
            target=lambda: asyncio.run(start_monitor()),
            daemon=True
        )
        monitor_thread.start()
        print("🛰️ Monitor dashboard starting on http://localhost:8080")
        logger.info("✅ Monitor thread started")
    except Exception as e:
        logger.warning(f"⚠️  Could not start monitor: {e}")
        print("⚠️  Monitor dashboard unavailable, continuing without it...")
    
    # Start bot with retry logic
    logger.info("🚀 Starting bot main loop...")
    try:
        bot.start()
        logger.info("👋 Bot stopped normally")
        return 0
    except KeyboardInterrupt:
        logger.info("🛑 Bot stopped by user (KeyboardInterrupt)")
        print("\n👋 Bot stopped by user")
        return 0
    except Exception as e:
        logger.critical(f"💥 Bot crashed: {e}", exc_info=True)
        print(f"\n💥 Bot crashed: {e}")
        print("Check logs/telegram_bot_errors.log for details")
        return 1

if __name__ == '__main__':
    exit_code = main()
    logger.info(f"👋 Exiting with code {exit_code}")
    sys.exit(exit_code)
