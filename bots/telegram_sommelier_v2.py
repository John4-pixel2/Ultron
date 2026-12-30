#!/usr/bin/env python3
"""
🤖 Master Sommelier Telegram Bot v2
aiogram-based with /swarm study integration
"""

import asyncio
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# Study Engine Integration
from swarm.agents.study_orchestrator_bridge import StudyOrchestratorBridge

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/telegram_sommelier_v2.log'),
    ]
)
logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────────────────────
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
WORKSPACE_PATH = Path(__file__).parent.parent

# ─────────────────────────────────────────────────────────────
# INITIALIZATION
# ─────────────────────────────────────────────────────────────
storage = MemoryStorage()
bot = Bot(token=TELEGRAM_BOT_TOKEN)
dp = Dispatcher(storage=storage)

# Initialize Study Bridge
try:
    study_bridge = StudyOrchestratorBridge(WORKSPACE_PATH)
    logger.info(f"StudyOrchestratorBridge initialized for workspace: {WORKSPACE_PATH}")
except Exception as e:
    logger.error(f"Failed to initialize StudyOrchestratorBridge: {e}")
    study_bridge = None

# ─────────────────────────────────────────────────────────────
# COMMAND: /start
# ─────────────────────────────────────────────────────────────
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """Welcome message with available commands"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 System Status", callback_data="status")],
        [InlineKeyboardButton(text="🧠 /swarm study", callback_data="swarm_study_start")],
        [InlineKeyboardButton(text="🍷 Daily Brief", callback_data="daily_brief")],
    ])
    
    await message.answer(
        "🍷 <b>Master Sommelier AI</b>\n\n"
        "Dein strategisches AI-Betriebssystem.\n\n"
        "<b>Verfügbare Befehle:</b>\n"
        "• /brief – Daily Strategic Brief\n"
        "• /swarm study – Starte Lern-Session\n"
        "• /swarm status – Zeige Skill-Status\n"
        "• /ask [Frage] – Direkte Frage\n\n"
        "Wähle eine Aktion:",
        reply_markup=keyboard,
        parse_mode="HTML"
    )

# ─────────────────────────────────────────────────────────────
# COMMAND: /swarm
# ─────────────────────────────────────────────────────────────
@dp.message(Command("swarm"))
async def cmd_swarm(message: types.Message, state: FSMContext):
    """Hauptbefehl: /swarm study, /swarm status"""
    args = message.text.split()[1:] if len(message.text.split()) > 1 else []
    
    if not args:
        # Hilfe anzeigen
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📊 Status", callback_data="swarm_status")],
            [InlineKeyboardButton(text="🧠 Study starten", callback_data="swarm_study_start")],
            [InlineKeyboardButton(text="🎯 Skills anzeigen", callback_data="swarm_skills")],
        ])
        await message.answer(
            "🤖 <b>Swarm Control Panel</b>\n\n"
            "Verfügbare Befehle:\n"
            "• /swarm study – Starte Lern-Session\n"
            "• /swarm status – Zeige Skill-Status\n"
            "• /swarm reset – Setze Skills zurück\n\n"
            "Oder nutze die Buttons 👇",
            reply_markup=keyboard,
            parse_mode="HTML"
        )
        return
    
    subcommand = args[0].lower()
    
    if subcommand == "study":
        await handle_swarm_study(message, args[1:])
    elif subcommand == "status":
        await handle_swarm_status(message)
    elif subcommand == "reset":
        await handle_swarm_reset(message)
    else:
        await message.answer(
            "❌ Unbekannter Sub-Befehl.\n"
            "Nutze: /swarm study, /swarm status, /swarm reset",
            parse_mode="HTML"
        )

# ─────────────────────────────────────────────────────────────
# STUDY HANDLER
# ─────────────────────────────────────────────────────────────
async def handle_swarm_study(message: types.Message, args: list[str]):
    """Verarbeitet /swarm study [optionen]"""
    
    # Parse optionale Argumente
    options = parse_study_args(args)
    
    # Feedback an User
    status_msg = await message.answer(
        "🔄 <b>Studying...</b>\n\n"
        f"• Agent: <code>{options.get('agent', 'auto')}</code>\n"
        f"• Focus: <code>{options.get('focus', 'all')}</code>\n"
        f"• Depth: <code>{options.get('depth', 'standard')}</code>\n\n"
        "📡 Swarm koordiniert Lern-Session...",
        parse_mode="HTML"
    )
    
    if not study_bridge:
        await status_msg.edit_text(
            "❌ <b>Study Engine nicht verfügbar</b>\n"
            "Bridge konnte nicht initialisiert werden.",
            parse_mode="HTML"
        )
        return
    
    try:
        # Study Cycle ausführen
        result = await study_bridge.study_engine.run_enhanced_study_cycle(
            target_agents=[options.get('agent', 'swarm')],
            enable_multi_agent=True,
        )
        
        # Ergebnis formatieren
        await format_and_send_study_result(message, status_msg, result)
        
    except Exception as e:
        logger.error(f"Study cycle failed: {e}", exc_info=True)
        await status_msg.edit_text(
            f"❌ <b>Study fehlgeschlagen</b>\n\n"
            f"<code>{type(e).__name__}</code>\n\n"
            "🔧 Details siehe logs/telegram_sommelier_v2.log",
            parse_mode="HTML"
        )

async def format_and_send_study_result(
    original_msg: types.Message,
    status_msg: types.Message,
    result: dict
):
    """Formatiert Study-Ergebnis mit Compound Score & Skill-Updates"""
    
    # Skill-Updates extrahieren
    skill_leaderboard = result.get("skill_leaderboard", [])
    collective = result.get("collective_intelligence", {})
    ci_score = collective.get("collective_intelligence_score", 0) if collective else 0
    
    # Text aufbauen
    text = f"✅ <b>Study Complete!</b>\n\n"
    text += f"📈 <b>Collective Intelligence:</b> <code>{ci_score:.1%}</code>\n"
    text += f"🎓 <b>Agents Trained:</b> <code>{result.get('agents_trained', 0)}</code>\n\n"
    
    if skill_leaderboard:
        text += "<b>🏆 Top Agents:</b>\n"
        for i, entry in enumerate(skill_leaderboard[:3], 1):
            text += (
                f"{i}. <code>{entry['agent']}</code>: "
                f"<code>{entry['compound_score']:.1f}</code> pts "
                f"(<code>{entry['overall_confidence']:.0%}</code>)\n"
            )
    
    # Inline-Buttons
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Nochmal studieren", callback_data="swarm_study_retry")],
        [InlineKeyboardButton(text="📊 Detail-Report", callback_data="swarm_report")],
        [InlineKeyboardButton(text="🎯 Cross-Training", callback_data="swarm_cross_train")],
    ])
    
    await status_msg.edit_text(text, reply_markup=keyboard, parse_mode="HTML")

def parse_study_args(args: list[str]) -> dict:
    """Parse /swarm study arguments"""
    options = {
        "agent": "swarm",
        "focus": "all",
        "depth": "standard"
    }
    
    for arg in args:
        if arg.startswith("agent:"):
            options["agent"] = arg.split(":", 1)[1]
        elif arg.startswith("focus:"):
            options["focus"] = arg.split(":", 1)[1]
        elif arg.startswith("depth:"):
            options["depth"] = arg.split(":", 1)[1]
        else:
            # Simple positional args
            if arg in ["swarm", "learning_agent", "study_engine"]:
                options["agent"] = arg
            elif arg in ["deep", "standard", "quick"]:
                options["depth"] = arg
    
    return options

# ─────────────────────────────────────────────────────────────
# STATUS HANDLER
# ─────────────────────────────────────────────────────────────
async def handle_swarm_status(message: types.Message):
    """Zeigt Swarm Status"""
    if not study_bridge:
        await message.answer("❌ Study Engine nicht verfügbar")
        return
    
    try:
        status = study_bridge.get_status()
        report = study_bridge.study_engine.get_system_wide_report()
        
        ci = report.get("collective_intelligence", {})
        
        text = (
            "📊 <b>Swarm Status</b>\n\n"
            f"• Cycles: <code>{status['cycle_counter']}</code>\n"
            f"• Study Interval: <code>{status['study_interval']}</code>\n"
            f"• Collective IQ: <code>{ci.get('collective_intelligence_score', 0):.1%}</code>\n"
            f"• Average Confidence: <code>{ci.get('average_confidence', 0):.1%}</code>\n"
            f"• Skill Coverage: <code>{ci.get('skill_coverage', 0):.1%}</code>\n"
        )
        
        await message.answer(text, parse_mode="HTML")
        
    except Exception as e:
        logger.error(f"Status command failed: {e}")
        await message.answer(f"❌ Fehler: <code>{type(e).__name__}</code>", parse_mode="HTML")

async def handle_swarm_reset(message: types.Message):
    """Reset Study Engine"""
    # Placeholder - implement if needed
    await message.answer(
        "🔄 <b>Reset</b>\n"
        "Diese Funktion ist noch nicht implementiert.",
        parse_mode="HTML"
    )

# ─────────────────────────────────────────────────────────────
# CALLBACK HANDLERS
# ─────────────────────────────────────────────────────────────
@dp.callback_query(F.data.startswith("swarm_"))
async def handle_swarm_callback(callback: types.CallbackQuery):
    """Verarbeitet Inline-Button Klicks"""
    action = callback.data
    
    if action == "swarm_status" or action == "status":
        await handle_swarm_status(callback.message)
    
    elif action == "swarm_study_start" or action == "swarm_study_retry":
        await handle_swarm_study(callback.message, [])
    
    elif action == "swarm_cross_train":
        if study_bridge:
            recs = study_bridge.study_engine.coordinator.recommend_cross_training()
            if recs:
                text = "🎯 <b>Cross-Training Empfehlungen:</b>\n\n"
                for rec in recs[:3]:
                    text += f"• <code>{rec['learner']}</code> → lernt <code>{rec['skill']}</code> von <code>{rec['mentor']}</code>\n"
                await callback.message.edit_text(text, parse_mode="HTML")
            else:
                await callback.answer("✨ Keine Cross-Training-Empfehlungen", show_alert=True)
        else:
            await callback.answer("❌ Study Engine nicht verfügbar", show_alert=True)
    
    elif action == "swarm_report":
        await callback.message.edit_text(
            "📊 <b>Detail-Report</b>\n\n"
            "Vollständiger Report im Dashboard:\n"
            "<code>pages/supervisor_dashboard.py</code>",
            parse_mode="HTML"
        )
    
    await callback.answer()  # Acknowledge callback

# ─────────────────────────────────────────────────────────────
# OTHER COMMANDS
# ─────────────────────────────────────────────────────────────
@dp.message(Command("brief"))
async def cmd_brief(message: types.Message):
    """Daily strategic brief"""
    await message.answer(
        "🍷 <b>Daily Brief</b>\n\n"
        "System Status: <code>Operational</code>\n"
        "Letzter Study Cycle: Heute\n"
        "Collective IQ: Wachsend 📈\n\n"
        "<i>Detaillierte Analysen: /swarm status</i>",
        parse_mode="HTML"
    )

@dp.message(Command("ask"))
async def cmd_ask(message: types.Message):
    """Direct question to Sommelier"""
    query = message.text.replace("/ask", "").strip()
    if not query:
        await message.answer(
            "🍷 <b>Ask Master Sommelier</b>\n\n"
            "Nutze: <code>/ask [deine Frage]</code>\n\n"
            "Beispiele:\n"
            "• /ask How's my system?\n"
            "• /ask What's the PM quotient?\n"
            "• /ask Recommend next steps",
            parse_mode="HTML"
        )
        return
    
    await message.answer(
        f"🍷 <b>Frage:</b> <i>{query}</i>\n\n"
        "Diese Funktion wird mit der neuen Qwen-Integration verbessert.\n"
        "Aktueller Status: /swarm status",
        parse_mode="HTML"
    )

# ─────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────
async def main():
    """Start the bot"""
    logger.info("=" * 70)
    logger.info("🤖 Master Sommelier Telegram Bot v2")
    logger.info("aiogram-based with Study Engine Integration")
    logger.info("=" * 70)
    
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN not set!")
        print("❌ Set TELEGRAM_BOT_TOKEN environment variable")
        return
    
    if not study_bridge:
        logger.warning("StudyOrchestratorBridge not available - running in limited mode")
    
    try:
        # Delete webhook and start polling
        await bot.delete_webhook(drop_pending_updates=True)
        logger.info("Starting polling...")
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Bot crashed: {e}", exc_info=True)
        raise
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
